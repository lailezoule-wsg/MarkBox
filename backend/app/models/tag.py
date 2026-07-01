from typing import TYPE_CHECKING
from sqlalchemy import Integer,String,Boolean,ForeignKey
from sqlalchemy.orm import Mapped,mapped_column,relationship

from app.models.user import Base
# ============ 类型检查时导入（避免循环导入） ============
if TYPE_CHECKING:
    from app.models.user import User
    from app.models.bookmark import Bookmark

class Tag(Base):
    __tablename__ = "tags"

    id:Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    name:Mapped[str] = mapped_column(String(50))
    user_id:Mapped[int] = mapped_column(Integer,ForeignKey("users.id"))

    user:Mapped["User"] = relationship(
        "User",
        back_populates="tags",
        lazy="selectin"
    )
    bookmarks: Mapped[list["Bookmark"]] = relationship(
        "Bookmark",
        secondary="bookmark_tags",
        back_populates="tags",
        lazy="selectin",
    )