"""
这段代码实现了一个 WebSocket 连接管理器，它的核心作用是：管理所有活跃的 WebSocket 连接，并支持向指定用户发送消息。
这是一个典型的 WebSocket 连接池，常用于：
实时通知（如消息提醒、订单状态更新）
聊天系统（私聊、群聊）
在线状态管理（用户上下线通知）
"""

import json
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self._connections: dict[int,WebSocket] = {}

    async def connect(self,user_id:int,websocket:WebSocket):
        await websocket.accept()
        self._connections[user_id] = websocket
    
    def disconnect(self,user_id:int):
        self._connections.pop(user_id,None)

    async def send_to_user(self,user_id:int,message:dict):
        ws = self._connections[user_id]
        if ws:
            await ws.send_text(json.dumps(message))

    async def send_ping(self):
        for user_id,websocket in self._connections.items():
            try:
                await websocket.send_text(json.dumps({"type":"ping"}))
            except Exception as e:
                self.disconnect(user_id)

ws_manager = ConnectionManager()
