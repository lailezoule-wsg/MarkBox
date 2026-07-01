import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.services.bookmark import BookmarkService
from app.utils.scraper import fetch_web_metadata
from app.utils.websocket import ws_manager

from app.database import async_session

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler())

async def run_fetch_task(bookmark_id: int, url: str, user_id: int):
    try:
        async with async_session() as session:
            try:
                await fetch_and_update_bookmark(bookmark_id, url, user_id, session)
                await session.commit()
                logger.info(f"✅ 书签 {bookmark_id} 更新成功")
            except SQLAlchemyError as e:
                await session.rollback()
                logger.error(f"❌ 书签 {bookmark_id} 数据库错误: {e}")
            except Exception as e:
                # 其他错误：回滚事务
                await session.rollback()
                logger.error(f"❌ 书签 {bookmark_id} 更新失败: {e}", exc_info=True)

    except Exception as e:
        logger.error(f"❌ update_bookmark 后台任务执行失败: {e}", exc_info=True)


async def fetch_and_update_bookmark(bookmark_id: int, url: str, user_id: int, db: AsyncSession):
    metadata = await fetch_web_metadata(url)

    service = BookmarkService(db)
    await service.update_metadata(bookmark_id, metadata)

    await ws_manager.send_to_user(
        user_id,
        {
            "type": "bookmark_fetched",
            "data": {
                "bookmark_id": bookmark_id,
                "title": metadata.get("title", ""),
                "description": metadata.get("description"),
            },
        },
    )
