from fastapi import Request, Depends
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from config.env import AppConfig, ConsulConfig
from utils.log_util import logger
from common.annotation.log_annotation import Log, BusinessType
from common.router import APIRouterPro
from config.get_db import get_db
from common.aspect.pre_auth import PreAuthDependency
from common.health.health_util import health_checker, default_health_check_handler

health_controller = APIRouterPro(
    prefix='/health', 
    order_num=1, 
    tags=['健康检查'], 
    auto_register=True,
    dependencies=[
        PreAuthDependency(
            exclude_routes=[
                {'path': '/health', 'methods': ['GET']}
            ]
        )
    ]
)

@health_controller.get('', summary='健康检查', description='用于Consul健康检查')
async def health_check(request: Request):
    """
    健康检查端点

    用于Consul服务注册时的健康检查，检查应用状态
    使用统一的健康检查模块实现
    """
    return await default_health_check_handler(request)
