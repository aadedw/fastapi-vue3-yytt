from pydantic import BaseModel, Field, field_validator
from typing import Optional, List

class AIMessage(BaseModel):
    role: str = Field(..., description='角色：user或assistant', pattern='^(user|assistant)$')
    content: str = Field(..., description='消息内容', min_length=1, max_length=20000)
    
    @field_validator('role')
    def validate_role(cls, v):
        if v not in ['user', 'assistant']:
            raise ValueError('角色必须是user或assistant')
        return v


class AIChatRequest(BaseModel):
    message: str = Field(..., description='用户输入的消息', min_length=1, max_length=10000)
    history: Optional[List[AIMessage]] = Field(default=None, description='对话历史', max_items=50)
    model_name: Optional[str] = Field(default=None, description='模型名称')
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0, description='温度参数')
    max_tokens: Optional[int] = Field(default=None, ge=1, le=8192, description='最大输出token数')
    
    @field_validator('message')
    def validate_message(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('消息内容不能为空')
        return v


class AIChatResponse(BaseModel):
    response: str = Field(..., description='AI生成的回复')
    model_name: str = Field(..., description='使用的模型名称')
    usage: Optional[dict] = Field(default=None, description='token使用情况')


class AIStreamChatRequest(BaseModel):
    message: str = Field(..., description='用户输入的消息', min_length=1, max_length=10000)
    history: Optional[List[AIMessage]] = Field(default=None, description='对话历史', max_items=30)
    model_name: Optional[str] = Field(default=None, description='模型名称')
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0, description='温度参数')
    
    @field_validator('message')
    def validate_message(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('消息内容不能为空')
        return v


class AIHistoryRequest(BaseModel):
    user_id: Optional[int] = Field(default=None, description='用户ID', ge=1)


class AIHistoryResponse(BaseModel):
    history: List[AIMessage] = Field(..., description='对话历史记录')
    total: int = Field(..., description='历史记录总数', ge=0)


class AIBatchChatRequest(BaseModel):
    messages: List[str] = Field(..., description='批量消息列表', min_items=1, max_items=10)
    model_name: Optional[str] = Field(default=None, description='模型名称')
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0, description='温度参数')
    
    @field_validator('messages')
    def validate_messages(cls, v):
        if not v:
            raise ValueError('消息列表不能为空')
        for msg in v:
            if not msg or len(msg.strip()) == 0:
                raise ValueError('批量消息中的每条消息不能为空')
            if len(msg) > 5000:
                raise ValueError('批量消息中的每条消息长度不能超过5000字符')
        return v
