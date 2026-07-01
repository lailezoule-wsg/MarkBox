import os
import uuid
from fastapi import APIRouter,Depends,HTTPException,status,UploadFile,File
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User
from app.dependencies import get_current_admin,get_current_user,get_db
from app.utils.security import create_access_token,create_refresh_token,decode_token

from app.schemas.common import ResponseModel
from app.schemas.user import (
    UserResponse,UserRegister,UserLogin,TokenResponse,RefreshTokenRequest,UserUpdate
)

from app.services.user import UserService


router = APIRouter(prefix="/api/users",tags=["用户"])

@router.post("/register", response_model=ResponseModel[UserResponse])
async def register(data:UserRegister,db:AsyncSession=Depends(get_db)):
    userService = UserService(db)
    user = await userService.register(data)
    return ResponseModel(data=UserResponse.model_validate(user))

@router.post("/login",response_model=ResponseModel[TokenResponse])
async def login(data:UserLogin,db:AsyncSession=Depends(get_db)):
    userService = UserService(db)
    user = await userService.authenticate(data.username,data.password)
    tokens = TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )
    return ResponseModel(data=tokens)

@router.post("/refresh",response_model=ResponseModel[TokenResponse])
async def refresh(data:RefreshTokenRequest,current_user:User=Depends(get_current_user)):
    try:
        payload = decode_token(data.refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无效的 refresh token",
            )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 无效或已过期",
        )
    tokens = TokenResponse(
        access_token=create_access_token(current_user.id),
        refresh_token=create_refresh_token(current_user.id),
    )
    return ResponseModel(data=tokens)

@router.get("/me",response_model=ResponseModel[UserResponse])
async def me(current_user:User=Depends(get_current_user)):
    return ResponseModel(data = UserResponse.model_validate(current_user))

@router.put("/me",response_model=ResponseModel[UserResponse])
async def update_user(
    data:UserUpdate,
    curent_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
    ):
    userService = UserService(db)
    user = await userService.update_user(curent_user,data)
    return ResponseModel(data=UserResponse.model_validate(user))

@router.post("/me/avatar",response_model=ResponseModel[UserResponse])
async def update_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    allowed_types = {"image/jpeg", "image/png", "image/gif"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 jpg/png/gif 格式",
        )
    content = await file.read()
    if len(content) > 2 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件大小不能超过 2MB",
        )
    filename = str(file.filename)
    ext = filename.split(".", 1)[-1] if "." in filename else "png"
    filename = f"{uuid.uuid4().hex}.{ext}"
    avatar_dir = os.path.join(settings.UPLOAD_DIR, "avatars")
    os.makedirs(avatar_dir, exist_ok=True)
    filepath = os.path.join(avatar_dir, filename)

    with open(filepath,"wb") as f:
        f.write(content)

    avatar_url = f"/uploads/avatars/{filename}"
    service = UserService(db)
    user = await service.update_avatar(current_user, avatar_url)
    return ResponseModel(data=UserResponse.model_validate(user))
