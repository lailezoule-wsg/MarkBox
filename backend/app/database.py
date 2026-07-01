from sqlalchemy.ext.asyncio import AsyncSession,async_sessionmaker,create_async_engine

from app.config import settings

"""
SQLAlchemy 团队设计的标准使用模式:
# 三步固定流程（类似"三明治"）
engine = create_async_engine(url)           # 1️⃣ 创建引擎
async_session = async_sessionmaker(engine)   # 2️⃣ 创建工厂
session = async_session()                    # 3️⃣ 创建会话（使用时）
"""

engine = create_async_engine(
    url=settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=10,        # 基础连接池大小
    max_overflow=20,     # 额外连接数
    pool_timeout=30,     # 获取连接超时
)
"""
class_：指定会话类,默认时session（同步）
expire_on_commit： 控制对象过期行为，默认行为（True）；  推荐：False（提交后不过期	✅ 避免意外查询，性能更好）
"""
async_session = async_sessionmaker(engine,class_=AsyncSession,expire_on_commit=False)