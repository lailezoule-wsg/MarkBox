from fastapi import APIRouter,Depends

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.common import ResponseModel
from app.schemas.category import CategoryCreate,CategoryResponse,CategoryUpdate
from app.dependencies import get_current_user,get_db

from app.models.user import User
from app.services.category import CategryService

router = APIRouter(prefix="/api/categories",tags=["分类"])

@router.post("/",response_model=ResponseModel[CategoryResponse])
async def create_category(
    data:CategoryCreate,
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    service = CategryService(db)
    category = await service.create(current_user,data)
    return ResponseModel(data=CategoryResponse.model_validate(category))

@router.get("/",response_model=ResponseModel[list[CategoryResponse]])
async def list_category(
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    service = CategryService(db)
    categories = await service.get_list(current_user)
    return ResponseModel(data=[CategoryResponse.model_validate(c) for c in categories])

@router.put("/{category_id}",response_model=ResponseModel[CategoryResponse])
async def update_category(
    category_id:int,
    data:CategoryUpdate,
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    service = CategryService(db)
    category = await service.update(current_user,category_id,data)
    return ResponseModel(data=CategoryResponse.model_validate(category))

@router.delete("/{category_id}",response_model=ResponseModel[CategoryResponse])
async def delete_category(
    category_id:int,
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    service = CategryService(db)
    await service.delete(current_user,category_id)
    return ResponseModel(message="删除成功")