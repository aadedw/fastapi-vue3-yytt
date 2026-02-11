from fastapi import Request
from typing import Dict, Any
import time


def health_checker(func):
    """
    健康检查装饰器
    
    用于装饰健康检查端点，提供统一的健康检查功能
    
    :param func: 健康检查函数
    :return: 装饰后的函数
    """
    async def wrapper(request: Request, *args, **kwargs):
        # 执行原始健康检查函数
        result = await func(request, *args, **kwargs)
        return result
    return wrapper


async def default_health_check_handler(request: Request) -> Dict[str, Any]:
    """
    默认的健康检查处理函数
    
    提供基本的健康状态信息，包括应用状态、时间戳和请求信息
    
    :param request: FastAPI Request对象
    :return: 健康检查结果
    """
    return {
        "status": "UP",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "service": "ruoyi-fastapi",
        "path": request.url.path,
        "method": request.method
    }


async def liveness_check(request: Request) -> Dict[str, Any]:
    """
    存活检查
    
    用于检查应用是否存活
    
    :param request: FastAPI Request对象
    :return: 存活检查结果
    """
    return {
        "status": "UP",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "check_type": "liveness"
    }


async def readiness_check(request: Request) -> Dict[str, Any]:
    """
    就绪检查
    
    用于检查应用是否就绪，可处理请求
    
    :param request: FastAPI Request对象
    :return: 就绪检查结果
    """
    # 这里可以添加更多的就绪检查逻辑，如数据库连接、Redis连接等
    return {
        "status": "UP",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "check_type": "readiness"
    }
