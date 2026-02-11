"""
Redis客户端单例 - 用于服务发现和分布式缓存
"""
import json
import time
import logging
from typing import Optional, Dict, Any, List
import redis

logger = logging.getLogger(__name__)


class RedisClient:
    """
    Redis客户端单例 - 提供服务发现和缓存功能
    """

    _client: Optional[redis.Redis] = None
    _instance: Optional['RedisClient'] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_client(self, host: str, port: int, password: str = '', database: int = 0) -> redis.Redis:
        """
        获取Redis客户端
        """
        if self._client is None:
            self._client = redis.Redis(
                host=host,
                port=port,
                password=password,
                db=database,
                decode_responses=True
            )
        return self._client

    def register_service(
        self,
        service_name: str,
        service_id: str,
        host: str,
        port: int,
        tags: List[str] = None,
        ttl: int = 30,
        redis_host: str = 'localhost',
        redis_port: int = 6379,
        redis_password: str = '',
        redis_database: int = 0,
        key_prefix: str = 'ruoyi:apps:'
    ) -> bool:
        """
        注册服务到Redis

        :param service_name: 服务名称
        :param service_id: 服务唯一ID
        :param host: 服务主机
        :param port: 服务端口
        :param tags: 服务标签
        :param ttl: 服务注册TTL（秒）
        :param redis_host: Redis服务器地址
        :param redis_port: Redis服务器端口
        :param redis_password: Redis服务器密码
        :param redis_database: Redis数据库
        :param key_prefix: 键前缀
        :return: 注册结果
        """
        try:
            client = self.get_client(redis_host, redis_port, redis_password, redis_database)

            service_key = f"{key_prefix}services:{service_name}:{service_id}"
            service_list_key = f"{key_prefix}services:{service_name}"

            # 服务信息
            service_info = {
                'service_id': service_id,
                'service_name': service_name,
                'host': host,
                'port': port,
                'tags': tags or [],
                'registered_at': int(time.time()),
                'last_heartbeat': int(time.time())
            }

            # 存储服务信息
            client.setex(service_key, ttl, json.dumps(service_info))
            
            # 将服务ID添加到服务列表
            client.sadd(service_list_key, service_id)
            
            # 设置服务列表的TTL，确保清理过期的服务列表
            client.expire(service_list_key, ttl * 2)

            logger.info(f'Redis服务注册成功: {service_name}:{service_id} -> {host}:{port}')
            return True
        except Exception as e:
            logger.error(f'Redis服务注册失败: {e}')
            return False

    def deregister_service(
        self,
        service_name: str,
        service_id: str,
        redis_host: str = 'localhost',
        redis_port: int = 6379,
        redis_password: str = '',
        redis_database: int = 0,
        key_prefix: str = 'ruoyi:apps:'
    ) -> bool:
        """
        从Redis注销服务

        :param service_name: 服务名称
        :param service_id: 服务唯一ID
        :param redis_host: Redis服务器地址
        :param redis_port: Redis服务器端口
        :param redis_password: Redis服务器密码
        :param redis_database: Redis数据库
        :param key_prefix: 键前缀
        :return: 注销结果
        """
        try:
            client = self.get_client(redis_host, redis_port, redis_password, redis_database)

            service_key = f"{key_prefix}services:{service_name}:{service_id}"
            service_list_key = f"{key_prefix}services:{service_name}"

            # 删除服务信息
            client.delete(service_key)
            
            # 从服务列表中移除服务ID
            client.srem(service_list_key, service_id)

            logger.info(f'Redis服务注销成功: {service_name}:{service_id}')
            return True
        except Exception as e:
            logger.error(f'Redis服务注销失败: {e}')
            return False

    def get_service(
        self,
        service_name: str,
        redis_host: str = 'localhost',
        redis_port: int = 6379,
        redis_password: str = '',
        redis_database: int = 0,
        key_prefix: str = 'ruoyi:apps:'
    ) -> Optional[Dict[str, Any]]:
        """
        获取指定服务信息（随机选择一个可用服务）

        :param service_name: 服务名称
        :param redis_host: Redis服务器地址
        :param redis_port: Redis服务器端口
        :param redis_password: Redis服务器密码
        :param redis_database: Redis数据库
        :param key_prefix: 键前缀
        :return: 服务信息字典，不存在返回None
        """
        try:
            client = self.get_client(redis_host, redis_port, redis_password, redis_database)
            service_list_key = f"{key_prefix}services:{service_name}"

            # 获取所有服务ID
            service_ids = client.smembers(service_list_key)
            if not service_ids:
                return None

            # 随机选择一个服务ID
            import random
            service_id = random.choice(list(service_ids))
            
            # 获取服务信息
            service_key = f"{key_prefix}services:{service_name}:{service_id}"
            service_info_json = client.get(service_key)
            
            if service_info_json:
                return json.loads(service_info_json)
            
            # 如果服务信息不存在，从列表中移除该服务ID
            client.srem(service_list_key, service_id)
            return None
        except Exception as e:
            logger.error(f'从Redis获取服务信息失败: {e}')
            return None

    def get_all_services(
        self,
        redis_host: str = 'localhost',
        redis_port: int = 6379,
        redis_password: str = '',
        redis_database: int = 0,
        key_prefix: str = 'ruoyi:apps:'
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        获取所有已注册服务

        :param redis_host: Redis服务器地址
        :param redis_port: Redis服务器端口
        :param redis_password: Redis服务器密码
        :param redis_database: Redis数据库
        :param key_prefix: 键前缀
        :return: 服务字典 {service_name: [service_info]}，不存在返回空字典
        """
        try:
            client = self.get_client(redis_host, redis_port, redis_password, redis_database)
            
            # 获取所有服务列表键
            service_list_keys = client.keys(f"{key_prefix}services:*")
            
            services = {}
            for list_key in service_list_keys:
                # 提取服务名称
                parts = list_key.split(':')
                if len(parts) >= 3:
                    service_name = parts[2]
                    
                    # 获取该服务的所有服务ID
                    service_ids = client.smembers(list_key)
                    service_infos = []
                    
                    for service_id in service_ids:
                        service_key = f"{key_prefix}services:{service_name}:{service_id}"
                        service_info_json = client.get(service_key)
                        
                        if service_info_json:
                            service_infos.append(json.loads(service_info_json))
                        else:
                            # 如果服务信息不存在，从列表中移除该服务ID
                            client.srem(list_key, service_id)
                    
                    if service_infos:
                        services[service_name] = service_infos
            
            return services
        except Exception as e:
            logger.error(f'从Redis获取所有服务信息失败: {e}')
            return {}

    def refresh_service_heartbeat(
        self,
        service_name: str,
        service_id: str,
        ttl: int = 30,
        redis_host: str = 'localhost',
        redis_port: int = 6379,
        redis_password: str = '',
        redis_database: int = 0,
        key_prefix: str = 'ruoyi:apps:'
    ) -> bool:
        """
        刷新服务心跳

        :param service_name: 服务名称
        :param service_id: 服务唯一ID
        :param ttl: 服务注册TTL（秒）
        :param redis_host: Redis服务器地址
        :param redis_port: Redis服务器端口
        :param redis_password: Redis服务器密码
        :param redis_database: Redis数据库
        :param key_prefix: 键前缀
        :return: 刷新结果
        """
        try:
            client = self.get_client(redis_host, redis_port, redis_password, redis_database)
            service_key = f"{key_prefix}services:{service_name}:{service_id}"

            # 获取当前服务信息
            service_info_json = client.get(service_key)
            if not service_info_json:
                logger.warning(f'服务不存在，无法刷新心跳: {service_name}:{service_id}')
                return False

            service_info = json.loads(service_info_json)
            service_info['last_heartbeat'] = int(time.time())

            # 更新服务信息并重置TTL
            client.setex(service_key, ttl, json.dumps(service_info))
            
            logger.debug(f'Redis服务心跳刷新成功: {service_name}:{service_id}')
            return True
        except Exception as e:
            logger.error(f'Redis服务心跳刷新失败: {e}')
            return False

    def close(self):
        """
        关闭客户端
        """
        if self._client:
            self._client.close()
            self._client = None


redis_client = RedisClient()
