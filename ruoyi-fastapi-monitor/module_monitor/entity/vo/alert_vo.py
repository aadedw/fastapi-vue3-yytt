"""
日志告警相关VO类
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class AlertRuleCondition(BaseModel):
    """
    告警规则条件
    """
    field: str = Field(..., description="字段名称")
    operator: str = Field(..., description="操作符")
    value: str = Field(..., description="比较值")


class AlertRuleNotification(BaseModel):
    """
    告警通知配置
    """
    type: str = Field(..., description="通知类型")
    recipients: List[str] = Field(..., description="接收者")
    enabled: bool = Field(default=True, description="是否启用")


class AlertRuleCreate(BaseModel):
    """
    创建告警规则请求
    """
    name: str = Field(..., description="规则名称")
    description: Optional[str] = Field(default="", description="规则描述")
    level: str = Field(..., description="告警级别")
    enabled: bool = Field(default=True, description="是否启用")
    check_interval: int = Field(default=60, description="检查间隔（秒）")
    conditions: List[AlertRuleCondition] = Field(..., description="告警条件")
    notifications: List[AlertRuleNotification] = Field(..., description="通知配置")


class AlertRuleUpdate(BaseModel):
    """
    更新告警规则请求
    """
    name: Optional[str] = Field(default=None, description="规则名称")
    description: Optional[str] = Field(default=None, description="规则描述")
    level: Optional[str] = Field(default=None, description="告警级别")
    enabled: Optional[bool] = Field(default=None, description="是否启用")
    check_interval: Optional[int] = Field(default=None, description="检查间隔（秒）")
    conditions: Optional[List[AlertRuleCondition]] = Field(default=None, description="告警条件")
    notifications: Optional[List[AlertRuleNotification]] = Field(default=None, description="通知配置")


class AlertRuleResponse(BaseModel):
    """
    告警规则响应
    """
    id: str = Field(..., description="规则ID")
    name: str = Field(..., description="规则名称")
    description: str = Field(..., description="规则描述")
    level: str = Field(..., description="告警级别")
    enabled: bool = Field(description="是否启用")
    check_interval: int = Field(description="检查间隔（秒）")
    conditions: List[AlertRuleCondition] = Field(description="告警条件")
    notifications: List[AlertRuleNotification] = Field(description="通知配置")
    created_at: datetime = Field(description="创建时间")
    updated_at: datetime = Field(description="更新时间")


class AlertRecordResponse(BaseModel):
    """
    告警记录响应
    """
    id: str = Field(..., description="记录ID")
    rule_id: str = Field(..., description="规则ID")
    rule_name: str = Field(..., description="规则名称")
    level: str = Field(..., description="告警级别")
    message: str = Field(..., description="告警消息")
    status: str = Field(..., description="告警状态")
    triggered_at: datetime = Field(description="触发时间")
    resolved_at: Optional[datetime] = Field(default=None, description="解决时间")


class AlertRuleQuery(BaseModel):
    """
    查询告警规则参数
    """
    page: int = Field(default=1, description="页码")
    page_size: int = Field(default=10, description="每页大小")
    name: Optional[str] = Field(default=None, description="规则名称")
    level: Optional[str] = Field(default=None, description="告警级别")
    enabled: Optional[bool] = Field(default=None, description="是否启用")
    create_time_start: Optional[datetime] = Field(default=None, description="创建时间开始")
    create_time_end: Optional[datetime] = Field(default=None, description="创建时间结束")


class AlertRecordQuery(BaseModel):
    """
    查询告警记录参数
    """
    page: int = Field(default=1, description="页码")
    page_size: int = Field(default=10, description="每页大小")
    rule_id: Optional[str] = Field(default=None, description="规则ID")
    rule_name: Optional[str] = Field(default=None, description="规则名称")
    level: Optional[str] = Field(default=None, description="告警级别")
    status: Optional[str] = Field(default=None, description="告警状态")
    trigger_time_start: Optional[datetime] = Field(default=None, description="触发时间开始")
    trigger_time_end: Optional[datetime] = Field(default=None, description="触发时间结束")
