# Annotated : 用于给类型添加额外的元数据/上下文信息
from typing import Annotated

from app.config import settings
from app.database import async_session

from fastapi import Depends,HTTPException,Query,status
from fastapi.security import OAuth2PasswordBearer
from app.models.user import User

from jose import JWTError,jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

"""
告诉 FastAPI：我们的 API 使用 OAuth2 的 password 认证流程
指定登录接口：客户端需要访问 /api/users/login 来获取 token
创建依赖注入工具：可以在路由中使用 oauth_scheme 来获取和验证 token
"""

"""
│ 1. 数据库会话管理 (get_db)                             │
│ 2. OAuth2 认证配置 (oauth2_scheme)                     │
│ 3. 获取当前用户 (get_current_user)                     │
│ 4. 管理员权限验证 (get_current_admin)                  │
│ 5. 分页参数封装 (PaginationParams)                     │
"""

# 1. 数据库会话管理 (get_db)          
# 依赖注入函数
async def get_db():
    # async_session() 会话实例
    # async with 退出时会自动调用 session.close()
    async with async_session() as session:  # 1️⃣ 创建会话
        try:                                 # 2️⃣ 异常处理
            yield session                    # 3️⃣ 返回会话给路由
            await session.commit()           # 4️⃣ 提交事务
        except Exception as e:               # 5️⃣ 捕获异常
            await session.rollback()         # 6️⃣ 回滚事务
            raise                            # 7️⃣ 重新抛出异常
        finally: # 加不加都行 async with 都会自动关闭
            await session.close()  # 显式关闭

# 2. OAuth2 认证配置 (oauth2_scheme)  
# OAuth2PasswordBearer 的本质就是：从请求头的 Authorization 字段中提取 Bearer <token>，并返回 token字符串
# tokenUrl 不是给后端用的，是给 Swagger UI 用的 
oauth_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/login")

# 3. 获取当前用户 (get_current_user)   返回用户信息（SQLAlchemy ORM 对象）
async def get_current_user(
        token:Annotated[str,Depends(oauth_scheme)],
        db:Annotated[AsyncSession,Depends(get_db)]
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token,settings.SECRET_KEY,settings.ALGORITHM)
        user_id = payload.get('sub')
        if user_id is None:
            raise credentials_exception
        user_id = int(user_id)
    except JWTError:
        raise credentials_exception
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception
    return user

# 4. 管理员权限验证 (get_current_admin)     
async def get_current_admin(
        current_user:Annotated[User,Depends(get_current_user)]
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )
    return current_user

# 5. 分页参数封装 (PaginationParams) 类
class PaginationParams:
    def __init__(
            self,
            page:Annotated[int,Query(ge=1)] = 1,
            size:Annotated[int,Query(ge=1,le=100)] = 20
    ):
        self.page = page
        self.size = size
        self.offset = (page - 1) * size