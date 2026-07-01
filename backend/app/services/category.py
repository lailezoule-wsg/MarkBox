from fastapi import HTTPException,status

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.models.user import User
from app.schemas.category import CategoryCreate,CategoryUpdate


class CategryService:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_user_id(self,user:User,id:int):
        results = await self.db.execute(
            select(Category).where(Category.user_id == user.id , Category.id == id)
        )
        return results.scalar_one_or_none()

    async def get_by_user_name(self,user:User,name:str):
        results = await self.db.execute(
            select(Category).where(Category.user_id == user.id , Category.name == name)
        )
        return results.scalar_one_or_none()
    
    async def get_list(self,user:User):
        results = await self.db.execute(
            select(Category).where(Category.user_id == user.id)
        )
        return results.scalars().all()

    async def create(self,user:User,data:CategoryCreate):
        if await self.get_by_user_name(user,data.name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="分类名称已存在"
            )
        category = Category(name=data.name,user_id=user.id)
        self.db.add(category)
        await self.db.flush()
        await self.db.refresh(category)
        return category
    
    async def update(self,user:User,category_id:int,data:CategoryUpdate):
        category = await self.get_by_user_id(user,category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="分类不存在"
            )
        category.name = data.name
        await self.db.flush()
        await self.db.refresh(category)
        return category

    async def delete(self,user:User,category_id:int):
        category = await self.get_by_user_id(user,category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="分类不存在"
            )
        await self.db.delete(category)
        return True