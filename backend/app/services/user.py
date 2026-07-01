from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import HTTPException,status

from app.models.user import User
from app.schemas.user import UserRegister,UserUpdate
from app.utils.security import verify_password,hash_password

class UserService:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_username(self,username:str):
        result = await self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self,email:str):
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def register(self,data:UserRegister):
        if await self.get_by_username(data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在",
            )
        if await self.get_by_email(data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已存在",
            )
        
        user = User(
            username=data.username,
            email=data.email,
            hashed_password=hash_password(data.password),
        )
        self.db.add(user)      # 将 user 对象加入会话（内存中） 同步方法，不返回可等待对象
        await self.db.flush()  # 发送 SQL 到数据库,并执行，但事务未提交
        await self.db.refresh(user) # 从数据库重新加载对象，获取最新的数据
        return user
    
    async def authenticate(self,username:str,password:str):
        user = await self.get_by_username(username)
        if not user or not verify_password(password,user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名或密码错误"  + hash_password(password),
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="账号已被禁用",
            )
        return user
    
    async def update_user(self,user:User,data:UserUpdate):
        if data.username and user.username != data.username:
            if await self.get_by_username(data.username):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="用户名已存在",
                )
            user.username = data.username

        if data.email and data.email != user.email:
            if await self.get_by_email(data.email):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="邮箱已被注册",
                )
            user.email = data.email

        await self.db.flush()
        await self.db.refresh(user)
        return user
    
    async def update_avatar(self,user:User,avator_url:str):
        user.avatar_url = avator_url
        await self.db.flush()
        await self.db.refresh(user)
        return user


        
