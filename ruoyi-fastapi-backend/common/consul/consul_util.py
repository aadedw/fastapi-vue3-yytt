import consul
import logging
import asyncio
import time
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class ConsulUtil:
    """
    Consul服务注册工具类
    """

    _client: Optional[consul.Consul] = None
    _service_id: Optional[str] = None

    @classmethod
    def get_client(cls, host: str, port: int) -> consul.Consul:
        """
        获取Consul客户端

        :param host: Consul主机
        :param port: Consul端口
        :return: Consul客户端
        """
        if cls._client is None:
            cls._client = consul.Consul(host=host, port=port)
        return cls._client

    @classmethod
    async def register_service(
        cls,
        service_name: str,
        service_id: str,
        host: str,
        port: int,
        tags: List[str],
        check_interval: str = '10s',
        check_timeout: str = '5s',
    ) -> bool:
        """
        注册服务到Consul

        :param service_name: 服务名称
        :param service_id: 服务唯一ID
        :param host: 服务主机
        :param port: 服务端口
        :param tags: 服务标签
        :param check_interval: 健康检查间隔
        :param check_timeout: 健康检查超时时间
        :return: 注册结果
        """
        try:
            from config.env import ConsulConfig
            from config.env import AppConfig
            
            logger.info(f'开始注册服务到Consul: service_name={service_name}, service_id={service_id}, host={host}, port={port}')
            logger.info(f'Consul配置: host={ConsulConfig.consul_host}, port={ConsulConfig.consul_port}')
            
            client = cls.get_client(host=ConsulConfig.consul_host, port=ConsulConfig.consul_port)

            service_address = host

            # 构建健康检查URL，避免出现双斜杠
            root_path = AppConfig.app_root_path.strip('/')
            health_check_url = f'http://{host}:{port}/{root_path}/health' if root_path else f'http://{host}:{port}/health'
            logger.info(f'健康检查URL: {health_check_url}')
            
            http_check = {
                'http': health_check_url,
                'interval': check_interval,
                'timeout': check_timeout,
            }

            # 构建注册数据
            register_data = {
                'Name': service_name,
                'ID': service_id,
                'Address': service_address,
                'Port': port,
                'Tags': tags,
                'Check': http_check
            }
            logger.info(f'注册数据: {register_data}')
            
            # 尝试注册服务
            result = client.agent.service.register(
                name=service_name,
                service_id=service_id,
                address=service_address,
                port=port,
                tags=tags,
                check=http_check,
            )
            
            logger.info(f'Consul注册结果: {result}')

            cls._service_id = service_id
            return True
        except Exception as e:
            import traceback
            logger.error(f'Consul服务注册失败: {e}')
            logger.error(f'错误堆栈: {traceback.format_exc()}')
            return False

    @classmethod
    async def deregister_service(cls, host: str, port: int, service_id: str) -> bool:
        """
        从Consul注销服务

        :param host: Consul主机
        :param port: Consul端口
        :param service_id: 服务唯一ID
        :return: 注销结果
        """
        try:
            from config.env import ConsulConfig
            client = cls.get_client(host=ConsulConfig.consul_host, port=ConsulConfig.consul_port)
            client.agent.service.deregister(service_id=service_id)
            return True
        except Exception as e:
            print(f'Consul服务注销失败: {e}')
            return False

    @classmethod
    def get_services(cls, host: str, port: int) -> dict:
        """
        获取所有已注册服务

        :param host: Consul主机
        :param port: Consul端口
        :return: 服务字典
        """
        try:
            client = cls.get_client(host, port)
            services = client.agent.services()
            return services
        except Exception as e:
            print(f'获取服务列表失败: {e}')
            return {}

    @classmethod
    def get_service(cls, host: str, port: int, service_name: str) -> Optional[dict]:
        """
        获取指定服务

        :param host: Consul主机
        :param port: Consul端口
        :param service_name: 服务名称
        :return: 服务信息
        """
        try:
            client = cls.get_client(host, port)
            services = client.agent.services()
            for service_id, service in services.items():
                if service['Service'] == service_name:
                    return service
            return None
        except Exception as e:
            print(f'获取服务信息失败: {e}')
            return None

    @classmethod
    def discover_service(cls, host: str, port: int, service_name: str) -> List[dict]:
        """
        发现服务：返回可用的服务实例列表（仅健康服务）

        :param host: Consul主机
        :param port: Consul端口
        :param service_name: 服务名称
        :return: 可用的服务实例列表
        """
        try:
            client = cls.get_client(host, port)
            services = client.health.service(service_name, passing=True)
            instances = []
            for service in services[1]:
                instances.append({
                    "ip": service["Service"]["Address"],
                    "port": service["Service"]["Port"]
                })
            return instances
        except Exception as e:
            print(f'服务发现失败: {e}')
            return []

    @classmethod
    async def check_health(cls, host: str, port: int) -> bool:
        """
        检查Consul健康状态

        :param host: Consul主机
        :param port: Consul端口
        :return: 健康状态
        """
        try:
            client = cls.get_client(host, port)
            leader = client.status.leader()
            return leader is not None
        except Exception as e:
            print(f'Consul健康检查失败: {e}')
            return False

    @classmethod
    def get_kv(cls, host: str, port: int, key: str) -> Optional[str]:
        """
        从Consul KV获取配置值

        :param host: Consul主机
        :param port: Consul端口
        :param key: 配置键
        :return: 配置值，如果不存在则返回None
        """
        try:
            client = cls.get_client(host, port)
            index, data = client.kv.get(key)
            if data is not None:
                return data['Value'].decode('utf-8') if data['Value'] else None
            return None
        except Exception as e:
            print(f'从Consul KV获取配置失败: {e}')
            return None
    
    @classmethod
    def set_kv(cls, host: str, port: int, key: str, value: str) -> bool:
        """
        向Consul KV设置配置值

        :param host: Consul主机
        :param port: Consul端口
        :param key: 配置键
        :param value: 配置值
        :return: 设置结果
        """
        try:
            client = cls.get_client(host, port)
            client.kv.put(key, value)
            return True
        except Exception as e:
            print(f'向Consul KV设置配置失败: {e}')
            return False
    
    @classmethod
    def delete_kv(cls, host: str, port: int, key: str) -> bool:
        """
        从Consul KV删除配置值

        :param host: Consul主机
        :param port: Consul端口
        :param key: 配置键
        :return: 删除结果
        """
        try:
            client = cls.get_client(host, port)
            client.kv.delete(key)
            return True
        except Exception as e:
            print(f'从Consul KV删除配置失败: {e}')
            return False
    
    @classmethod
    def close(cls) -> None:
        """
        关闭Consul客户端
        """
        cls._client = None
        cls._service_id = None


class ServiceDiscovery(ConsulUtil):
    """
    服务发现工具类，支持定时更新、本地缓存和统一访问接口
    """

    # 本地缓存，存储服务实例列表
    _service_cache: Dict[str, List[Dict[str, Any]]] = {}
    # 缓存更新时间
    _cache_update_time: Dict[str, float] = {}
    # 定时更新任务
    _update_task: Optional[asyncio.Task] = None
    # 更新间隔（秒）
    _update_interval: int = 30
    # 缓存有效期（秒）
    _cache_ttl: int = 60

    @classmethod
    async def start_service_discovery(cls):
        """
        启动服务发现，开始定时更新服务列表
        """
        if cls._update_task is None or cls._update_task.done():
            cls._update_task = asyncio.create_task(cls._periodic_update())
            logger.info("服务发现定时更新任务已启动")

    @classmethod
    async def stop_service_discovery(cls):
        """
        停止服务发现，取消定时更新任务
        """
        if cls._update_task and not cls._update_task.done():
            cls._update_task.cancel()
            try:
                await cls._update_task
            except asyncio.CancelledError:
                pass
            cls._update_task = None
            logger.info("服务发现定时更新任务已停止")

    @classmethod
    async def _periodic_update(cls):
        """
        定期更新服务列表
        """
        while True:
            try:
                # 尝试导入配置
                try:
                    from config.env import ConsulConfig
                    consul_host = ConsulConfig.consul_host
                    consul_port = ConsulConfig.consul_port
                except ImportError:
                    # 使用默认配置
                    consul_host = "consul"
                    consul_port = 8500
                    logger.warning("未找到配置模块，使用默认Consul配置")
                
                # 获取所有服务名称
                client = cls.get_client(consul_host, consul_port)
                services = client.agent.services()
                service_names = set()
                
                for service_id, service in services.items():
                    service_names.add(service['Service'])
                
                # 更新每个服务的实例列表
                for service_name in service_names:
                    await cls._update_service_instances(service_name)
                
                logger.info(f"服务列表更新完成，共更新 {len(service_names)} 个服务")
            except Exception as e:
                logger.error(f"定时更新服务列表失败: {e}")
            
            # 等待下一次更新
            await asyncio.sleep(cls._update_interval)

    @classmethod
    async def _update_service_instances(cls, service_name: str):
        """
        更新指定服务的实例列表

        :param service_name: 服务名称
        """
        try:
            # 尝试导入配置
            try:
                from config.env import ConsulConfig
                consul_host = ConsulConfig.consul_host
                consul_port = ConsulConfig.consul_port
            except ImportError:
                # 使用默认配置
                consul_host = "consul"
                consul_port = 8500
                logger.warning("未找到配置模块，使用默认Consul配置")
            
            instances = cls.discover_service(consul_host, consul_port, service_name)
            cls._service_cache[service_name] = instances
            cls._cache_update_time[service_name] = time.time()
            logger.debug(f"更新服务实例: {service_name} -> {len(instances)} 个实例")
        except Exception as e:
            logger.error(f"更新服务实例失败: {service_name}, 错误: {e}")

    @classmethod
    def get_service_instances(cls, service_name: str) -> List[Dict[str, Any]]:
        """
        获取服务实例列表，优先使用本地缓存

        :param service_name: 服务名称
        :return: 服务实例列表
        """
        # 检查缓存是否有效
        current_time = time.time()
        if (service_name in cls._service_cache and 
            service_name in cls._cache_update_time and 
            current_time - cls._cache_update_time[service_name] < cls._cache_ttl):
            logger.debug(f"从缓存获取服务实例: {service_name}")
            return cls._service_cache[service_name]
        
        # 缓存无效，直接从Consul获取
        try:
            # 尝试导入配置
            try:
                from config.env import ConsulConfig
                consul_host = ConsulConfig.consul_host
                consul_port = ConsulConfig.consul_port
            except ImportError:
                # 使用默认配置
                consul_host = "consul"
                consul_port = 8500
                logger.warning("未找到配置模块，使用默认Consul配置")
            
            instances = cls.discover_service(consul_host, consul_port, service_name)
            # 更新缓存
            cls._service_cache[service_name] = instances
            cls._cache_update_time[service_name] = current_time
            logger.debug(f"从Consul获取服务实例: {service_name} -> {len(instances)} 个实例")
            return instances
        except Exception as e:
            logger.error(f"获取服务实例失败: {service_name}, 错误: {e}")
            # 如果获取失败，返回缓存中的数据（即使可能过期）
            if service_name in cls._service_cache:
                logger.warning(f"返回过期的服务实例缓存: {service_name}")
                return cls._service_cache[service_name]
            return []

    @classmethod
    def get_service_instance(cls, service_name: str) -> Optional[Dict[str, Any]]:
        """
        获取单个服务实例（轮询策略）

        :param service_name: 服务名称
        :return: 服务实例，如果没有可用实例则返回None
        """
        instances = cls.get_service_instances(service_name)
        if not instances:
            return None
        
        # 简单的轮询策略
        import hashlib
        hash_key = hashlib.md5((service_name + str(time.time())).encode()).hexdigest()
        index = int(hash_key, 16) % len(instances)
        return instances[index]

    @classmethod
    def get_service_url(cls, service_name: str, path: str = "") -> Optional[str]:
        """
        获取服务的完整URL

        :param service_name: 服务名称
        :param path: 路径
        :return: 完整的服务URL，如果没有可用实例则返回None
        """
        instance = cls.get_service_instance(service_name)
        if not instance:
            logger.error(f"没有可用的服务实例: {service_name}")
            return None
        
        ip = instance.get("ip", "")
        port = instance.get("port", 0)
        if not ip or not port:
            logger.error(f"服务实例信息不完整: {instance}")
            return None
        
        # 构建URL
        url = f"http://{ip}:{port}"
        if path:
            if not path.startswith("/"):
                url += f"/{path}"
            else:
                url += path
        
        logger.debug(f"获取服务URL: {service_name} -> {url}")
        return url
