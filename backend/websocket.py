import asyncio
import json
import torch
import numpy as np
import time
from fastapi import WebSocket, WebSocketDisconnect
from .agent import VoiceAgent
from .config import AGENT_NAME

# Global agent instance
agent = VoiceAgent()

async def get_agent():
    if not agent.is_initialized:
        await agent.initialize()
    return agent

class SessionManager:
    def __init__(self, websocket: WebSocket, agent: VoiceAgent):
        self.websocket = websocket
        self.agent = agent
        self.user_buffer = b""
        self.stop_event = asyncio.Event()
        self.frame_size_bytes = agent.frame_size * 2 # 16-bit PCM

    async def receive_loop(self):
        try:
            while not self.stop_event.is_set():
                message = await self.websocket.receive()
                if "bytes" in message:
                    self.user_buffer += message["bytes"]
                elif "text" in message:
                    data = json.loads(message["text"])
                    if data.get("type") == "stop":
                        self.stop_event.set()
        except WebSocketDisconnect:
            self.stop_event.set()
        except Exception as e:
            print(f"Error in receive_loop: {e}")
            self.stop_event.set()

    async def process_loop(self):
        try:
            # Pre-step system prompts to set the context
            await self.agent.run_system_prompts()
            
            print("Sarah session started - ready for interaction.")
            
            while not self.stop_event.is_set():
                start_time = time.perf_counter()
                
                # Get one frame of audio
                if len(self.user_buffer) >= self.frame_size_bytes:
                    chunk = self.user_buffer[:self.frame_size_bytes]
                    self.user_buffer = self.user_buffer[self.frame_size_bytes:]
                    audio_tensor = self.agent.process_audio_chunk(chunk)
                else:
                    # Send silence if no audio is available
                    audio_tensor = torch.zeros(1, 1, self.agent.frame_size, dtype=torch.float32, device=self.agent.device)
                
                # Step the model
                output_audio, text_out = await self.agent.step(audio_tensor)
                
                # Send response
                if output_audio:
                    await self.websocket.send_bytes(output_audio)
                
                if text_out:
                    await self.websocket.send_json({
                        "type": "transcript",
                        "sender": "agent",
                        "text": text_out
                    })
                
                # Maintain real-time pace (12.5 Hz = 80ms per frame)
                elapsed = time.perf_counter() - start_time
                sleep_time = max(0, 0.08 - elapsed)
                await asyncio.sleep(sleep_time)
                
        except Exception as e:
            print(f"Error in process_loop: {e}")
            self.stop_event.set()

async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    try:
        active_agent = await get_agent()
        # Reset model state for new session
        active_agent.reset_session()
    except Exception as e:
        print(f"Error starting session: {e}")
        await websocket.close(code=1011)
        return

    manager = SessionManager(websocket, active_agent)
    
    # Run both loops within the streaming context of the LM
    # This is required for PersonaPlex/Moshi to maintain hidden states
    with active_agent.lm_gen.streaming(1):
        await asyncio.gather(
            manager.receive_loop(),
            manager.process_loop()
        )
    
    print("Session closed")
