"""
监控中心微服务主入口
"""
import asyncio
import uvicorn
import os
import sys
from datetime import datetime, timedelta
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.models import OpenAPI
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse

# 导入配置
from shared.config import app_config, consul_config

# 导入工具类
from utils.log_util import logger
from utils.response_util import ResponseUtil

# 导入扩展
from extensions.consul_client import consul_client
from extensions.redis_client import redis_client

# 导入控制器
from module_monitor.controller.server_controller import router as server_router
from module_monitor.controller.log_controller import router as log_router
from module_monitor.controller.alert_controller import router as alert_router
from module_monitor.controller.online_controller import router as online_router
from module_monitor.controller.job_controller import router as job_router
from module_monitor.controller.cache_controller import router as cache_router

# 导入服务
from module_monitor.service.log_service import LogService
from module_monitor.service.alert_service import AlertService

# 导入Prometheus监控
from prometheus_fastapi_instrumentator import Instrumentator

# 初始化应用
app = FastAPI(
    title=app_config.app_name,
    version=app_config.app_version,
    openapi_url=None,
    docs_url=None,
    redoc_url=None
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 配置Prometheus监控
instrumentator = Instrumentator(
    should_group_status_codes=False,
    should_ignore_untemplated=True,
    should_respect_env_var=True,
    should_instrument_requests_inprogress=True,
    excluded_handlers=["/metrics", "/health", "/docs", "/openapi.json"],
)

instrumentator.instrument(app)

# 自定义OpenAPI文档
@app.get("/openapi.json", include_in_schema=False)
async def get_open_api_endpoint():
    """
    自定义OpenAPI文档
    """
    open_api_schema = get_openapi(
        title="监控中心微服务 API",
        version=app_config.app_version,
        description="监控中心微服务，提供服务器监控、服务监控等功能",
        routes=app.routes,
    )
    return JSONResponse(open_api_schema)

# 自定义Swagger UI
@app.get("/docs", include_in_schema=False)
async def get_documentation():
    """
    自定义Swagger UI
    """
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="监控中心微服务 API",
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/swagger-ui.css",
        swagger_favicon_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/favicon-32x32.png",
    )

# 健康检查接口
@app.get("/health", tags=["系统管理"])
async def health_check():
    """
    健康检查接口
    """
    return {
        "status": "UP",
        "app_name": app_config.app_name,
        "app_version": app_config.app_version,
        "timestamp": asyncio.get_event_loop().time()
    }

# 注册路由
app.include_router(server_router)
app.include_router(log_router)
app.include_router(alert_router)
app.include_router(online_router)
app.include_router(job_router)
app.include_router(cache_router)


import socket

async def register_consul_service():
    """
    注册服务到Consul
    """
    if consul_config.enabled:
        import os
        import socket
        service_host = None
        try:
            # 方法1: 尝试从环境变量获取服务地址
            if os.environ.get('APP_HOST') and os.environ.get('APP_HOST') != '0.0.0.0':
                service_host = os.environ.get('APP_HOST')
            else:
                # 方法2: 尝试获取连接到Consul的网络接口IP
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect((consul_config.host, consul_config.port))
                service_host = s.getsockname()[0]
                s.close()
        except Exception as e:
            logger.warning(f'获取容器IP地址失败: {e}')
        
        # 如果仍然无法获取IP地址或获取到的是0.0.0.0，使用容器名称
        if not service_host or service_host == '0.0.0.0':
            try:
                # 获取容器名称作为服务地址
                service_host = socket.gethostname()
                logger.info(f'使用容器名称作为服务地址: {service_host}')
            except Exception as e:
                logger.warning(f'获取容器名称失败: {e}')
                # 如果所有方法都失败，使用容器的服务名称（在Docker Compose中配置的服务名）
                service_host = 'ruoyi-fastapi-monitor'
        
        logger.info(f'使用服务地址注册到Consul: {service_host}:{app_config.port}')
        
        service_id = f"{consul_config.service_name}-{app_config.port}"
        tags = ["monitor", "fastapi", "microservice"]
        
        success = consul_client.register_service(
            service_name=consul_config.service_name,
            service_id=service_id,
            host=service_host,
            port=app_config.port,
            tags=tags,
            check_interval="10s",
            check_timeout="5s",
            consul_host=consul_config.host,
            consul_port=consul_config.port
        )
        
        if success:
            logger.info(f"服务 {consul_config.service_name} 成功注册到Consul")
        else:
            logger.error(f"服务 {consul_config.service_name} 注册到Consul失败")


async def deregister_consul_service():
    """
    从Consul注销服务
    """
    if consul_config.enabled:
        service_id = f"{consul_config.service_name}-{app_config.port}"
        
        success = consul_client.deregister_service(
            service_id=service_id,
            host=consul_config.host,
            port=consul_config.port
        )
        
        if success:
            logger.info(f"服务 {consul_config.service_name} 成功从Consul注销")
        else:
            logger.error(f"服务 {consul_config.service_name} 从Consul注销失败")


async def startup_event():
    """
    应用启动事件
    """
    logger.info(f"应用 {app_config.app_name} 正在启动...")
    
    # 初始化Redis连接
    try:
        await redis_client.get_client()
        logger.info("Redis连接初始化成功")
    except Exception as e:
        logger.error(f"Redis连接初始化失败: {e}")
    
    # 注册服务到Consul
    await register_consul_service()
    
    # 启动Prometheus监控
    instrumentator.expose(app, include_in_schema=False, should_gzip=True)
    
    # 启动日志预聚合后台任务
    asyncio.create_task(pre_aggregation_task())
    logger.info("日志预聚合后台任务已启动")
    
    # 启动告警检查后台任务
    asyncio.create_task(alert_check_task())
    logger.info("告警检查后台任务已启动")
    
    logger.info(f"应用 {app_config.app_name} 启动成功，监听端口: {app_config.port}")


async def pre_aggregation_task():
    """
    日志预聚合后台任务
    每小时执行一次，对前一小时的日志进行预聚合
    """
    while True:
        try:
            # 获取当前时间
            now = datetime.now()
            
            # 计算前一小时的时间
            previous_hour = now - timedelta(hours=1)
            
            logger.info(f"开始执行日志预聚合任务，处理 {previous_hour.strftime('%Y-%m-%d %H:00:00')} 的日志")
            
            # 执行预聚合
            await LogService.run_pre_aggregation(previous_hour)
            
            logger.info(f"日志预聚合任务执行完成")
            
            # 等待到下一小时的开始
            next_hour = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            wait_time = (next_hour - now).total_seconds()
            
            logger.info(f"等待 {wait_time} 秒后执行下一次预聚合任务")
            await asyncio.sleep(wait_time)
            
        except Exception as e:
            logger.error(f"日志预聚合任务执行失败: {e}")
            # 发生错误时，等待10分钟后重试
            await asyncio.sleep(600)


async def alert_check_task():
    """
    告警检查后台任务
    每分钟执行一次，检查所有启用的告警规则
    """
    while True:
        try:
            logger.info("开始执行告警检查任务")
            
            # 检查所有启用的告警规则
            await AlertService.check_alerts()
            
            logger.info("告警检查任务执行完成")
            
            # 等待1分钟后再次执行
            await asyncio.sleep(60)
            
        except Exception as e:
            logger.error(f"告警检查任务执行失败: {e}")
            # 发生错误时，等待5分钟后重试
            await asyncio.sleep(300)


async def shutdown_event():
    """
    应用关闭事件
    """
    logger.info(f"应用 {app_config.app_name} 正在关闭...")
    
    # 从Consul注销服务
    await deregister_consul_service()
    
    # 关闭Redis连接
    await redis_client.close()
    
    logger.info(f"应用 {app_config.app_name} 已关闭")


# 注册应用生命周期事件
app.add_event_handler("startup", startup_event)
app.add_event_handler("shutdown", shutdown_event)


if __name__ == "__main__":
    # 启动应用
    uvicorn.run(
        "app:app",
        host=app_config.host,
        port=app_config.port,
        reload=app_config.debug,
        log_config=None
    )
