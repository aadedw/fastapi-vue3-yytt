"""
扩展组件目录 - 提供认证、网关、配置等核心功能
"""

from .consul_client import (
    ConsulClient,
    consul_client,
)
from .redis_client import (
    RedisClient,
    redis_client,
)

__all__ = [
    # Consul
    'ConsulClient',
    'consul_client',
    # Redis
    'RedisClient',
    'redis_client',
]
