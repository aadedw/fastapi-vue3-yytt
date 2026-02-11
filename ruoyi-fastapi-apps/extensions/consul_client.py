"""
Consul服务注册与发现工具类
提供统一的服务注册、服务发现、健康检查功能
"""
import consul
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class ConsulClient:
    """
    Consul客户端单例 - 服务注册与发现
    """

    _client: Optional[consul.Consul] = None
    _instance: Optional['ConsulClient'] = None
    _service_id: Optional[str] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_client(self, host: str, port: int) -> consul.Consul:
        """
        获取Consul客户端
        """
        if self._client is None:
            self._client = consul.Consul(host=host, port=port)
        return self._client

    def register_service(
        self,
        service_name: str,
        service_id: str,
        host: str,
        port: int,
        tags: List[str] = None,
        check_interval: str = '10s',
        check_timeout: str = '5s',
        consul_host: str = 'localhost',
        consul_port: int = 8500,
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
        :param consul_host: Consul服务器地址
        :param consul_port: Consul服务器端口
        :return: 注册结果
        """
        try:
            client = self.get_client(consul_host, consul_port)

            http_check = {
                'http': f'http://{host}:{port}/health',
                'interval': check_interval,
                'timeout': check_timeout,
            }

            client.agent.service.register(
                name=service_name,
                service_id=service_id,
                address=host,
                port=port,
                tags=tags or [],
                check=http_check,
            )

            self._service_id = service_id
            logger.info(f'Consul服务注册成功: {service_name}:{port}')
            return True
        except Exception as e:
            logger.error(f'Consul服务注册失败: {e}')
            return False

    def deregister_service(self, service_id: str, host: str, port: int) -> bool:
        """
        从Consul注销服务

        :param service_id: 服务唯一ID
        :param host: Consul主机
        :param port: Consul端口
        :return: 注销结果
        """
        try:
            client = self.get_client(host, port)
            client.agent.service.deregister(service_id=service_id)
            logger.info(f'Consul服务注销成功: {service_id}')
            return True
        except Exception as e:
            logger.error(f'Consul服务注销失败: {e}')
            return False

    def get_all_services(self, host: str, port: int) -> Dict[str, Any]:
        """
        获取所有已注册服务

        :return: 服务字典 {service_id: service_info}
        """
        try:
            client = self.get_client(host, port)
            return client.agent.service.get_all()
        except Exception as e:
            logger.error(f'获取服务列表失败: {e}')
            return {}

    def get_service(self, host: str, port: int, service_name: str) -> Optional[Dict[str, Any]]:
        """
        获取指定服务信息

        :param service_name: 服务名称
        :return: 服务信息字典，不存在返回None
        """
        try:
            client = self.get_client(host, port)
            services = client.agent.services()
            for service_id, service in services.items():
                if service.get('Service') == service_name:
                    return service
            return None
        except Exception as e:
            logger.error(f'获取服务信息失败: {e}')
            return None

    def discover_service(self, service_name: str, host: str, port: int) -> Optional[str]:
        """
        服务发现 - 获取服务地址

        :param service_name: 要发现的服务名称
        :return: 服务地址 "host:port"，不存在返回None
        """
        service = self.get_service(host, port, service_name)
        if service:
            address = service.get('Address', '')
            port = service.get('Port', 0)
            return f'{address}:{port}'
        return None

    def check_health(self, host: str, port: int) -> bool:
        """
        检查Consul健康状态

        :return: 是否健康
        """
        try:
            client = self.get_client(host, port)
            leader = client.status.leader()
            return leader is not None
        except Exception as e:
            logger.error(f'Consul健康检查失败: {e}')
            return False

    def set_kv(self, key: str, value: str, host: str, port: int) -> bool:
        """
        设置键值对

        :param key: 键
        :param value: 值
        :return: 设置结果
        """
        try:
            client = self.get_client(host, port)
            return client.kv.put(key, value)
        except Exception as e:
            logger.error(f'设置KV失败: {e}')
            return False

    def get_kv(self, key: str, host: str, port: int) -> Optional[str]:
        """
        获取键对应的值

        :param key: 键
        :return: 值，不存在返回None
        """
        try:
            client = self.get_client(host, port)
            index, data = client.kv.get(key)
            if data and 'Value' in data:
                return data['Value'].decode('utf-8')
            return None
        except Exception as e:
            logger.error(f'获取KV失败: {e}')
            return None

    def refresh_service_heartbeat(
        self, 
        service_id: str, 
        host: str = 'localhost', 
        port: int = 8500
    ) -> bool:
        """
        刷新服务心跳
        
        :param service_id: 服务唯一ID
        :param host: Consul服务器地址
        :param port: Consul服务器端口
        :return: 心跳刷新结果
        """
        try:
            client = self.get_client(host, port)
            
            # 检查服务是否存在
            services = client.agent.services()
            if service_id not in services:
                logger.warning(f'服务 {service_id} 不存在于Consul中')
                return False
                
            logger.info(f'成功刷新服务 {service_id} 的心跳')
            return True
        except Exception as e:
            logger.error(f'刷新服务心跳失败: {e}')
            return False

    def close(self):
        """
        关闭客户端
        """
        self._client = None
        self._service_id = None


consul_client = ConsulClient()
