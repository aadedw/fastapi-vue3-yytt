from datetime import timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from utils.log_util import logger


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    API请求速率限制中间件
    使用Redis实现基于IP或用户ID的请求速率控制
    """

    def __init__(
        self,
        app: FastAPI,
        max_requests: int = 60,
        time_window: timedelta = timedelta(minutes=1),
        prefix: str = "rate_limit",
    ) -> None:
        """
        :param app: FastAPI应用实例
        :param max_requests: 时间窗口内允许的最大请求数
        :param time_window: 时间窗口大小
        :param prefix: Redis键前缀
        """
        super().__init__(app)
        self.max_requests = max_requests
        self.time_window = time_window
        self.prefix = prefix

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """
        处理请求，实现速率限制逻辑
        """
        # 排除健康检查相关的端点
        path = request.url.path
        if path in ["/health", "/system/health", "/metrics", "/live", "/ready"] or \
           path.endswith("/health") or path.endswith("/metrics"):
            return await call_next(request)
            
        # 获取限流标识（优先使用用户ID，其次使用IP）
        identifier = await self._get_identifier(request)
        if not identifier:
            return await call_next(request)

        redis = getattr(request.app.state, 'redis', None)
        if not redis:
            logger.warning("Redis未配置，速率限制功能已禁用")
            return await call_next(request)

        try:
            key = f"{self.prefix}:{identifier}"
            current = await redis.get(key)

            if current:
                current_count = int(current)
                if current_count >= self.max_requests:
                    # 请求超过限制
                    await redis.setex(
                        key,
                        self.time_window,
                        self.max_requests,  # 重置计数为最大值，保持限制
                    )
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="请求过于频繁，请稍后再试",
                    )
                # 增加计数
                await redis.incr(key)
            else:
                # 初始化计数
                await redis.setex(key, self.time_window, 1)

            # 继续处理请求
            return await call_next(request)
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"速率限制中间件错误: {e}")
            # 出错时放行请求，不影响正常业务
            return await call_next(request)

    async def _get_identifier(self, request: Request) -> Optional[str]:
        """
        获取请求的唯一标识
        优先使用用户ID，其次使用客户端IP
        """
        # 尝试从请求状态中获取用户信息
        if hasattr(request.state, 'user') and request.state.user:
            user = request.state.user
            user_id = None

            if hasattr(user, 'user') and user.user:
                # 完整的CurrentUserModel格式
                user_id = getattr(user.user, 'user_id', None)
            elif hasattr(user, 'user_id'):
                # 简化的用户对象格式
                user_id = user.user_id

            if user_id:
                return f"user:{user_id}"

        # 从请求头获取真实IP（考虑代理情况）
        ip = request.headers.get("X-Forwarded-For", "")
        if ip:
            # 可能有多个IP，取第一个
            ip = ip.split(",")[0].strip()
        else:
            # 直接从请求获取IP
            ip = request.client.host if request.client else ""

        return f"ip:{ip}" if ip else None


def add_rate_limit_middleware(app: FastAPI) -> None:
    """
    添加速率限制中间件

    :param app: FastAPI应用实例
    """
    app.add_middleware(
        RateLimitMiddleware,
        max_requests=60,  # 每分钟60次请求
        time_window=timedelta(minutes=1),
    )
