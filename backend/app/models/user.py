from typing import TYPE_CHECKING
from datetime import datetime,timezone
from sqlalchemy import Boolean,DateTime,Integer,String,func
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship

# ============ 类型检查时导入（避免循环导入） ============
if TYPE_CHECKING:
    from app.models.bookmark import Bookmark
    from app.models.tag import Tag
    from app.models.category import Category

"""
DeclarativeBase :
所有数据库模型类必须继承的基类
它让类与数据库表建立关联
提供元数据（metadata）管理所有表

mapped_column - 列定义:
定义数据库表的列
指定列的类型、约束、默认值等

Mapped - 类型映射注解:
告诉 SQLAlchemy 这是一个映射到数据库列的属性
提供类型检查支持（IDE 可以识别类型）
与 mapped_column 配合使用
"""

class Base(DeclarativeBase):
    pass

class TimestampMixin:
    """
    参数	        一句话总结	                使用建议
    default	        Python 端生成默认值	        用于 UUID、复杂逻辑、依赖其他字段
    server_default	数据库端生成默认值	         时间戳、状态、所有静态默认值优先用这个
    onupdate	    SQLAlchemy 自动更新时间	    跨数据库项目的更新时间
    server_onupdate	数据库自动更新时间	        仅 MySQL 项目，或作为额外保障

    * 创建时间：用 server_default
    * 更新时间：用 server_default + onupdate（跨数据库兼容）
    * 如果是纯 MySQL 项目：加 server_onupdate 做双重保障
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

class User(TimestampMixin,Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    avatar_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    role: Mapped[str] = mapped_column(String(20), default="user")

    categories:Mapped[list["Category"]] = relationship(
        "Category",
        back_populates="user",
        lazy="selectin"
    )
    tags:Mapped[list["Tag"]] = relationship(
        "Tag",
        back_populates="user",
        lazy="selectin"
    )
    bookmarks:Mapped[list["Bookmark"]] = relationship(
        "Bookmark",
        back_populates="user",
        lazy="selectin"
    )
