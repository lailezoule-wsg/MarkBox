import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from jose import jwt, JWTError

from app.config import settings

from sqlalchemy import select
from app.database import async_session
from app.models.user import User
from app.utils.websocket import ws_manager


router = APIRouter(tags=["WebSocket"])

logger = logging.getLogger(__name__)

@router.websocket("/ws/tasks")
async def websocket_endpoint(websocket: WebSocket, token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        sub = payload.get("sub")
        user_id = int(sub) if sub is not None else None
        if user_id is None:
            raise ValueError("Invalid user ID")
        async with async_session() as db:
            result = await db.execute(select(User).where(User.id == user_id))
            current_user = result.scalar_one_or_none()
        if not current_user:
            raise ValueError("user not found")
    except (JWTError, ValueError, Exception):
        logger.error("WebSocket connection failed: %s", exc_info=True)
        await websocket.close(code=4001, reason="认证失败")
        return

    await ws_manager.connect(current_user.id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(current_user.id)