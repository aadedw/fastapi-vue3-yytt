import os
import time
from datetime import datetime
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, applications, Request
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.responses import HTMLResponse

from common.router import auto_register_routers
from common.consul.consul_util import ConsulUtil
from config.env import AppConfig, ConsulConfig
from config.get_db import init_create_table
from config.get_redis import RedisUtil
from config.get_scheduler import SchedulerUtil
from exceptions.handle import handle_exception
from middlewares.handle import handle_middleware
from sub_applications.handle import handle_sub_applications
from utils.common_util import worship
from utils.log_util import logger

# Prometheus监控
from prometheus_fastapi_instrumentator import Instrumentator

# gRPC服务
# from grpc.server import start_grpc_server, stop_grpc_server
# import asyncio

# 分布式追踪
from telemetry.tracing import TracingConfig


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info(f'⏰️ {AppConfig.app_name}开始启动')
    worship()
    await init_create_table()
    app.state.redis = await RedisUtil.create_redis_pool()
    await RedisUtil.init_sys_dict(app.state.redis)
    await RedisUtil.init_sys_config(app.state.redis)
    await SchedulerUtil.init_system_scheduler()
    
    if ConsulConfig.consul_enabled:
        service_id = f'{ConsulConfig.consul_service_name}-{AppConfig.app_port}'
        tags = ConsulConfig.consul_service_tags.split(',')
        # 在Docker环境中，使用容器的实际IP地址或容器名称作为服务地址
        import socket
        host = None
        try:
            # 方法1: 尝试从环境变量获取服务地址
            if os.environ.get('APP_HOST') and os.environ.get('APP_HOST') != '0.0.0.0':
                host = os.environ.get('APP_HOST')
            else:
                # 方法2: 尝试获取连接到Consul的网络接口IP
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect((ConsulConfig.consul_host, ConsulConfig.consul_port))
                host = s.getsockname()[0]
                s.close()
        except Exception as e:
            logger.warning(f'获取容器IP地址失败: {e}')
        
        # 如果仍然无法获取IP地址或获取到的是0.0.0.0，使用容器名称
        if not host or host == '0.0.0.0':
            try:
                # 获取容器名称作为服务地址
                host = socket.gethostname()
                logger.info(f'使用容器名称作为服务地址: {host}')
            except Exception as e:
                logger.warning(f'获取容器名称失败: {e}')
                # 如果所有方法都失败，使用容器的服务名称（在Docker Compose中配置的服务名）
                host = 'ruoyi-backend-my'
        
        logger.info(f'使用服务地址注册到Consul: {host}:{AppConfig.app_port}')
            
        success = await ConsulUtil.register_service(
            service_name=ConsulConfig.consul_service_name,
            service_id=service_id,
            host=host,
            port=AppConfig.app_port,
            tags=tags,
            check_interval=ConsulConfig.consul_check_interval,
            check_timeout=ConsulConfig.consul_check_timeout,
        )
        if success:
            logger.info(f'✅ Consul服务注册成功: {ConsulConfig.consul_service_name}:{AppConfig.app_port}')
        else:
            logger.warning(f'❌ Consul服务注册失败: {ConsulConfig.consul_service_name}:{AppConfig.app_port}')
    
    # 初始化OpenTelemetry追踪
    TracingConfig.init_tracing(app)
    
    # 启动gRPC服务器
    # grpc_task = asyncio.create_task(start_grpc_server())
    
    logger.info(f'🚀 {AppConfig.app_name}启动成功')
    yield
    
    # 停止gRPC服务器
    # await stop_grpc_server()
    
    # 关闭OpenTelemetry追踪
    TracingConfig.shutdown_tracing()
    
    if ConsulConfig.consul_enabled and ConsulUtil._service_id:
        success = await ConsulUtil.deregister_service(
            host=ConsulConfig.consul_host,
            port=ConsulConfig.consul_port,
            service_id=ConsulUtil._service_id,
        )
        if success:
            logger.info(f'✅ Consul服务注销成功')
        else:
            logger.warning(f'❌ Consul服务注销失败')
        ConsulUtil.close()
    
    await RedisUtil.close_redis_pool(app)
    await SchedulerUtil.close_system_scheduler()


def setup_docs_static_resources(
    redoc_js_url: str = 'https://registry.npmmirror.com/redoc/2/files/bundles/redoc.standalone.js',
    redoc_favicon_url: str = 'https://fastapi.tiangolo.com/img/favicon.png',
    swagger_js_url: str = 'https://registry.npmmirror.com/swagger-ui-dist/5/files/swagger-ui-bundle.js',
    swagger_css_url: str = 'https://registry.npmmirror.com/swagger-ui-dist/5/files/swagger-ui.css',
    swagger_favicon_url: str = 'https://fastapi.tiangolo.com/img/favicon.png',
) -> None:
    """
    配置文档静态资源

    :param redoc_js_url: 用于加载ReDoc JavaScript的URL
    :param redoc_favicon_url: ReDoc要使用的favicon的URL
    :param swagger_js_url: 用于加载Swagger UI JavaScript的URL
    :param swagger_css_url: 用于加载Swagger UI CSS的URL
    :param swagger_favicon_url: Swagger UI要使用的favicon的URL
    :return:
    """

    def redoc_monkey_patch(*args, **kwargs) -> HTMLResponse:
        return get_redoc_html(
            *args,
            **kwargs,
            redoc_js_url=redoc_js_url,
            redoc_favicon_url=redoc_favicon_url,
        )

    def swagger_ui_monkey_patch(*args, **kwargs) -> HTMLResponse:
        return get_swagger_ui_html(
            *args,
            **kwargs,
            swagger_js_url=swagger_js_url,
            swagger_css_url=swagger_css_url,
            swagger_favicon_url=swagger_favicon_url,
        )

    applications.get_redoc_html = redoc_monkey_patch
    applications.get_swagger_ui_html = swagger_ui_monkey_patch


def create_app() -> FastAPI:
    """
    创建FastAPI应用

    :return: FastAPI对象
    """
    # 配置文档静态资源
    setup_docs_static_resources()
    # 初始化FastAPI对象
    app = FastAPI(
        title=AppConfig.app_name,
        description=f'{AppConfig.app_name}接口文档',
        version=AppConfig.app_version,
        lifespan=lifespan,
        root_path=AppConfig.app_root_path
    )
    
    # 添加健康检查端点
    @app.get('/health')
    async def health_check(request: Request):
        return {
            "status": "UP",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
            "service": "ruoyi-fastapi"
        }

    # 挂载子应用
    handle_sub_applications(app)
    # 加载中间件处理方法
    handle_middleware(app)
    # 加载全局异常处理方法
    handle_exception(app)
    # 自动注册路由
    auto_register_routers(app)
    
    # 配置Prometheus监控
    instrumentator = Instrumentator(
        should_group_status_codes=True,
        excluded_handlers=[r"/metrics", r"/docs", r"/redoc", r"/openapi.json"],
        env_var_name="ENABLE_METRICS",
        inprogress_labels=True,
    )
    # 配置默认的指标（新版本API）
    instrumentator.instrument(app)
    
    # 配置自定义指标（如业务指标）
    # 这里可以添加业务相关的自定义指标
    
    # 暴露监控端点
    instrumentator.instrument(app).expose(
        app, 
        endpoint="/metrics", 
        include_in_schema=False,
        tags=["监控"]
    )

    return app


# 导出FastAPI应用实例
app = create_app()
