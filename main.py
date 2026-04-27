from fastapi import FastAPI, WebSocket

from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel

import asyncio

import redis.asyncio as redis

# Step 1: Create FastAPI app
app = FastAPI()

# Step 2: Connect to Redis
r = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)

# Step 3: Connection Manager for WebSocket clients
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

# Step 4: Create a single global instance of ConnectionManager
manager = ConnectionManager()            


# Step 5: WebSocket endpoint
# ws://localhost:8000/ws
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
    except Exception:
        manager.disconnect(websocket)

# Step 6: Pydantic model for incoming messages        
class Notification(BaseModel):
    message: str

# Step 7: REST API ENDPOINT TO RECEIVE MESSAGES    
@app.post("/notify")
async def send_notification(notification: Notification):
    await r.publish('notifications', notification.message)

    return {"message": "Message published"}

# Step 8: Background task to listen to Redis channel and broadcast messages
async def redis_listener():
    pubsub = r.pubsub()
    await pubsub.subscribe('notifications')

    async for message in pubsub.listen():
        if message['type'] == 'message':
            await manager.broadcast(message['data'])

# Step 9: Start the Redis listener in the background when the app starts
@app.on_event("startup")
async def start_redis_listener():
    asyncio.create_task(redis_listener())

# Step 10: Serve static files (optional, for testing)
app.mount(
    "/", 
    StaticFiles(directory="static", html=True), 
    name="static")    
