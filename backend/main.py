from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from .websocket import websocket_endpoint
from .config import HOST, PORT, WS_PATH

app = FastAPI(title="Sarah Voice Agent Backend")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get the path to the frontend directory
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

@app.get("/health")
async def health():
    return {"status": "healthy", "agent": "Sarah"}

@app.websocket(WS_PATH)
async def voice_websocket(websocket: WebSocket):
    await websocket_endpoint(websocket)

# Serve static files (images, frontend) after specific routes
app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT, ws="websockets")
