import asyncio, json, logging
from collections import defaultdict
from fastapi import WebSocket
import redis.asyncio as aioredis
 
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, set[WebSocket]] = defaultdict(set)
        self._listener_tasks: dict[str, asyncio.Task] = {}
 
    async def connect(self, websocket: WebSocket, room_id: str):
        await websocket.accept()
        self.active_connections[room_id].add(websocket)
 
    def disconnect(self, websocket: WebSocket, room_id: str):
        self.active_connections[room_id].discard(websocket)
 
    async def broadcast_to_room(self, room_id: str, message: dict):
        payload = json.dumps(message, default=str)
        dead = []
        for ws in list(self.active_connections[room_id]):
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.active_connections[room_id].discard(ws)
 
    async def publish_message(self, redis, room_id: str, message: dict):
        await redis.publish(f"room:{room_id}",
                            json.dumps(message, default=str))
 
    async def start_redis_listener(self, redis, room_id: str):
        if room_id in self._listener_tasks:
            return
        async def _listen():
            pubsub = redis.pubsub()
            await pubsub.subscribe(f"room:{room_id}")
            async for raw in pubsub.listen():
                if raw["type"] != "message":
                    continue
                await self.broadcast_to_room(room_id, json.loads(raw["data"]))
        self._listener_tasks[room_id] = asyncio.create_task(_listen())
 
manager = ConnectionManager()  # Application-wide singleton
