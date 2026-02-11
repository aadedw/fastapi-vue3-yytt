"""
日志查询相关Pydantic模型
定义日志查询的请求和响应数据结构
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from datetime import datetime


class LogQueryParams(BaseModel):
    """
    日志查询参数模型
    """
    # 日志级别（ERROR, WARNING, INFO, DEBUG等）
    level: Optional[List[str]] = Field(None, description="日志级别列表")
    
    # 日志分类（可以是模块名、服务名等）
    category: Optional[str] = Field(None, description="日志分类")
    
    # 日志内容关键字
    keyword: Optional[str] = Field(None, description="日志内容关键字")
    
    # 日志来源（应用名称）
    app_name: Optional[str] = Field(None, description="应用名称")
    
    # 日志时间范围 - 开始时间
    start_time: Optional[datetime] = Field(None, description="开始时间")
    
    # 日志时间范围 - 结束时间
    end_time: Optional[datetime] = Field(None, description="结束时间")
    
    # 分页参数 - 页码
    page: int = Field(1, description="页码", ge=1)
    
    # 分页参数 - 每页大小
    page_size: int = Field(10, description="每页大小", ge=1, le=100)
    
    # 排序字段
    sort_field: str = Field("time", description="排序字段")
    
    # 排序方向（asc或desc）
    sort_order: str = Field("desc", description="排序方向")
    
    @validator('sort_order')
    def validate_sort_order(cls, v):
        """
        验证排序方向
        """
        if v not in ['asc', 'desc']:
            raise ValueError('sort_order must be either asc or desc')
        return v
    
    @validator('level', pre=True)
    def validate_level(cls, v):
        """
        验证日志级别
        """
        if isinstance(v, str):
            return [v.strip() for v in v.split(',') if v.strip()]
        return v


class LogEntry(BaseModel):
    """
    日志条目模型
    """
    id: str = Field(description="日志ID")
    time: datetime = Field(description="日志时间")
    level: str = Field(description="日志级别")
    category: str = Field(description="日志分类")
    app_name: str = Field(description="应用名称")
    environment: str = Field(description="运行环境")
    message: str = Field(description="日志内容")
    host: Optional[str] = Field(None, description="主机名")
    ip: Optional[str] = Field(None, description="IP地址")
    exception: Optional[str] = Field(None, description="异常信息")
    stacktrace: Optional[str] = Field(None, description="堆栈跟踪")
    
    class Config:
        from_attributes = True


class LogQueryResult(BaseModel):
    """
    日志查询结果模型
    """
    total: int = Field(description="总日志数")
    page: int = Field(description="当前页码")
    page_size: int = Field(description="每页大小")
    total_pages: int = Field(description="总页数")
    logs: List[LogEntry] = Field(description="日志列表")
    
    @validator('total_pages')
    def calculate_total_pages(cls, v, values):
        """
        计算总页数
        """
        if 'total' in values and 'page_size' in values:
            return (values['total'] + values['page_size'] - 1) // values['page_size']
        return v


class LogStats(BaseModel):
    """
    日志统计模型
    """
    total: int = Field(description="总日志数")
    by_level: Dict[str, int] = Field(description="按级别统计")
    by_category: Dict[str, int] = Field(description="按分类统计")
    by_app: Dict[str, int] = Field(description="按应用统计")
    time_range: Dict[str, Any] = Field(description="时间范围统计")


class LogLevelCount(BaseModel):
    """
    日志级别统计模型
    """
    level: str = Field(description="日志级别")
    count: int = Field(description="日志数量")
    percentage: float = Field(description="占比")
