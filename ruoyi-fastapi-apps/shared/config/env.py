import os
from functools import lru_cache

from dotenv import load_dotenv
from pydantic_settings import BaseSettings


def load_app_env(env_file: str = '.env.dev') -> None:
    """加载环境配置文件"""
    # 使用绝对路径加载环境文件
    env_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), env_file)
    load_dotenv(env_file_path, override=True)


# 根据环境变量或命令行参数加载不同的环境配置
env_file = os.getenv('APP_ENV_FILE', '.env.dev')
if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.env.dockermy')):
    env_file = '.env.dockermy'  # 如果存在dockermy环境文件，则优先使用
load_app_env(env_file)


class AppSettings(BaseSettings):
    app_env: str = 'dev'
    app_name: str = 'RuoYi-FastAPI-Apps'
    app_host: str = '0.0.0.0'
    app_port: int = 9100
    app_version: str = '1.0.0'
    app_reload: bool = True


class AISettings(BaseSettings):
    ai_api_key: str = ''
    ai_endpoint: str = ''
    ai_model_name: str = ''
    ai_timeout: int = 60
    ai_max_tokens: int = 2000
    ai_temperature: float = 0.7


class BackendSettings(BaseSettings):
    backend_host: str = 'localhost'
    backend_port: int = 9099


class RedisSettings(BaseSettings):
    redis_host: str = 'localhost'
    redis_port: int = 6379
    redis_database: int = 0
    redis_password: str = ''
    key_prefix: str = 'ruoyi:apps:'


class ConsulSettings(BaseSettings):
    consul_enabled: bool = True
    consul_host: str = 'localhost'
    consul_port: int = 8500
    consul_username: str = ''
    consul_password: str = ''
    consul_service_name: str = 'apps'  # 使用SERVICE_NAME环境变量或默认值
    consul_service_tags: str = 'fastapi,apps'
    consul_check_interval: str = '10s'
    consul_check_timeout: str = '5s'

    class Config:
        env_file = '.env'
        env_prefix = ''
        fields = {
            'consul_service_name': {
                'env': ['SERVICE_NAME', 'CONSUL_SERVICE_NAME']
            },
            'consul_host': {
                'env': ['CONSUL_HOST']
            },
            'consul_port': {
                'env': ['CONSUL_PORT']
            }
        }


class ServiceSettings(BaseSettings):
    service_name: str = 'apps'  # 使用SERVICE_NAME环境变量或默认值
    service_id: str = 'apps-001'
    app_host: str = '127.0.0.1'
    app_port: int = 9100
    debug: bool = False
    modules: list = []
    app_root_path: str = '/api'

    class Config:
        env_file = '.env'
        env_prefix = ''
        fields = {
            'service_name': {
                'env': ['SERVICE_NAME']
            },
            'service_id': {
                'env': ['SERVICE_ID']
            },
            'app_port': {
                'env': ['APP_PORT']
            }
        }


@lru_cache()
def get_app_settings() -> AppSettings:
    return AppSettings()


@lru_cache()
def get_ai_settings() -> AISettings:
    return AISettings()


@lru_cache()
def get_backend_settings() -> BackendSettings:
    return BackendSettings()


@lru_cache()
def get_redis_settings() -> RedisSettings:
    return RedisSettings()


@lru_cache()
def get_consul_settings() -> ConsulSettings:
    return ConsulSettings()


@lru_cache()
def get_service_settings() -> ServiceSettings:
    return ServiceSettings()


AppConfig = get_app_settings()
AISettings = get_ai_settings()
BackendConfig = get_backend_settings()
RedisConfig = get_redis_settings()
ConsulConfig = get_consul_settings()
ServiceConfig = get_service_settings()
