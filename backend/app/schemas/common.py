"""
Any 是“万能类型”，表示“可以是任意类型”，使用它会放弃类型检查。
TypeVar 是“类型变量”，表示“可以是任意类型，但一旦确定就必须保持一致”，它用于保持类型安全。
Generic 是“泛型基类”，用于定义泛型类或泛型函数，让 TypeVar 能在整个类或函数中生效。
"""
from typing import TypeVar,Any,Generic
from pydantic import BaseModel

# 定义一个类型变量 T，可以是任意类型
T = TypeVar("T")

# 通用响应
class ResponseModel(BaseModel,Generic[T]):
    code:int = 200
    message:str = "success"
    data:T|None = None

# 通用分页格式
class PaginatedData(BaseModel,Generic[T]):
    page:int
    size:int
    total:int
    items:list[T]

# 通用分页响应
class PaginatedResponse(BaseModel,Generic[T]):
    code:int = 200
    message:str = "success"
    data:PaginatedData[T]