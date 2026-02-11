# 标准库导入
import os
import sys
import uvicorn
import logging
import time
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from collections import defaultdict

# 第三方库导入
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram

# 本地模块导入（需要先设置系统路径）
# 首先设置系统路径
before_path = sys.path.copy()
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
apps_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)
if apps_dir not in sys.path:
    sys.path.insert(0, apps_dir)

# 现在可以导入本地模块
# ruff: noqa: E402
from modules.ai.controller.ai_controller import ai_controller
from modules.ai.module import create_ai_module
from shared.config import ServiceConfig, ConsulConfig, RedisConfig
from extensions.consul_client import consul_client
from extensions.redis_client import redis_client

# 设置日志级别
logging.basicConfig(level=logging.INFO)
logging.getLogger().setLevel(logging.INFO)


# 自定义用户状态对象
class UserState:
    """用户状态对象"""
    def __init__(self, user_id: int, user_name: str, session_id: str = '', dept_name: str = ''):
        self.user_id = user_id
        self.user_name = user_name
        self.session_id = session_id
        self.dept_name = dept_name

    def __repr__(self):
        return f"UserState(user_id={self.user_id}, user_name={self.user_name}, session_id={self.session_id}, dept_name={self.dept_name})"

logger = logging.getLogger(__name__)


# 速率限制配置
RATE_LIMITS = {
    '/ai/chat': {'requests': 10, 'window_seconds': 60},  # 每分钟10次
    '/ai/stream/chat': {'requests': 5, 'window_seconds': 60},  # 每分钟5次
    '/ai/batch/chat': {'requests': 2, 'window_seconds': 60},  # 每分钟2次
    '/ai/chat/history': {'requests': 20, 'window_seconds': 60}  # 每分钟20次
}

# 存储请求计数的字典
request_counts = defaultdict(list)


# 自定义监控指标

# 计数器：AI对话请求总数
AI_CHAT_REQUESTS_TOTAL = Counter(
    "ai_chat_requests_total",
    "Total number of AI chat requests",
    ["model", "status"]
)

# 直方图：AI对话响应时间
AI_CHAT_RESPONSE_TIME = Histogram(
    "ai_chat_response_time_seconds",
    "AI chat response time in seconds",
    ["model"]
)

# 计数器：AI对话token使用量
AI_CHAT_TOKEN_USAGE = Counter(
    "ai_chat_token_usage_total",
    "Total AI chat token usage",
    ["model", "token_type"]  # token_type: prompt, completion, total
)

# 计数器：API错误总数
API_ERRORS_TOTAL = Counter(
    "api_errors_total",
    "Total number of API errors",
    ["endpoint", "error_type"]
)


# 定义心跳任务
async def heartbeat_task():
    """
    定期发送服务心跳
    """
    while True:
        if ConsulConfig.consul_enabled:
            try:
                # 更新服务的健康检查状态
                consul_client.refresh_service_heartbeat(
                    service_id=ServiceConfig.service_id,
                    host=ConsulConfig.consul_host,
                    port=ConsulConfig.consul_port
                )
            except Exception as e:
                logger.error(f'发送心跳失败: {e}')
        await asyncio.sleep(10)  # 每10秒发送一次心跳


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info('🚀 AI模块服务启动中...')

    ai_module = create_ai_module()
    ai_module.app = app
    ai_module.on_startup()

    # 调试服务配置
    logger.info(f'🔧 Service配置: name={ServiceConfig.service_name}, id={ServiceConfig.service_id}, host={ServiceConfig.app_host}, port={ServiceConfig.app_port}')
    logger.info(f'🔧 Consul配置: enabled={ConsulConfig.consul_enabled}, host={ConsulConfig.consul_host}, port={ConsulConfig.consul_port}')

    # 服务注册到Consul
    if ConsulConfig.consul_enabled:
        register_success = consul_client.register_service(
            service_name=ServiceConfig.service_name,
            service_id=ServiceConfig.service_id,
            host=ServiceConfig.app_host,
            port=ServiceConfig.app_port,
            tags=['ai', 'api'],
            check_interval='5s',
            check_timeout='3s',
            consul_host=ConsulConfig.consul_host,
            consul_port=ConsulConfig.consul_port
        )
        if register_success:
            logger.info('✅ 服务成功注册到Consul')
        else:
            logger.warning('⚠️ 服务注册到Consul失败，将继续以独立模式运行')
    else:
        logger.info('ℹ️ Consul服务发现已禁用，将以独立模式运行')

    # 服务注册到Redis
    redis_register_success = redis_client.register_service(
        service_name=ServiceConfig.service_name,
        service_id=ServiceConfig.service_id,
        host=ServiceConfig.app_host,
        port=ServiceConfig.app_port,
        tags=['ai', 'api'],
        ttl=30,
        redis_host=RedisConfig.redis_host,
        redis_port=RedisConfig.redis_port,
        redis_password=RedisConfig.redis_password,
        redis_database=RedisConfig.redis_database,
        key_prefix=RedisConfig.key_prefix
    )
    if redis_register_success:
        logger.info('✅ 服务成功注册到Redis')
    else:
        logger.warning('⚠️ 服务注册到Redis失败，将继续以独立模式运行')

    # 启动心跳任务
    heartbeat = asyncio.create_task(heartbeat_task())

    logger.info('🚀 AI模块服务启动成功')
    yield

    # 取消心跳任务
    heartbeat.cancel()
    await heartbeat

    # 从Redis注销服务
    redis_deregister_success = redis_client.deregister_service(
        service_name=ServiceConfig.service_name,
        service_id=ServiceConfig.service_id,
        redis_host=RedisConfig.redis_host,
        redis_port=RedisConfig.redis_port,
        redis_password=RedisConfig.redis_password,
        redis_database=RedisConfig.redis_database,
        key_prefix=RedisConfig.key_prefix
    )
    if redis_deregister_success:
        logger.info('✅ 服务成功从Redis注销')
    else:
        logger.warning('⚠️ 服务从Redis注销失败')

    # 从Consul注销服务
    if ConsulConfig.consul_enabled:
        deregister_success = consul_client.deregister_service(
            service_id=ServiceConfig.service_id,
            host=ConsulConfig.consul_host,
            port=ConsulConfig.consul_port
        )
        if deregister_success:
            logger.info('✅ 服务成功从Consul注销')
        else:
            logger.warning('⚠️ 服务从Consul注销失败')

    ai_module.on_shutdown()
    logger.info('👋 AI模块服务已关闭')


def create_app() -> FastAPI:
    app = FastAPI(
        title='AI Module Service',
        description='AI大模型独立服务模块',
        version='1.0.0',
        lifespan=lifespan,
        root_path=ServiceConfig.app_root_path
    )

    # 增强CORS配置
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost",
            "http://localhost:5173",
            "http://localhost:8080",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:8080",
        ],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "Content-Type",
            "X-User-Id",
            "X-User-Name",
            "X-Session-Id",
            "X-Dept-Name",
            "Accept",
        ],
        expose_headers=["Content-Disposition"],
        max_age=600,
    )

    async def auth_middleware(request: Request, call_next):
            path = request.url.path
            logger.info(f"[Auth] 请求路径: {path}")

            if path == '/health':
                return await call_next(request)

            if path.startswith('/ai'):
                # 从请求头获取用户信息（假设API网关已经处理了认证并设置了这些头）
                user_id = request.headers.get('X-User-Id')
                user_name = request.headers.get('X-User-Name')
                session_id = request.headers.get('X-Session-Id')
                dept_name = request.headers.get('X-Dept-Name')

                # 开发环境支持：如果仍然没有用户ID，使用默认用户ID
                if not user_id or user_id == 'None':
                    logger.info("[Auth] 开发环境：使用默认用户ID=1")
                    user_id = 1
                    user_name = 'admin'

                try:
                    # 创建用户状态对象
                    user_state = UserState(
                        user_id=int(user_id),
                        user_name=user_name or '',
                        session_id=session_id or '',
                        dept_name=dept_name or ''
                    )
                    
                    # 打印用户ID信息（用户登录页面）
                    logger.info(f"[Auth] 用户登录 - 用户ID: {user_id}, 用户名: {user_name or '未知'}, 路径: {path}")
                    
                    request.state.user = user_state
                    response = await call_next(request)
                    logger.info(f"[Auth] 请求处理完成 - 路径: {path}, 状态码: {response.status_code}")
                    return response
                except Exception as e:
                    logger.error(f"[Auth] UserState创建失败: {e}")
                    return JSONResponse(
                        status_code=401,
                        content={'code': 401, 'msg': '认证失败'}
                    )

            response = await call_next(request)
            return response

    app.middleware("http")(auth_middleware)

    # 安全头中间件
    @app.middleware("http")
    async def security_headers_middleware(request: Request, call_next):
        response = await call_next(request)
        
        # 设置安全头
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains" if request.url.scheme == "https" else "max-age=0"
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'"
        response.headers["Permissions-Policy"] = "accelerometer=(), camera=(), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=()"
        
        return response

    # 速率限制中间件
    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()
        
        # 检查路径是否需要速率限制
        for endpoint, limits in RATE_LIMITS.items():
            if path.startswith(endpoint):
                key = f"{client_ip}:{endpoint}"
                
                # 清理过期请求
                request_counts[key] = [timestamp for timestamp in request_counts[key] 
                                    if current_time - timestamp < limits['window_seconds']]
                
                # 检查是否超过限制
                if len(request_counts[key]) >= limits['requests']:
                    return JSONResponse(
                        status_code=429,
                        content={"code": 429, "msg": "请求过于频繁，请稍后再试", "data": None}
                    )
                
                # 记录请求
                request_counts[key].append(current_time)
                break
        
        return await call_next(request)

    app.include_router(ai_controller)

    @app.get('/health')
    async def health_check():
        return {'status': 'ok', 'service': 'ai-module'}

    @app.get('/modules')
    async def list_modules():
        from shared.base import get_module_registry
        registry = get_module_registry()
        modules = []
        for module in registry.list_modules():
            modules.append({
                'name': module.name,
                'version': module.version,
                'description': module.description,
                'enabled': module.enabled,
                'health': module.get_health_info()
            })
        return {'modules': modules, 'total': len(modules)}

    # 配置Prometheus监控
    instrumentator = Instrumentator(
        should_group_status_codes=False,
        excluded_handlers=[
            '/metrics',
            '/health',
            '/modules'
        ]
    )
    
    # 添加默认监控指标
    instrumentator.instrument(app).expose(app, endpoint='/metrics')
    
    # 注册全局异常处理
    from shared.exceptions.handle import handle_exception
    handle_exception(app)

    return app


app = create_app()


def get_port() -> int:
    return int(os.getenv('APP_PORT', '9100'))


if __name__ == '__main__':
    uvicorn.run(
        app=app,
        host='0.0.0.0',
        port=get_port(),
        workers=1
    )