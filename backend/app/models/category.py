from typing import TYPE_CHECKING
from datetime import datetime,timezone
from sqlalchemy import DateTime,String,Integer,Boolean,func,ForeignKey
from sqlalchemy.orm import Mapped,mapped_column,relationship

from app.models.user import Base

# ============ 类型检查时导入（避免循环导入） ============
if TYPE_CHECKING:
    from app.models.user import User
    from app.models.bookmark import Bookmark

class Category(Base):
    __tablename__ = "categories"

    id:Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    name:Mapped[str] = mapped_column(String(255))
    user_id:Mapped[int] = mapped_column(Integer,ForeignKey("users.id"))

    created_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),server_default=func.now()
    )
    updated_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    user:Mapped["User"] = relationship(
        "User",
        back_populates="categories",
        lazy="selectin"
    )
    bookmarks: Mapped[list["Bookmark"]] = relationship(
        "Bookmark", 
        back_populates="category", 
        lazy="selectin"
    )
