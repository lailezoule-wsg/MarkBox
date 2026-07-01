
import asyncio
from functools import wraps
from typing import Annotated
from sqlalchemy import select,func,or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import HTTPException,status

from app.schemas.bookmark import BookmarkCreate,BookmarkResponse,BookmarkUpdate
from app.models.bookmark import Bookmark,bookmark_tags
from app.models.user import User
from app.models.tag import Tag

from app.tasks.logger import logger

class BookmarkService:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def get_by_user_url(self,user:User,url:str):
        results = await self.db.execute(
            select(Bookmark).where(Bookmark.user_id == user.id , Bookmark.url == url)
        )
        return results.scalar_one_or_none()

    async def create(self,user:User,data:BookmarkCreate):
        if await self.get_by_user_url(user,data.url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="标签url已存在"
            )
        bookmark = Bookmark(
            url=data.url,
            category_id=data.category_id,
            is_private=data.is_private,
            user_id=user.id,
        )
        self.db.add(bookmark)
        await self.db.flush()
        await self.db.refresh(bookmark)
        return bookmark
    
    async def get_by_id(self, bookmark_id:int, user:User,load_tags:bool=False,load_category:bool=False):
        query = select(Bookmark).where(
            Bookmark.id == bookmark_id,
            Bookmark.user_id == user.id
        )
        # ✅ 预加载关联（避免 N+1）
        if load_tags:
            query = query.options(selectinload(Bookmark.tags))
        
        if load_category:
            query = query.options(selectinload(Bookmark.category))
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def update(self, bookmark_id: int, user:User, data:BookmarkUpdate):
        bookmark = await self.get_by_id(bookmark_id, user)
        if not bookmark:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="标签不存在"
            )
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(bookmark, key, value)
        await self.db.flush()
        await self.db.refresh(bookmark)
        return bookmark
    
    async def delete(self, bookmark_id:int, user:User):
        bookmark = await self.get_by_id(bookmark_id, user)
        if not bookmark:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="标签不存在"
            )
        await self.db.delete(bookmark)
        return True
    
    async def get_list(
        self,
        user: User,
        offset: int,
        size: int,
        sort_by: str = "created_at",
        order: str = "desc",
        category_id: int | None = None,
        tag_id: int | None = None,
        q: str | None = None,
        is_private: bool | None = None,
    ):
        query = select(Bookmark).where(Bookmark.user_id == user.id)
        count_query = select(func.count(Bookmark.id)).where(Bookmark.user_id == user.id)
        if category_id is not None:
            query = query.where(Bookmark.category_id == category_id)
            count_query = count_query.where(Bookmark.category_id == category_id)

        if tag_id is not None:
            """
            bookmark_tags.c  # Column 集合（c = columns）
            # 访问表中的所有列
            # bookmark_tags.c.bookmark_id  → 访问 bookmark_id 列
            # bookmark_tags.c.tag_id       → 访问 tag_id 列
            """
            query = query.join(bookmark_tags).where(bookmark_tags.c.tag_id == tag_id)
            count_query = count_query.join(bookmark_tags).where(bookmark_tags.c.tag_id == tag_id)

        if q:
            keyword = f"%{q}%"
            condition = or_(
                Bookmark.title.ilike(keyword),
                Bookmark.url.ilike(keyword),
                Bookmark.description.ilike(keyword),
            )
            query = query.where(condition)
            count_query = count_query.where(condition)

        if is_private is not None:
            query = query.where(Bookmark.is_private == is_private)
            count_query = count_query.where(Bookmark.is_private == is_private)

        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        total = int(total) if total else 0

        """
        getattr(Bookmark, sort_by, Bookmark.created_at) 动态获取 Bookmark 模型中的列对象（如 Bookmark.title），
        然后通过 .asc() 或 .desc() 设置排序方向。这种方式让排序字段由用户输入动态决定，同时通过白名单验证确保安全，
        避免了大量的 if-elif 判断。

        Bookmark,           sort_by,        Bookmark.created_at
        SQLAlchemy模型类,    字段名字符串,    默认列对象
        """
        sort_column = getattr(Bookmark, sort_by, Bookmark.created_at)
        """
        order_by() 确实支持字符串参数，如 "created_at DESC"。但在生产环境中，
        推荐使用列对象方式（getattr）或结合白名单验证，以确保类型安全和防止 SQL 注入。
        字符串方式虽然简洁，但需要确保用户输入经过严格验证。
        """
        if order == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        query = query.offset(offset).limit(size)
        results = await self.db.execute(query)
        result = results.scalars().all()
        return total,result
    
    async def get_by_bookmark_id(self, bookmark_id:int):
        result = await self.db.execute(
            select(Bookmark).where(Bookmark.id == bookmark_id)
        )
        return result.scalar_one_or_none()
    
    async def update_metadata(self, bookmark_id:int, metadata:dict):
        bookmark = await self.get_by_bookmark_id(bookmark_id)
        if bookmark:
            if metadata.get("title"):
                bookmark.title = metadata["title"]
            if metadata.get("description"):
                bookmark.description = metadata["description"]
            if metadata.get("favicon"):
                bookmark.favicon = metadata["favicon"]
            logger.info(f"✅ 书签 {bookmark_id} 元数据更新成功: title={bookmark.title}, description={bookmark.description}, favicon={bookmark.favicon}")
            await self.db.flush()
            await self.db.refresh(bookmark)
        return bookmark
    
    async def get_stats(self, user:User):
        total_result = await self.db.execute(
            select(func.count(Bookmark.id)).where(Bookmark.user_id == user.id)
        )
        total = total_result.scalar()

        category_result = await self.db.execute(
            select(Bookmark.category_id, func.count(Bookmark.id))
            .where(Bookmark.user_id == user.id)
            .group_by(Bookmark.category_id)
        )
        category_distribution = [
            {"category_id": row[0], "count": row[1]}
            for row in category_result.all()
        ]

        return {"total": total, "category_distribution": category_distribution}
    
    async def add_tags(self, bookmark_id: int, user: User, tag_ids: list[int]):
        bookmark = await self.get_by_id(bookmark_id, user,load_tags=True)
        if not bookmark:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="书签不存在",
            )
         # 2. 通过集合 过滤已存在的标签
        existing_tag_ids = {tag.id for tag in bookmark.tags}
        new_tag_ids = [tid for tid in tag_ids if tid not in existing_tag_ids]
        
        if not new_tag_ids:
            # 没有新标签，直接返回
            return bookmark
        
        # 3. 查询新标签（只查属于该用户的）
        result = await self.db.execute(
            select(Tag).where(
                Tag.id.in_(new_tag_ids),
                Tag.user_id == user.id
            )
        )
        new_tags = result.scalars().all()
        
        # 4. 批量添加
        bookmark.tags.extend(new_tags)
        await self.db.flush()
        await self.db.refresh(bookmark)
        return bookmark