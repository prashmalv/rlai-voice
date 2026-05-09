from fastapi import FastAPI, WebSocket
from app.router import voice
from typing import List

app = FastAPI()
app.include_router(voice.router)

active_agents = {}

@app.websocket("/voice/stream/{call_sid}")
async def audio_stream(websocket: WebSocket, call_sid: str):
    await websocket.accept()

    agent = active_agents.get(call_sid)

    while True:
        data = await websocket.receive_bytes()
        await agent.handle_audio(data)



ws_connections: List[WebSocket] = []

@app.websocket("/ws/updates")
async def ws_updates(ws: WebSocket):
    await ws.accept()
    ws_connections.append(ws)
    try:
        while True:
            msg = await ws.receive_text()
            # server doesn't need to receive; we can ignore or handle commands
    except:
        ws_connections.remove(ws)

async def broadcast_event(event: dict):
    for ws in ws_connections:
        try:
            await ws.send_json(event)
        except:
            ws_connections.remove(ws)
