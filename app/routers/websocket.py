from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Dict, List

router = APIRouter(tags=["websockets"])

class RoomManager:
    def __init__(self):
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        self.rooms[room_id][username] = websocket
        await self.broadcast(room_id, {
            "type": "event",
            "event": "join",
            "username": username
        })

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            if not self.rooms[room_id]:
                del self.rooms[room_id]
            else:
                await self.broadcast(room_id, {
                    "type": "event",
                    "event": "leave",
                    "username": username
                })

    async def broadcast(self, room_id: str, payload: dict):
        if room_id in self.rooms:
            for ws in list(self.rooms[room_id].values()):
                await ws.send_json(payload)

    def get_users(self, room_id: str) -> List[str]:
        if room_id in self.rooms:
            return list(self.rooms[room_id].keys())
        return []

manager = RoomManager()

@router.websocket("/ws/rooms/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, username: str = Query(default="")):
    if not username or not username.strip():
        await websocket.close(code=1008)
        return
    
    await manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })
                else:
                    await manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text
                    })
    except WebSocketDisconnect:
        await manager.disconnect(room_id, username, websocket)

@router.get("/rooms/{room_id}/users")
def get_room_users(room_id: str):
    return {
        "room_id": room_id,
        "users": manager.get_users(room_id)
    }