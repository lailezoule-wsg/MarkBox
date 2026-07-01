from datetime import datetime
from pydantic import BaseModel,Field,EmailStr

# 用户注册
class UserRegister(BaseModel):
    username:str = Field(...,min_length=3,max_length=20,description="用户名")
    email:EmailStr = Field(...,description="邮箱")
    password:str = Field(...,description="密码")

# 用户登录
class UserLogin(BaseModel):
    username:str = Field(...,description="用户名")
    password:str = Field(...,description="密码")

# 用户更新
class UserUpdate(BaseModel):
    username: str | None = Field(None, min_length=3, max_length=50)
    email: EmailStr | None = None

# 用户信息返回
class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    avatar_url: str | None = None
    is_active: bool
    role: str
    created_at: datetime

    """
    model_config:
    这个配置决定了 Pydantic 模型是否自动从 ORM 对象或其他任意对象转换数据
    不加：不能直接从 ORM 对象创建
    user = User(id=1, username="john", email="john@example.com")
    response = UserResponse(user)  # ❌ 报错！

    加：可以直接从 ORM 对象创建
    user = User(id=1, username="john", email="john@example.com")
    response = UserResponse.model_validate(user)  # ✅ 成功！

    model_validate:
    设计哲学：明确性优于隐式性
    Pydantic v2 的设计理念
    从字典创建 → 显式使用 model_validate
    从 JSON 创建 → 显式使用 model_validate_json
    从 ORM 对象创建 → 显式使用 model_validate

    ❌ 隐式：UserResponse(user) 不够明确
    ✅ 显式：UserResponse.model_validate(user) 清楚表明"验证并转换"
    """
    model_config = {"from_attributes":True}

# token返回
"""
双 Token 设计（access_token + refresh_token）兼顾了安全性和用户体验：
access_token 短期有效保证安全，refresh_token 长期有效让用户无需频繁登录。
这是 OAuth 2.0 的标准实践，也是生产级应用的推荐方案。
"""
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

# token刷新请求
class RefreshTokenRequest(BaseModel):
    refresh_token: str
