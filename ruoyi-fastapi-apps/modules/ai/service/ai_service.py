import aiohttp
import json
import time
import sys
import os
from typing import AsyncGenerator, Optional

from ..utils.log_util import logger
from shared.config import AISettings, BackendConfig, ConsulConfig
from extensions.consul_client import consul_client


def get_backend_service_url(service_name: str = 'ruoyi-fastapi') -> str:
    """
    从Consul中发现后端服务地址，失败时使用配置中的默认地址
    
    :param service_name: 后端服务名称
    :return: 后端服务URL
    """
    logger.info(f'开始从Consul发现后端服务: {service_name}')
    try:
        logger.info(f'Consul配置: host={ConsulConfig.consul_host}, port={ConsulConfig.consul_port}')
        # 尝试从Consul中发现服务
        service_info = consul_client.get_service(
            host=ConsulConfig.consul_host,
            port=ConsulConfig.consul_port,
            service_name=service_name
        )
        
        logger.info(f'Consul服务发现结果: {service_info}')
        if service_info:
            host = service_info['Address']
            port = service_info['Port']
            logger.info(f'✅ 从Consul发现后端服务: {host}:{port}')
            return f'http://{host}:{port}'
        else:
            logger.warning(f'⚠️ 从Consul未发现后端服务 {service_name}，将使用配置中的默认地址')
    except Exception as e:
        logger.error(f'❌ 从Consul发现后端服务失败: {e}，将使用配置中的默认地址', exc_info=True)
    
    # 使用配置中的默认地址
    default_url = f'http://{BackendConfig.backend_host}:{BackendConfig.backend_port}'
    logger.info(f'使用配置中的默认地址: {default_url}')
    return default_url

# 从app模块导入监控指标
# 确保app模块可以被导入
app_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if app_dir not in sys.path:
    sys.path.insert(0, app_dir)

# 导入监控指标
try:
    from app import (
        AI_CHAT_REQUESTS_TOTAL,
        AI_CHAT_RESPONSE_TIME,
        AI_CHAT_TOKEN_USAGE,
        CHAT_HISTORY_OPERATIONS_TOTAL,
        API_ERRORS_TOTAL
    )
except ImportError as e:
    import logging
    logging.error(f"Failed to import metrics: {e}")
    # 如果导入失败，创建临时的dummy指标以避免程序崩溃
    class DummyCounter:
        def labels(self, **kwargs):
            return self
        def inc(self, amount=1):
            pass
    
    class DummyHistogram:
        def labels(self, **kwargs):
            return self
        def observe(self, value):
            pass
    
    AI_CHAT_REQUESTS_TOTAL = DummyCounter()
    AI_CHAT_RESPONSE_TIME = DummyHistogram()
    AI_CHAT_TOKEN_USAGE = DummyCounter()
    CHAT_HISTORY_OPERATIONS_TOTAL = DummyCounter()
    API_ERRORS_TOTAL = DummyCounter()


class AILocalConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self._settings = AISettings

    @property
    def ai_api_key(self) -> str:
        return self._settings.ai_api_key

    @property
    def ai_endpoint(self) -> str:
        return self._settings.ai_endpoint

    @property
    def ai_model_name(self) -> str:
        return self._settings.ai_model_name

    @property
    def ai_timeout(self) -> int:
        return self._settings.ai_timeout

    @property
    def ai_max_tokens(self) -> int:
        return self._settings.ai_max_tokens

    @property
    def ai_temperature(self) -> float:
        return self._settings.ai_temperature

    def configure(
        self,
        api_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        model_name: Optional[str] = None,
        timeout: Optional[int] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> None:
        if api_key is not None:
            self._settings.ai_api_key = api_key
        if endpoint is not None:
            self._settings.ai_endpoint = endpoint
        if model_name is not None:
            self._settings.ai_model_name = model_name
        if timeout is not None:
            self._settings.ai_timeout = timeout
        if max_tokens is not None:
            self._settings.ai_max_tokens = max_tokens
        if temperature is not None:
            self._settings.ai_temperature = temperature


_config = AILocalConfig()


class AIService:
    SUPPORTED_MODELS = [
        {'id': 'qwen-turbo', 'name': '通义千问 Turbo', 'description': '高速响应场景'},
        {'id': 'qwen-plus', 'name': '通义千问 Plus', 'description': '通用场景'},
        {'id': 'qwen-max', 'name': '通义千问 Max', 'description': '复杂推理场景'},
    ]

    @classmethod
    def set_config(cls, config: AILocalConfig) -> None:
        global _config
        _config = config

    @classmethod
    def configure(
        cls,
        api_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        model_name: Optional[str] = None,
        timeout: Optional[int] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> None:
        _config.configure(
            api_key=api_key,
            endpoint=endpoint,
            model_name=model_name,
            timeout=timeout,
            max_tokens=max_tokens,
            temperature=temperature,
        )

    @classmethod
    def _get_headers(cls) -> dict:
        return {
            'Authorization': f'Bearer {_config.ai_api_key}',
            'Content-Type': 'application/json',
        }

    @classmethod
    async def chat(
        cls,
        message: str,
        user_id: int,
        request,
        history: Optional[list] = None,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> dict:
        try:
            model = model_name or _config.ai_model_name
            temp = temperature if temperature is not None else _config.ai_temperature
            tokens = max_tokens if max_tokens else _config.ai_max_tokens
            
            # 记录请求开始
            start_time = time.time()

            messages = []
            if history:
                for item in history:
                    if isinstance(item, dict):
                        messages.append({'role': item.get('role', 'user'), 'content': item.get('content', '')})
                    else:
                        messages.append({'role': item.role, 'content': item.content})
            messages.append({'role': 'user', 'content': message})

            url = f'{_config.ai_endpoint}/chat/completions'
            payload = {
                'model': model,
                'messages': messages,
                'temperature': temp,
                'max_tokens': tokens,
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    headers=cls._get_headers(),
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=_config.ai_timeout),
                ) as response:
                    result = await response.json()
                    if 'choices' in result:
                        choice = result['choices'][0]
                        message_data = choice.get('message', {})
                        response_text = message_data.get('content', '')
                        usage = result.get('usage', {})
                        
                        # 记录token使用量
                        prompt_tokens = usage.get('prompt_tokens', 0)
                        completion_tokens = usage.get('completion_tokens', 0)
                        total_tokens = usage.get('total_tokens', 0)
                        
                        if prompt_tokens > 0:
                            AI_CHAT_TOKEN_USAGE.labels(model=model, token_type="prompt").inc(prompt_tokens)
                        if completion_tokens > 0:
                            AI_CHAT_TOKEN_USAGE.labels(model=model, token_type="completion").inc(completion_tokens)
                        if total_tokens > 0:
                            AI_CHAT_TOKEN_USAGE.labels(model=model, token_type="total").inc(total_tokens)
                        
                        # 记录响应时间
                        duration = time.time() - start_time
                        AI_CHAT_RESPONSE_TIME.labels(model=model).observe(duration)
                        
                        # 存储对话历史
                        try:
                            await cls.save_chat_history(
                                message=message,
                                response=response_text,
                                model_name=model,
                                temperature=temp,
                                max_tokens=tokens,
                                user_id=user_id,
                                request=request
                            )
                            logger.info(f'存储对话历史成功，用户ID: {user_id}')
                        except Exception as api_error:
                            logger.error(f'调用对话历史存储API失败: {api_error}')
                        
                        # 记录成功请求
                        AI_CHAT_REQUESTS_TOTAL.labels(model=model, status="success").inc()
                        
                        return {
                            'response': response_text,
                            'model_name': model,
                            'usage': {
                                'prompt_tokens': prompt_tokens,
                                'completion_tokens': completion_tokens,
                                'total_tokens': total_tokens,
                            },
                        }
                    else:
                        error_msg = result.get('error', {}).get('message', '调用AI模型失败')
                        logger.error(f'AI模型调用失败: {error_msg}')
                        # 记录失败请求
                        AI_CHAT_REQUESTS_TOTAL.labels(model=model, status="failure").inc()
                        raise Exception(f'调用AI模型失败: {error_msg}')
        except Exception as e:
            # 记录失败请求
            AI_CHAT_REQUESTS_TOTAL.labels(model=model, status="failure").inc()
            logger.exception(f'AI对话异常: {e}')
            API_ERRORS_TOTAL.labels(endpoint='/ai/chat', error_type=type(e).__name__).inc()
            raise

    @classmethod
    async def stream_chat(
        cls,
        message: str,
        user_id: int,
        request,
        history: Optional[list] = None,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None
    ) -> AsyncGenerator[str, None]:
        try:
            model = model_name or _config.ai_model_name
            temp = temperature if temperature is not None else _config.ai_temperature
            tokens = _config.ai_max_tokens

            messages = []
            if history:
                for item in history:
                    if isinstance(item, dict):
                        messages.append({'role': item.get('role', 'user'), 'content': item.get('content', '')})
                    else:
                        messages.append({'role': item.role, 'content': item.content})
            messages.append({'role': 'user', 'content': message})

            url = f'{_config.ai_endpoint}/chat/completions'
            payload = {
                'model': model,
                'messages': messages,
                'temperature': temp,
                'stream': True,
                'max_tokens': tokens
            }

            # 收集完整的AI响应
            complete_response = ""

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    headers=cls._get_headers(),
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=_config.ai_timeout),
                ) as response:
                    # 使用aiter_bytes()按字节分块读取响应内容
                    buffer = b''
                    async for chunk in response.content.iter_chunked(1024):
                        buffer += chunk
                        
                        # 按换行符分割数据
                        lines = buffer.split(b'\n')
                        buffer = lines.pop()  # 保留最后不完整的行
                        
                        for line in lines:
                            line_str = line.decode('utf-8', errors='ignore').strip()
                            if not line_str:
                                continue
                            if line_str.startswith('data:'):
                                data_content = line_str[5:].strip()
                                if data_content == '[DONE]':
                                    # 流式结束，保存完整对话历史
                                    if complete_response:
                                        try:
                                            await cls.save_chat_history(
                                                message=message,
                                                response=complete_response,
                                                model_name=model,
                                                temperature=temp,
                                                max_tokens=tokens,
                                                user_id=user_id,
                                                request=request
                                            )
                                            logger.info(f'存储流式对话历史成功，用户ID: {user_id}')
                                        except Exception as save_error:
                                            logger.error(f'存储流式对话历史失败: {save_error}')
                                    yield 'data: [DONE]\n\n'
                                    continue
                                try:
                                    chunk_data = json.loads(data_content)
                                    if 'choices' in chunk_data:
                                        choice = chunk_data['choices'][0]
                                        delta = choice.get('delta', {})
                                        content = delta.get('content', '')
                                        if content:
                                            complete_response += content
                                            # 立即返回新内容，确保流式效果
                                            yield f'data: {json.dumps({"choices": [{"delta": {"content": content}}]})}\n\n'
                                except json.JSONDecodeError:
                                    continue
        except Exception as e:
            logger.exception(f'AI流式对话异常: {e}')
            raise

    @classmethod
    async def batch_chat(
        cls,
        messages: list[str],
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> list[dict]:
        import asyncio
        tasks = [cls.chat(msg, model_name=model_name, temperature=temperature, user_id=1) for msg in messages]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        responses = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f'批量调用第{i+1}条消息失败: {result}')
                responses.append({'error': str(result), 'message': messages[i]})
            else:
                responses.append(result)
        return responses

    @classmethod
    def get_supported_models(cls) -> list[dict]:
        return cls.SUPPORTED_MODELS

    @classmethod
    async def get_chat_history(
        cls,
        user_id: int,
        request=None
    ) -> dict:
        """
        获取对话历史记录
        
        :param user_id: 用户ID（可选，默认1）
        :param request: FastAPI请求对象（可选，用于获取认证信息）
        :return: 对话历史记录
        """
        try:
            # 记录对话历史操作
            CHAT_HISTORY_OPERATIONS_TOTAL.labels(operation="get").inc()
            # 构建API请求参数
            params = {}
            
            # 构建认证头
            headers = {}
            
            # 首先获取用户信息，确保使用实际的认证用户ID
            actual_user_id = None
            user_name = None
            
            if request and hasattr(request, 'state') and hasattr(request.state, 'user'):
                user = request.state.user
                # 尝试获取user_id（处理不同的用户对象格式）
                if hasattr(user, 'user') and user.user:
                    # 完整的CurrentUserModel格式
                    actual_user_id = getattr(user.user, 'user_id', None)
                    user_name = getattr(user.user, 'user_name', None)
                elif hasattr(user, 'user_id'):
                    # 简化的用户对象格式（TokenPayload）
                    actual_user_id = user.user_id
                    user_name = getattr(user, 'user_name', None)
            
            # 如果没有获取到实际用户ID，使用传入的user_id作为备选
            if not actual_user_id:
                actual_user_id = user_id
            
            # 始终设置X-User-Id头为实际的用户ID
            headers['X-User-Id'] = str(actual_user_id)
            params['user_id'] = actual_user_id  # 使用实际的用户ID
            
            # 优先获取Authorization头
            if request and hasattr(request, 'headers') and 'Authorization' in request.headers:
                headers['Authorization'] = request.headers['Authorization']
            
            if user_name:
                headers['X-User-Name'] = user_name
            
            logger.info(f'构建对话历史请求头: {headers}, 参数: {params}')
            
            # 调用backend API获取对话历史
            backend_base_url = get_backend_service_url()
            backend_url = f'{backend_base_url}/ai/chat/history'
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    backend_url,
                    params=params,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    response_text = await response.text()
                    logger.info(f'后端API响应状态: {response.status}, 响应内容: {response_text}')
                    
                    # 尝试解析JSON响应，如果失败则作为字符串处理
                    try:
                        result = json.loads(response_text)
                    except json.JSONDecodeError:
                        result = response_text
                    
                    if response.status == 200:
                        if isinstance(result, dict):
                            if result.get("code") == 200 or result.get("success"):
                                logger.info(f'获取对话历史成功，用户ID: {params["user_id"]}, 共{result.get("data", {}).get("total", 0)}条记录')
                                return result.get('data', {})
                            else:
                                error_msg = result.get("msg", "未知错误")
                                logger.error(f'获取对话历史失败: {error_msg}')
                                raise Exception(f'获取对话历史失败: {error_msg}')
                        else:
                            logger.warning(f'后端返回非JSON格式的成功响应: {result}')
                            return {}
                    else:
                        if isinstance(result, dict):
                            error_msg = result.get("msg", "未知错误")
                        else:
                            error_msg = result
                        logger.error(f'获取对话历史失败: {error_msg}')
                        raise Exception(f'获取对话历史失败: {error_msg}')
        except Exception as e:
            logger.exception(f'获取对话历史异常: {e}')
            raise
    
    @classmethod
    async def delete_chat_history(
        cls,
        user_id: int,
        request=None
    ) -> bool:
        """
        删除对话历史记录
        
        :param user_id: 用户ID
        :param request: FastAPI请求对象（可选，用于获取认证信息）
        :return: 是否删除成功
        """
        try:
            # 记录对话历史操作
            CHAT_HISTORY_OPERATIONS_TOTAL.labels(operation="delete").inc()
            # 构建认证头
            headers = {
                'X-User-Id': str(user_id)  # 确保设置X-User-Id头
            }
            
            # 构建查询参数
            params = {'user_id': user_id}
            
            # 优先获取Authorization头
            if request and hasattr(request, 'headers') and 'Authorization' in request.headers:
                headers['Authorization'] = request.headers['Authorization']
            
            # 尝试获取用户名称（可选）
            if request and hasattr(request, 'state') and hasattr(request.state, 'user'):
                user = request.state.user
                user_name = None
                
                if hasattr(user, 'user') and user.user:
                    # 完整的CurrentUserModel格式
                    user_name = getattr(user.user, 'user_name', None)
                elif hasattr(user, 'user_name'):
                    # 简化的用户对象格式
                    user_name = user.user_name
                
                if user_name:
                    headers['X-User-Name'] = user_name
            
            # 调用backend API删除对话历史
            backend_base_url = get_backend_service_url()
            backend_url = f'{backend_base_url}/ai/chat/history'
            async with aiohttp.ClientSession() as session:
                async with session.delete(
                    backend_url,
                    params=params,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    response_text = await response.text()
                    logger.info(f'删除对话历史后端API响应状态: {response.status}, 响应内容: {response_text}')
                    
                    # 尝试解析JSON响应，如果失败则作为字符串处理
                    try:
                        result = json.loads(response_text)
                    except json.JSONDecodeError:
                        result = response_text
                    
                    if response.status == 200:
                        logger.info(f'删除对话历史成功，用户ID: {params["user_id"]}')
                        return True
                    else:
                        if isinstance(result, dict):
                            error_msg = result.get("msg", "未知错误")
                        else:
                            error_msg = result
                        logger.error(f'删除对话历史失败: {error_msg}')
                        return False
        except Exception as e:
            logger.exception(f'删除对话历史异常: {e}')
            return False
    
    @classmethod
    async def save_chat_history(
        cls,
        message: str,
        response: str,
        model_name: str,
        temperature: float,
        max_tokens: int,
        user_id: int,
        request=None
    ) -> bool:
        """
        保存对话历史记录
        
        :param message: 用户消息
        :param response: AI响应
        :param model_name: 模型名称
        :param temperature: 温度参数
        :param max_tokens: 最大token数
        :param user_id: 用户ID
        :param request: FastAPI请求对象
        :return: 是否保存成功
        """
        try:
            # 记录对话历史操作
            CHAT_HISTORY_OPERATIONS_TOTAL.labels(operation="save").inc()
            # 构建对话历史数据
            import uuid
            chat_history_data = {
                'user_id': user_id,
                'session_id': str(uuid.uuid4()),  # 生成唯一的会话ID
                'message': message,
                'response': response,
                'model_name': model_name,
                'temperature': temperature,
                'max_tokens': max_tokens,
                'usage': {},
                'remark': f'AI对话 - {model_name}'
            }
            
            # 构建认证头
            headers = {}
            # 始终设置X-User-Id头
            headers['X-User-Id'] = str(user_id)
            
            if request and hasattr(request, 'headers') and 'Authorization' in request.headers:
                headers['Authorization'] = request.headers['Authorization']
            
            # 从请求中获取更多用户信息
            if request and hasattr(request, 'state') and hasattr(request.state, 'user'):
                user = request.state.user
                user_name = None
                
                if hasattr(user, 'user') and user.user:
                    user_name = getattr(user.user, 'user_name', None)
                elif hasattr(user, 'user_name'):
                    user_name = user.user_name
                
                if user_name:
                    headers['X-User-Name'] = user_name
            
            logger.info(f'构建存储对话历史请求头: {headers}')
            
            # 调用backend API存储对话历史
            backend_base_url = get_backend_service_url()
            backend_url = f'{backend_base_url}/ai/chat/history'
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    backend_url,
                    json=chat_history_data,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    response_text = await response.text()
                    logger.info(f'存储对话历史后端API响应状态: {response.status}, 响应内容: {response_text}')
                    
                    try:
                        result = json.loads(response_text)
                    except json.JSONDecodeError:
                        result = response_text
                    
                    if response.status == 200:
                        if isinstance(result, dict):
                            if result.get("code") == 200 or result.get("success"):
                                logger.info(f'存储对话历史成功，用户ID: {user_id}')
                                return True
                            else:
                                error_msg = result.get("msg", "未知错误")
                                logger.error(f'存储对话历史失败: {error_msg}')
                                return False
                        else:
                            logger.warning(f'后端返回非JSON格式的成功响应: {result}')
                            logger.info(f'存储对话历史成功，用户ID: {user_id}')
                            return True
                    else:
                        if isinstance(result, dict):
                            error_msg = result.get("msg", "未知错误")
                        else:
                            error_msg = result
                        logger.error(f'存储对话历史失败: {error_msg}')
                        return False
        except Exception as e:
            logger.exception(f'存储对话历史异常: {e}')
            return False
