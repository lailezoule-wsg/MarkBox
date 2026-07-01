import time

from contextlib import asynccontextmanager
from fastapi import FastAPI,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine
from app.models import Base

from app.routers import user
from app.routers import category
from app.routers import bookmark
from app.routers import ws
from app.routers import tag

# 生命周期管理器
@asynccontextmanager
async def lifespan(app:FastAPI):
    print(f"{settings.APP_NAME} is starting")
     # 启动时创建所有表
    # async with engine.begin() as conn:
    #     # 使用 run_sync 执行同步的 create_all 方法
    #     await conn.run_sync(Base.metadata.create_all)
    yield
    print(f"{settings.APP_NAME} is shutting down")

app = FastAPI(
    title=settings.APP_NAME,
    lifespan=lifespan
)

# allow_credentials:是否允许跨域请求携带身份凭证（如 Cookies、Authorization 头等）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(user.router)
app.include_router(category.router)
app.include_router(bookmark.router)
app.include_router(tag.router)
app.include_router(ws.router)


"""
@app.middleware("http"):
启动 FastAPI 时会注册中间件函数，但不会执行中间件代码
目的:注册中间件
作用：记录每个 HTTP 请求的详细信息，包括请求方法、路径、响应状态码和处理耗时
强制以下写法格式
"""
@app.middleware("http")
async def loggine_middle(request:Request,call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    print(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s")
    return response

"""
这是 FastAPI 中用于挂载子应用或静态文件目录的方法，让特定路径下的文件可以直接通过 HTTP 访问
app.mount(
    "/uploads",                                    # URL 路径前缀
    StaticFiles(directory=settings.UPLOAD_DIR),    # 挂载的应用/文件服务
    name="uploads"                                  # 路由名称（可选） 用于路由反向解析(url_path_for)
)
"""
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.APP_NAME}"}