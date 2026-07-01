
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException,status

from app.models.tag import Tag
from app.models.user import User
from app.schemas.tag import TagCreate,TagResponse,TagUpdate

class TagService:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_id(self,user:User,id:int):
        results = await self.db.execute(
            select(Tag).where(Tag.id == id , Tag.user_id == user.id)
        )
        return results.scalar_one_or_none()

    # 同一个用户不能创建相同的标签
    async def get_by_user_name(self,user:User,name:str):
        results = await self.db.execute(
            select(Tag).where(Tag.name == name , Tag.user_id == user.id)
        )
        return results.scalar_one_or_none()

    async def create_tag(self,user:User,data:TagCreate):
        if await self.get_by_user_name(user,data.name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="标签名称已存在"
            )

        tag = Tag(name=data.name,user_id=user.id)
        self.db.add(tag)
        await self.db.flush()
        await self.db.refresh(tag)
        return tag
    
    async def get_list(self,user:User):
        results =await self.db.execute(
            select(Tag).where(Tag.user_id == user.id)
        )
        # results.scalars().all() 返回的时 Sequence
        # Sequence： 是 Python 中一种有序的、可索引的、可迭代的数据结构
        return results.scalars().all()
    
    async def update_tag(self,user:User,tag_id:int,data:TagUpdate):
        tag = await self.get_by_id(user,tag_id)
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="标签不存在"
            )
        tag.name = data.name
        await self.db.flush()
        await self.db.refresh(tag)
        return tag
    
    async def delete_tag(self,user:User,tag_id:int):
        tag = await self.get_by_id(user,tag_id)
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="标签不存在"
            )
        await self.db.delete(tag)
        return True