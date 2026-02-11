from fastapi import Request
from common.apirouter import APIRouterPro
from common.health.health_util import health_checker, default_health_check_handler


health_controller = APIRouterPro(order_num=0, tags=['健康检查'])


@health_controller.get(
    '/health',
    summary='健康检查接口',
    description='用于Consul健康检查'
)
async def health_check(request: Request):
    return await default_health_check_handler(request)