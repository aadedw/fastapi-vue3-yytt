from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AiChatHistoryVo(BaseModel):
    """
    AI对话历史记录表VO
    """
    history_id: Optional[int] = Field(None, description='历史记录ID')
    user_id: Optional[int] = Field(None, description='用户ID')
    session_id: str = Field(..., description='会话ID')
    message: Optional[str] = Field(None, description='用户消息')
    response: Optional[str] = Field(None, description='AI回复')
    model_name: Optional[str] = Field(None, description='使用的模型名称')
    temperature: Optional[float] = Field(None, description='温度参数')
    max_tokens: Optional[int] = Field(None, description='最大token数')
    usage: Optional[dict[str, int]] = Field(None, description='token使用情况')
    create_time: Optional[datetime] = Field(None, description='创建时间')
    update_time: Optional[datetime] = Field(None, description='更新时间')
    remark: Optional[str] = Field(None, description='备注')

    class Config:
        from_attributes = True


class AiChatHistoryQueryVo(BaseModel):
    """
    AI对话历史查询VO
    """
    user_id: Optional[int] = Field(None, description='用户ID')
    session_id: Optional[str] = Field(None, description='会话ID')
    model_name: Optional[str] = Field(None, description='使用的模型名称')
    start_time: Optional[datetime] = Field(None, description='开始时间')
    end_time: Optional[datetime] = Field(None, description='结束时间')


class AiChatHistoryPageQueryVo(BaseModel):
    """
    AI对话历史分页查询VO
    """
    page: int = Field(1, description='页码', ge=1)
    size: int = Field(10, description='每页大小', ge=1, le=100)
    query: Optional[AiChatHistoryQueryVo] = Field(None, description='查询条件')


class AiChatHistoryCreateVo(BaseModel):
    """
    AI对话历史创建VO
    """
    user_id: int = Field(..., description='用户ID')
    session_id: Optional[str] = Field(None, description='会话ID')
    message: str = Field(..., description='用户消息')
    response: str = Field(..., description='AI回复')
    model_name: str = Field(..., description='使用的模型名称')
    temperature: Optional[float] = Field(None, description='温度参数')
    max_tokens: Optional[int] = Field(None, description='最大token数')
    usage: Optional[dict[str, int]] = Field(None, description='token使用情况')
    remark: Optional[str] = Field(None, description='备注')