from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional

T = TypeVar('T')


class ResponseBaseModel(BaseModel):
    code: int = Field(default=200, description='状态码')
    msg: str = Field(default='success', description='状态消息')


class DataResponseModel(ResponseBaseModel, Generic[T]):
    data: Optional[T] = Field(default=None, description='响应数据')


class DynamicResponseModel(ResponseBaseModel, Generic[T]):
    data: Optional[T] = Field(default=None, description='动态响应数据')
