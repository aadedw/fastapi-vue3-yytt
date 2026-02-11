"""
认证客户端 - 用于其他服务调用后端获取用户信息
"""
import httpx
import logging
from typing import Optional
from common.consul.consul_util import ConsulUtil
from config.env import ConsulConfig

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class AuthClient:
    """
    认证客户端 - 用于调用认证服务获取用户信息
    注意：在API网关集中认证模式下，Token验证已由API网关完成，此客户端仅用于获取用户信息
    """

    def __init__(self, auth_host: Optional[str] = None, auth_port: Optional[int] = None) -> None:
        self._client: httpx.AsyncClient | None = None
        # 认证服务在Consul中的名称
        self._auth_service_name = "auth"
        # 如果提供了认证服务地址，直接使用
        if auth_host and auth_port:
            self.url = f"http://{auth_host}:{auth_port}"
            logger.info(f"使用提供的认证服务地址: {self.url}")
        else:
            # 从Consul发现认证服务地址
            self.url = ConsulUtil.get_service_url(
                service_name=self._auth_service_name,
                default_host='',
                default_port=None
            )
            logger.info(f"从Consul发现认证服务地址: {self.url}")

    @property
    def auth_url(self) -> str:
        """获取认证服务地址"""
        return self.url

    @property
    def client(self) -> httpx.AsyncClient:
        """获取HTTP客户端"""
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=10.0)
        return self._client

    async def get_current_user(self, token: str, headers: Optional[dict] = None) -> dict:
        """
        获取当前用户信息

        :param token: JWT Token
        :param headers: 请求头字典
        :return: 用户信息字典
        """
        try:
            # 直接从认证服务获取用户信息
            logger.info(f"调用认证服务获取，token: {token[:10]}...")
            logger.info(f"认证服务URL: {self.url}")
            response = await self.client.post(
                f"{self.url}/verifyToken",
                headers={"Authorization": f"Bearer {token}"}
            )
            logger.info(f"认证服务响应状态码: {response.status_code}")
            response_data = response.json()
            logger.info(f"认证服务响应数据: {response_data}")
            if response.status_code == 200 and response_data.get('success', False):
                # 检查响应数据中是否有data字段
                if 'data' in response_data:
                    # 如果有data字段，返回data部分
                    data = response_data.get('data', {})
                    logger.info(f"认证服务返回的用户信息: {data}")
                    return data
                else:
                    # 如果没有data字段，直接返回响应数据（排除success、code、msg、time字段）
                    data = {k: v for k, v in response_data.items() if k not in ['success', 'code', 'msg', 'time']}
                    logger.info(f"认证服务返回的用户信息: {data}")
                    return data
            logger.warning(f"认证服务返回失败: {response_data}")
            return {}
        except Exception as e:
            logger.error(f"获取用户信息失败: {e}", exc_info=True)
            return {}

    async def check_permission(self, user_id: int, permission: str) -> bool:
        """
        检查用户是否拥有指定的细粒度权限

        :param user_id: 用户ID
        :param permission: 权限字符串（如：system:user:list）
        :return: 是否拥有该权限
        """
        try:
            logger.info(f"调用认证服务检查用户权限，user_id: {user_id}, permission: {permission}")
            logger.info(f"认证服务URL: {self.auth_url}")
            response = await self.client.post(
                f"{self.auth_url}/checkPermission?user_id={user_id}&permission={permission}"
            )
            logger.info(f"认证服务响应状态码: {response.status_code}")
            response_data = response.json()
            logger.info(f"认证服务响应数据: {response_data}")
            if response.status_code == 200 and response_data.get('success', False):
                return response_data.get('data', {}).get('hasPermission', False)
            logger.warning(f"认证服务权限检查返回失败: {response_data}")
            return False
        except Exception as e:
            logger.error(f"权限检查失败: {e}", exc_info=True)
            return False

    async def close(self) -> None:
        """关闭客户端"""
        if self._client:
            await self._client.aclose()
            self._client = None


def get_auth_client() -> AuthClient:
    """
    获取认证客户端实例

    :return: AuthClient实例
    """
    return AuthClient()


async def get_current_user(token: str, headers: Optional[dict] = None, auth_host: str = 'ruoyi-fastapi-auth', auth_port: int = 9098) -> dict:
    """
    获取当前用户信息

    :param token: JWT Token
    :param headers: 请求头字典
    :param auth_host: 认证服务地址
    :param auth_port: 认证服务端口
    :return: 用户信息字典
    """
    client = AuthClient(auth_host=auth_host, auth_port=auth_port)
    try:
        return await client.get_current_user(token, headers)
    finally:
        await client.close()
