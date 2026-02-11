"""
服务器监控相关Pydantic模型
定义API请求和响应的数据结构
"""
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class CpuInfo(BaseModel):
    """
    CPU信息模型
    """
    model_config = ConfigDict(alias_generator=lambda x: x[0].lower() + x[1:].replace('_', ''))
    
    cpu_num: int = Field(description='CPU核心数')
    used: float = Field(description='用户使用百分比')
    sys: float = Field(description='系统使用百分比')
    free: float = Field(description='空闲百分比')


class MemoryInfo(BaseModel):
    """
    内存信息模型
    """
    model_config = ConfigDict(alias_generator=lambda x: x[0].lower() + x[1:].replace('_', ''))
    
    total: str = Field(description='总内存')
    used: str = Field(description='已使用内存')
    free: str = Field(description='空闲内存')
    usage: float = Field(description='内存使用率')


class SysInfo(BaseModel):
    """
    系统信息模型
    """
    model_config = ConfigDict(alias_generator=lambda x: x[0].lower() + x[1:].replace('_', ''))
    
    computer_ip: str = Field(description='服务器IP')
    computer_name: str = Field(description='服务器名称')
    os_name: str = Field(description='操作系统名称')
    os_arch: str = Field(description='操作系统架构')
    user_dir: str = Field(description='用户目录')


class PyInfo(BaseModel):
    """
    Python信息模型
    """
    model_config = ConfigDict(alias_generator=lambda x: x[0].lower() + x[1:].replace('_', ''))
    
    name: str = Field(description='Python进程名称')
    version: str = Field(description='Python版本')
    start_time: str = Field(description='启动时间')
    run_time: str = Field(description='运行时间')
    home: str = Field(description='Python安装路径')
    total: str = Field(description='总内存')
    used: str = Field(description='已使用内存')
    free: str = Field(description='空闲内存')
    usage: float = Field(description='内存使用率')


class SysFiles(BaseModel):
    """
    磁盘信息模型
    """
    model_config = ConfigDict(alias_generator=lambda x: x[0].lower() + x[1:].replace('_', ''))
    
    dir_name: str = Field(description='磁盘路径')
    sys_type_name: str = Field(description='文件系统类型')
    type_name: str = Field(description='磁盘类型')
    total: str = Field(description='总容量')
    used: str = Field(description='已使用容量')
    free: str = Field(description='可用容量')
    usage: str = Field(description='使用率')


class ServerMonitorModel(BaseModel):
    """
    服务器监控信息模型
    """
    model_config = ConfigDict(alias_generator=lambda x: x[0].lower() + x[1:].replace('_', ''))
    
    cpu: Optional[CpuInfo] = Field(description='CPU相关信息')
    py: Optional[PyInfo] = Field(description='Python相关信息')
    mem: Optional[MemoryInfo] = Field(description='内存相关信息')
    sys: Optional[SysInfo] = Field(description='服务器相关信息')
    sys_files: Optional[List[SysFiles]] = Field(description='磁盘相关信息')


class ServiceInstanceModel(BaseModel):
    """
    服务实例模型
    """
    service_id: str = Field(description='服务ID')
    service_name: str = Field(description='服务名称')
    address: str = Field(description='服务地址')
    port: int = Field(description='服务端口')
    tags: List[str] = Field(description='服务标签')
    status: str = Field(description='服务状态')


class ServiceMonitorModel(BaseModel):
    """
    服务监控信息模型
    """
    total_services: int = Field(description='总服务数')
    healthy_services: int = Field(description='健康服务数')
    unhealthy_services: int = Field(description='不健康服务数')
    services: List[ServiceInstanceModel] = Field(description='服务列表')


class MetricsModel(BaseModel):
    """
    指标信息模型
    """
    metric_name: str = Field(description='指标名称')
    metric_value: float = Field(description='指标值')
    timestamp: int = Field(description='时间戳')
    labels: dict = Field(description='指标标签')


class MetricsResponseModel(BaseModel):
    """
    指标响应模型
    """
    metrics: List[MetricsModel] = Field(description='指标列表')
    total: int = Field(description='指标总数')
