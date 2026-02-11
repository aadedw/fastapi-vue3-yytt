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
        :param host: 服务主机 (留空则让Consul自动检测)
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

            # 使用传入的host参数作为健康检查的主机名，如果host为空则使用localhost
            check_host = host if host else 'localhost'
            http_check = {
                'http': f'http://{check_host}:{port}/health',
                'interval': check_interval,
                'timeout': check_timeout,
            }

            # 构建注册参数
            register_params = {
                'name': service_name,
                'service_id': service_id,
                'port': port,
                'tags': tags or [],
                'check': http_check,
            }
            
            # 如果host不为空，指定address参数
            if host:
                register_params['address'] = host

            client.agent.service.register(**register_params)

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
            return client.agent.services()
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

    def refresh_service_heartbeat(
        self, 
        service_id: str, 
        host: str = 'localhost', 
        port: int = 8500
    ) -> bool:
        """
        刷新服务心跳
        
        :param service_id: 服务ID
        :param host: Consul主机
        :param port: Consul端口
        :return: 心跳刷新结果
        """
        try:
            client = self.get_client(host, port)
            client.agent.check.pass_(f'service:{service_id}')
            logger.info(f'成功刷新服务 {service_id} 的心跳')
            return True
        except Exception as e:
            logger.error(f'刷新服务 {service_id} 心跳失败: {e}')
            return False


# 创建全局Consul客户端实例
consul_client = ConsulClient()
