from typing import Annotated
from fastapi import APIRouter,Depends,BackgroundTasks,Query,HTTPException,status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user,get_db,PaginationParams
from app.schemas.common import ResponseModel,PaginatedResponse,PaginatedData
from app.schemas.bookmark import BookmarkCreate,BookmarkResponse,BookmarkUpdate,BookmarkAddTags,BookmarkAsyncData

from app.models.bookmark import Bookmark
from app.models.user import User

from app.services.bookmark import BookmarkService
from app.tasks.fetch_meta import run_fetch_task

router = APIRouter(prefix="/api/bookmarks",tags=["书签"])


"""
定义一次，到处使用
Annotated 需要至少两个参数：类型 + 依赖/验证
类型别名应使用驼峰命名（惯例）
"""
CurrentUser = Annotated[User,Depends(get_current_user)]
DbSession = Annotated[AsyncSession,Depends(get_db)]

@router.post("/",response_model=ResponseModel[BookmarkResponse])
async def create_bookmark(
    data:BookmarkCreate,
    background_tasks: BackgroundTasks,
    current_user:CurrentUser,
    db:DbSession
):
    service = BookmarkService(db)
    bookmark = await service.create(current_user, data)

    await db.commit()  # 提交事务，确保 bookmark.id 可用

    """
    BackgroundTasks 用于在返回 HTTP 响应后异步执行耗时操作（如发送邮件、生成缩略图），提升用户体验。
    只需要 background_tasks.add_task(函数, 参数) 即可，任务函数会独立于主请求执行
    """
    background_tasks.add_task(
        run_fetch_task, bookmark.id, bookmark.url, current_user.id
    )
    return ResponseModel(data=BookmarkResponse.model_validate(bookmark))

@router.post("/async_data",response_model=ResponseModel)
async def create_bookmark_async(
    data:BookmarkAsyncData,
    background_tasks: BackgroundTasks,
    current_user:CurrentUser,
    db:DbSession
):
    service = BookmarkService(db)
    bookmark = await service.get_by_id(data.bookmark_id, current_user)
    if not bookmark:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="标签不存在"
        )
    # 立即返回响应，异步任务在后台执行
    background_tasks.add_task(run_fetch_task, bookmark.id, bookmark.url, current_user.id)
    return ResponseModel(message="元数据抓取任务已异步启动")

@router.get("/",response_model=PaginatedResponse[BookmarkResponse])
async def list_bookmarks(
    pagination: Annotated[PaginationParams, Depends()],
    current_user:CurrentUser,
    db:DbSession,
    sort_by: Annotated[str, Query(pattern="^(created_at|title)$")] = "created_at",
    order: Annotated[str, Query(pattern="^(asc|desc)$")] = "desc",
    category_id: int | None = None,
    tag_id: int | None = None,
    q: str | None = None,
    is_private: bool | None = None
):
    service = BookmarkService(db)
    total , items = await service.get_list(
        user=current_user,
        offset=pagination.offset,
        size=pagination.size,
        sort_by=sort_by,
        order=order,
        category_id=category_id,
        tag_id=tag_id,
        q=q,
        is_private=is_private,
    )
    bookmark_responses = [BookmarkResponse.model_validate(b) for b in items]
    #自动推断为 PaginatedData[BookmarkResponse]
    paginated_data = PaginatedData(
        page=pagination.page,
        size=pagination.size,
        total=total,
        items=bookmark_responses,
    )
    return PaginatedResponse(
        code=200,
        message="success",
        data=paginated_data,
    )
    """
    PaginatedData[BookmarkResponse] 和 PaginatedResponse[BookmarkResponse] 
    都要加 [BookmarkResponse]，
    因为它们是不同的泛型类实例化。PaginatedData 需要知道 items 的类型，
    PaginatedResponse 需要知道 data 的类型。
    两者必须保持一致，确保类型安全
    """
    # 指定 items 是 BookmarkResponse 列表
    # paginated_data = PaginatedData[BookmarkResponse](
    #     page=pagination.page,
    #     size=pagination.size,
    #     total=total,
    #     items=bookmark_responses,
    # )
    # 指定 data 是 PaginatedData[BookmarkResponse]
    # return PaginatedResponse[BookmarkResponse](
    #     code=200,
    #     message="success",
    #     data=paginated_data,
    # )

@router.get("/stats", response_model=ResponseModel)
async def bookmark_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = BookmarkService(db)
    stats = await service.get_stats(current_user)
    return ResponseModel(data=stats)

@router.get("/{bookmark_id}", response_model=ResponseModel[BookmarkResponse])
async def get_bookmark(
    bookmark_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = BookmarkService(db)
    bookmark = await service.get_by_id(bookmark_id, current_user)
    if not bookmark:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="标签不存在"
        )
    return ResponseModel(data=BookmarkResponse.model_validate(bookmark))

@router.put("/{bookmark_id}", response_model=ResponseModel[BookmarkResponse])
async def update_bookmark(
    bookmark_id: int,
    data: BookmarkUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = BookmarkService(db)
    bookmark = await service.update(bookmark_id, current_user, data)
    return ResponseModel(data=BookmarkResponse.model_validate(bookmark))

@router.post("/{bookmark_id}/tags", response_model=ResponseModel[BookmarkResponse])
async def add_tags(
    bookmark_id: int,
    data: BookmarkAddTags,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = BookmarkService(db)
    bookmark = await service.add_tags(bookmark_id, current_user, data.tag_ids)
    return ResponseModel(data=BookmarkResponse.model_validate(bookmark))

@router.delete("/{bookmark_id}",response_model=ResponseModel)
async def delete_bookmark(
    bookmark_id:int,
    current_user:CurrentUser,
    db:DbSession
):
    service = BookmarkService(db)
    await service.delete(bookmark_id,current_user)
    return ResponseModel(message="删除成功")
