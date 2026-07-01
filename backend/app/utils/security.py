import bcrypt
from datetime import datetime,timedelta,timezone

from jose import jwt

from app.config import settings
# bytes 是 Python 中用于表示二进制数据的内置类型，它是一系列 0-255 之间的整数组成的不可变序列

# 加密
def hash_password(password:str):
    # 字符串 -》 字节
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes,salt)
    # 字节 -》 字符串
    return hashed.decode("utf-8")

# 密码校验
def verify_password(input_password:str,stored_password:str):
    input_password_bytes = input_password.encode("utf-8")
    stored_password_bytes = stored_password.encode("utf-8")
    return bcrypt.checkpw(input_password_bytes,stored_password_bytes)

# 创建token
def create_access_token(user_id:int):
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "exp": expire, "type": "access"}
    return jwt.encode(payload,key=settings.SECRET_KEY,algorithm=settings.ALGORITHM)

# 解析token
def decode_token(token:str):
    return jwt.decode(token,key=settings.SECRET_KEY,algorithms=settings.ALGORITHM)

# 刷新token
def create_refresh_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    payload = {"sub": str(user_id), "exp": expire, "type": "refresh"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


"""
bcrypt 是一个专门用于密码哈希的库，它的核心作用是：将用户密码安全地存储到数据库中，
即使数据库泄露，攻击者也无法还原原始密码。

1. 生成密码哈希（注册时）:
# 用户输入的密码（字符串）
password = "my_secret_password"
# 将密码编码为字节，并生成哈希
salt = bcrypt.gensalt()          # 生成随机盐值
hashed = bcrypt.hashpw(password.encode("utf8"), salt)
print(f"原始密码: {password}")
print(f"哈希后的密码: {hashed.decode('utf8')}")
# 输出示例: $2b$12$Kx...（60字符的字符串）

2. 验证密码（登录时）：
# 数据库中存储的哈希（从数据库读取）
stored_hash = b"$2b$12$Kx..."  # 通常是 bytes，如果不是需要encode
# 用户登录时输入的密码
input_password = "my_secret_password"
# 验证
if bcrypt.checkpw(input_password.encode("utf8"), stored_hash):
    print("✅ 密码正确！")
else:
    print("❌ 密码错误！")

"""