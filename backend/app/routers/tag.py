
from fastapi import APIRouter,HTTPException,Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db,get_current_user

from app.schemas.common import ResponseModel
from app.schemas.tag import TagResponse,TagCreate,TagUpdate
from app.models.user import User
from app.models.tag import Tag
from app.services.tag import TagService

router = APIRouter(prefix="/api/tags",tags=["标签"])

@router.post("/",response_model=ResponseModel[TagResponse])
async def create_tag(
    data:TagCreate,
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    tagService = TagService(db)
    tag = await tagService.create_tag(user=current_user,data=data)
    return ResponseModel(data=TagResponse.model_validate(tag))

@router.get("/",response_model=ResponseModel[list[TagResponse]])
async def list_tags(
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    tagService = TagService(db)
    tags = await tagService.get_list(user=current_user)
    return ResponseModel(data=[TagResponse.model_validate(t) for t in tags])

@router.put("/{tag_id}",response_model=ResponseModel[TagResponse])
async def update_tag(
    tag_id:int,
    data:TagUpdate,
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    tagService = TagService(db)
    tag = await tagService.update_tag(user=current_user,tag_id=tag_id,data=data)
    return ResponseModel(data=TagResponse.model_validate(tag))

@router.delete("/{tag_id}",response_model=ResponseModel)
async def delete_tag(
    tag_id:int,
    current_user:User=Depends(get_current_user),
    db:AsyncSession=Depends(get_db)
):
    tagService = TagService(db)
    tag = await tagService.delete_tag(user=current_user,tag_id=tag_id)
    return ResponseModel(message="删除成功")