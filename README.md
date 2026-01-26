# Sarah - Real-Time AI Voice Agent SaaS 🎙️✨

> **Empowering E-commerce with Human-Like Voice Intelligence.**

Sarah is a production-quality, real-time AI Voice Agent designed for E-commerce customer support. Built on the cutting-edge **PersonaPlex** speech-to-speech architecture by NVIDIA, Sarah provides a natural, low-latency, and full-duplex conversational experience that feels human.

---

![Sarah Landing Page](frontend/landing_page.png)

---

## 🚀 Key Features
- **Real-Time Speech-to-Speech**: Instant voice interaction without text-to-speech or speech-to-text bottlenecks.
- **Full-Duplex Conversation**: Sarah can listen and speak simultaneously, supporting natural interruptions.
- **Transcripts**: Real-time JSON-based transcripts streamed via WebSockets alongside the audio.
- **Premium UI**: Modern, responsive interface with a sleek dark mode and interactive voice states.
- **Persona-Driven**: Highly specific behavioral rules ensure Sarah remains professional, empathetic, and on-brand.

## 🧠 Model Details
This project utilizes the **PersonaPlex-7B-V1** model, a state-of-the-art speech-to-speech AI specialized for conversational interaction.

- **Developer**: NVIDIA
- **Architecture**: Based on the Moshi (Kyutai) architecture.
- **Model Link**: [nvidia/personaplex-7b-v1 on Hugging Face](https://huggingface.co/nvidia/personaplex-7b-v1)
- **Voice Profile**: NATF2 (Natural Female Voice).

## 🛠 Tech Stack
- **Backend**: FastAPI (Python), WebSockets, Uvicorn (with `websockets` library).
- **Frontend**: Vanilla JavaScript, Tailwind CSS (Design System), AudioContext API.
- **AI Core**: PyTorch, Moshi/PersonaPlex Engine.

## 📂 Project Structure
```text
voice-agent-saas/
├── frontend/
│   ├── index.html       # Single-page UI with WebSocket & Audio Logic
│   └── image.png        # Sarah's Avatar
├── backend/
│   ├── main.py          # FastAPI server and static file hosting
│   ├── websocket.py     # Streaming session management
│   ├── agent.py         # PersonaPlex model adapter
│   └── config.py        # Agent persona and model configuration
├── requirements.txt     # Python dependencies
└── README.md            # Documentation
```

## 🏁 Quick Start

### 1. Prerequisites
- **Python 3.9+**
- **NVIDIA GPU** (8GB+ VRAM recommended for optimal performance)
- **Active Virtual Environment**

### 2. Installation
```bash
# Clone the repository (once you push it)
cd voice-agent-saas
pip install -r requirements.txt
```

### 3. Run the Backend
```bash
python3 -m backend.main
```
The server will start at `http://localhost:8000`.

### 4. Open the Interface
Simply open `http://localhost:8000` in your browser. Click the **Microphone** icon to start talking to Sarah!

## 📜 Agent Guidelines (The "Sarah" Persona)
- **Role**: Customer Support specialist.
- **Voice**: Professional, calm, and empathetic.
- **Constraints**: 
    - Never hallucinates order IDs or prices.
    - Escalates to human support if uncertain.
    - Remains focused on e-commerce (Order status, billing, shipping).
    - Never mentions being an AI.

---
*Developed for production-ready AI Voice SaaS demonstrations.*

## 🤝 Let’s Connect
- **📧 Email:** [hassanaiengineer@gmail.com](mailto:hassanaiengineer@gmail.com)
- **🔗 LinkedIn:** [Hassan Khan](https://www.linkedin.com/in/hassan-khan-4961b722b/)
- **🔗 Upwork:** [Hassan K. on Upwork](https://www.upwork.com/freelancers/~016ca6a619d9683838)