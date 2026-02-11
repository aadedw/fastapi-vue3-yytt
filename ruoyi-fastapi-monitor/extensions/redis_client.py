"""
Redis客户端工具类
提供统一的Redis操作接口
"""
import redis.asyncio as redis
import logging
from typing import Optional, Any
from shared.config import redis_config

logger = logging.getLogger(__name__)


class RedisClient:
    """
    Redis客户端单例 - 提供统一的Redis操作接口
    """

    _client: Optional[redis.Redis] = None
    _instance: Optional['RedisClient'] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def get_client(self) -> redis.Redis:
        """
        获取Redis客户端实例
        
        :return: Redis客户端实例
        """
        if self._client is None:
            try:
                self._client = redis.Redis(
                    host=redis_config.host,
                    port=redis_config.port,
                    db=redis_config.db,
                    password=redis_config.password,
                    decode_responses=True
                )
                # 测试连接
                await self._client.ping()
                logger.info(f'Redis连接成功: {redis_config.host}:{redis_config.port}')
            except Exception as e:
                logger.error(f'Redis连接失败: {e}')
                raise
        return self._client

    async def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """
        设置Redis键值对
        
        :param key: 键
        :param value: 值
        :param expire: 过期时间（秒）
        :return: 设置结果
        """
        try:
            client = await self.get_client()
            if expire:
                await client.set(key, value, ex=expire)
            else:
                await client.set(key, value)
            return True
        except Exception as e:
            logger.error(f'Redis设置失败: {e}')
            return False

    async def get(self, key: str) -> Optional[str]:
        """
        获取Redis键值
        
        :param key: 键
        :return: 值
        """
        try:
            client = await self.get_client()
            return await client.get(key)
        except Exception as e:
            logger.error(f'Redis获取失败: {e}')
            return None

    async def delete(self, key: str) -> bool:
        """
        删除Redis键
        
        :param key: 键
        :return: 删除结果
        """
        try:
            client = await self.get_client()
            await client.delete(key)
            return True
        except Exception as e:
            logger.error(f'Redis删除失败: {e}')
            return False

    async def incr(self, key: str, amount: int = 1) -> Optional[int]:
        """
        自增Redis键值
        
        :param key: 键
        :param amount: 增加的数量
        :return: 自增后的值
        """
        try:
            client = await self.get_client()
            return await client.incr(key, amount)
        except Exception as e:
            logger.error(f'Redis自增失败: {e}')
            return None

    async def decr(self, key: str, amount: int = 1) -> Optional[int]:
        """
        自减Redis键值
        
        :param key: 键
        :param amount: 减少的数量
        :return: 自减后的值
        """
        try:
            client = await self.get_client()
            return await client.decr(key, amount)
        except Exception as e:
            logger.error(f'Redis自减失败: {e}')
            return None

    async def hset(self, name: str, key: str, value: Any) -> bool:
        """
        设置Hash表字段
        
        :param name: Hash表名称
        :param key: 字段名
        :param value: 字段值
        :return: 设置结果
        """
        try:
            client = await self.get_client()
            await client.hset(name, key, value)
            return True
        except Exception as e:
            logger.error(f'Redis Hash设置失败: {e}')
            return False

    async def hget(self, name: str, key: str) -> Optional[str]:
        """
        获取Hash表字段
        
        :param name: Hash表名称
        :param key: 字段名
        :return: 字段值
        """
        try:
            client = await self.get_client()
            return await client.hget(name, key)
        except Exception as e:
            logger.error(f'Redis Hash获取失败: {e}')
            return None

    async def hgetall(self, name: str) -> Optional[dict]:
        """
        获取Hash表所有字段
        
        :param name: Hash表名称
        :return: Hash表所有字段
        """
        try:
            client = await self.get_client()
            return await client.hgetall(name)
        except Exception as e:
            logger.error(f'Redis Hash获取所有字段失败: {e}')
            return None

    async def close(self) -> None:
        """
        关闭Redis连接
        """
        if self._client:
            try:
                await self._client.close()
                self._client = None
                logger.info('Redis连接已关闭')
            except Exception as e:
                logger.error(f'关闭Redis连接失败: {e}')
    
    async def keys(self, pattern: str = '*') -> list[str]:
        """
        获取匹配模式的所有键
        
        :param pattern: 匹配模式
        :return: 键列表
        """
        try:
            client = await self.get_client()
            return await client.keys(pattern)
        except Exception as e:
            logger.error(f'Redis获取键列表失败: {e}')
            return []


# 创建全局Redis客户端实例
redis_client = RedisClient()
