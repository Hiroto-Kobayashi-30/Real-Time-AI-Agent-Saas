import sys
import os
import torch
import asyncio
import numpy as np
from pathlib import Path
from huggingface_hub import hf_hub_download
import sentencepiece

# Add moshi to path
sys.path.append("/home/cheetah/hassan/personaplex/personaplex/moshi")

try:
    from moshi.models import loaders, LMGen
except ImportError as e:
    print(f"Error importing moshi: {e}")
    # Fallback if the path is different
    sys.path.append("/home/cheetah/hassan/personaplex/personaplex")
    from moshi.moshi.models import loaders, LMGen

from .config import SYSTEM_PROMPT, REPO_ID, VOICE_PROMPT

def wrap_with_system_tags(text: str) -> str:
    """Add system tags as the model expects if they are missing."""
    cleaned = text.strip()
    if cleaned.startswith("<system>") and cleaned.endswith("<system>"):
        return cleaned
    return f"<system> {cleaned} <system>"

class VoiceAgent:
    def __init__(self, device="cuda" if torch.cuda.is_available() else "cpu"):
        self.device = torch.device(device)
        self.repo_id = REPO_ID
        self.mimi = None
        self.other_mimi = None
        self.lm = None
        self.text_tokenizer = None
        self.lm_gen = None
        self.frame_size = None
        self.is_initialized = False

    async def initialize(self):
        if self.is_initialized:
            return

        print("Initializing Voice Agent models...")
        # Download/Load models
        mimi_weight = hf_hub_download(self.repo_id, loaders.MIMI_NAME)
        tokenizer_path = hf_hub_download(self.repo_id, loaders.TEXT_TOKENIZER_NAME)
        moshi_weight = hf_hub_download(self.repo_id, loaders.MOSHI_NAME)

        self.mimi = loaders.get_mimi(mimi_weight, self.device)
        self.other_mimi = loaders.get_mimi(mimi_weight, self.device)
        self.text_tokenizer = sentencepiece.SentencePieceProcessor(tokenizer_path)
        self.lm = loaders.get_moshi_lm(moshi_weight, device=self.device)
        
        self.frame_size = int(self.mimi.sample_rate / self.mimi.frame_rate)
        
        self.lm_gen = LMGen(
            self.lm,
            audio_silence_frame_cnt=int(0.5 * self.mimi.frame_rate),
            sample_rate=self.mimi.sample_rate,
            device=self.device,
            frame_rate=self.mimi.frame_rate,
        )

        # Pre-load voice prompt
        try:
            voice_prompt_path = hf_hub_download(self.repo_id, f"voices/{VOICE_PROMPT}")
            self.lm_gen.load_voice_prompt(voice_prompt_path)
        except Exception as e:
            print(f"Warning: Could not load voice prompt {VOICE_PROMPT}: {e}")

        # Set system prompt
        self.lm_gen.text_prompt_tokens = self.text_tokenizer.encode(wrap_with_system_tags(SYSTEM_PROMPT))
        
        # Warmup
        print("Warming up models...")
        for _ in range(4):
            chunk = torch.zeros(1, 1, self.frame_size, dtype=torch.float32, device=self.device)
            codes = self.mimi.encode(chunk)
            for c in range(codes.shape[-1]):
                _ = self.lm_gen.step(codes[:, :, c: c + 1])
        
        if self.device.type == 'cuda':
            torch.cuda.synchronize()

        self.is_initialized = True
        print("Voice Agent initialized.")

    def reset_session(self):
        self.mimi.reset_streaming()
        self.other_mimi.reset_streaming()
        self.lm_gen.reset_streaming()

    def process_audio_chunk(self, audio_chunk_bytes):
        # Convert bytes to torch tensor
        # Assuming input is 16-bit PCM, 24kHz
        audio_data = np.frombuffer(audio_chunk_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        return torch.from_numpy(audio_data).to(self.device)[None, None]

    async def step(self, audio_chunk_tensor):
        """
        Processes an audio chunk and returns (output_audio_bytes, text_token)
        """
        # Encode user audio
        codes = self.mimi.encode(audio_chunk_tensor)
        output_audio = None
        text_out = ""

        # Step LM
        for c in range(codes.shape[-1]):
            input_codes = codes[:, :, c: c + 1]
            tokens = self.lm_gen.step(input_codes)
            
            if tokens is not None:
                # Decode agent audio using OTHER mimi to avoid state conflict
                main_pcm = self.other_mimi.decode(tokens[:, 1:9])
                
                if output_audio is None:
                    output_audio = main_pcm[0, 0].cpu().numpy()
                else:
                    output_audio = np.concatenate([output_audio, main_pcm[0, 0].cpu().numpy()])
                
                text_token = tokens[0, 0, 0].item()
                if text_token not in (0, 3):
                    _text = self.text_tokenizer.id_to_piece(text_token)
                    text_out += _text.replace("▁", " ")
        
        output_audio_bytes = None
        if output_audio is not None:
            output_audio_bytes = (output_audio * 32767).astype(np.int16).tobytes()
            
        return output_audio_bytes, text_out

    async def run_system_prompts(self):
        if hasattr(self.lm_gen, 'step_system_prompts_async'):
            await self.lm_gen.step_system_prompts_async(self.mimi)
