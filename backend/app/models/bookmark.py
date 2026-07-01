from typing import TYPE_CHECKING
from datetime import datetime,timezone
from sqlalchemy import DateTime,Integer,String,func,Boolean,ForeignKey,Text,Table,Column
from sqlalchemy.orm import Mapped,mapped_column,relationship

from app.models.user import Base

# ============ 类型检查时导入（避免循环导入） ============
if TYPE_CHECKING:
    from app.models.user import User
    from app.models.tag import Tag
    from app.models.category import Category

# 定义中间表
bookmark_tags = Table(
    "bookmark_tags",  # 表名
    Base.metadata,     # 绑定元数据
    Column("bookmark_id", Integer, ForeignKey("bookmarks.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)
"""
Base.metadata 内部存储：
所有已定义的表结构（Table 对象）
表之间的关系（外键、约束）
表的创建/删除语句
数据库相关的元信息

Base.metadata 中注册的表信息，配合 SQLAlchemy 的字符串引用机制，让模型之间可以通过字符串名称相互引用
"""

class Bookmark(Base):
    __tablename__ = "bookmarks"

    id:Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True)
    url:Mapped[str] = mapped_column(String(500))
    title:Mapped[str] = mapped_column(String(255), default="")
    description:Mapped[str] = mapped_column(Text,nullable=True)
    favicon:Mapped[str] = mapped_column(String(255),nullable=True)
    is_private:Mapped[bool] = mapped_column(Boolean,server_default="false")
    user_id:Mapped[int] = mapped_column(Integer,ForeignKey("users.id"))
    category_id:Mapped[int|None] = mapped_column(Integer,ForeignKey("categories.id"), nullable=True)

    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())
    updated_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now(),onupdate=func.now())

    """
    知识点1：
    Mapped[User]：类必须在定义时已经存在
    Mapped["User"]：类可以稍后定义（前向引用）

    知识点2：
    📝 relationship 常用参数总结
        参数	            作用	                            示例
        "User"	            关联的模型类名	                    relationship("User")
        back_populates	    对应另一端的                        relationship 名称	back_populates="posts"
        lazy	            加载策略	                        lazy="selectin"
        uselist	            是否返回列表（False=一对一）	     uselist=False
        secondary	        多对多的中间表	                    secondary=user_role
        foreign_keys	    指定外键列	                        foreign_keys=[Post.user_id]
        cascade	            级联操作	                        cascade="all, delete-orphan"
    back_populates 让两个 relationship 双向关联;关联的是双方的属性

    知识点3：
    🚀 lazy 加载策略详解
    lazy 参数决定何时加载关联数据：

    策略	        说明	                            触发时机	        适用场景
    selectin        ✅ 推荐	单独发一条 SQL 批量加载	    访问属性时	        大多数场景，性能好
    joined	        用 JOIN 一次性加载	                查询主表时	         总是需要关联数据时
    raise	        禁止惰性加载	                    访问属性时抛异常	  防止 N+1 查询
    noload	        不加载	                            永不加载	        不需要关联数据
    """
    # 这个字段关联到 User 模型，当访问它时，使用 selectin 策略一次性加载关联数据。

    """
    记忆口诀：
    多对多用 secondary（中间表）
    一对多用 ForeignKey（外键）
    反向用 back_populates（双向关联）
    加载用 selectin（高效）
    """
    user:Mapped["User"] = relationship(
        "User",
        back_populates="bookmarks",
        lazy="selectin"
    )

    category: Mapped["Category | None"] = relationship(
        "Category", 
        back_populates="bookmarks", 
        lazy="selectin"
    )
    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        secondary=bookmark_tags,
        back_populates="bookmarks",
        lazy="selectin",
    )

"""
1. 一对多（One-to-Many）：一个 User 有多个 Post
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    
    # 一对多：一个用户有多个帖子
    posts: Mapped[List["Post"]] = relationship(
        "Post",                    # 关联的模型
        back_populates="user",     # 对应 Post 中的 relationship 名称
        lazy="selectin"            # 加载策略
    )

class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    
    # 多对一：多个帖子属于一个用户
    user: Mapped["User"] = relationship(
        "User",
        back_populates="posts",
        lazy="selectin"
    )
# 查询用户，自动加载他的所有帖子
user = session.query(User).first()
print(user.name)
for post in user.posts:  # ← 自动查询，不需要手动 JOIN
    print(post.title)

# 查询帖子，自动加载作者
post = session.query(Post).first()
print(post.title)
print(post.user.name)  # ← 自动查询作者

"""

"""
2. 一对一（One-to-One）：一个 User 有一个 Profile
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    
    # 一对一：一个用户有一个个人资料
    profile: Mapped["Profile"] = relationship(
        "Profile",
        back_populates="user",
        lazy="selectin",
        uselist=False  # ← 关键：表示一对一，不是列表
    )

class Profile(Base):
    __tablename__ = "profiles"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bio: Mapped[str] = mapped_column(String(500))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)
    
    user: Mapped["User"] = relationship(
        "User",
        back_populates="profile",
        lazy="selectin"
    )

user = session.query(User).first()
print(user.profile.bio)  # ← 直接访问，不用手动查询
"""

"""
3. 多对多（Many-to-Many）：一个 User 有多个 Role，一个 Role 有多个 User
from sqlalchemy import Table, Column, Integer, ForeignKey

# 关联表（中间表）
user_role = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("role_id", ForeignKey("roles.id"), primary_key=True)
)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    
    # 多对多：一个用户有多个角色
    roles: Mapped[List["Role"]] = relationship(
        "Role",
        secondary=user_role,  # ← 指定中间表
        back_populates="users",
        lazy="selectin"
    )

class Role(Base):
    __tablename__ = "roles"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    
    users: Mapped[List["User"]] = relationship(
        "User",
        secondary=user_role,
        back_populates="roles",
        lazy="selectin"
    )
user = session.query(User).first()
for role in user.roles:  # ← 自动查询该用户的所有角色
    print(role.name)
"""