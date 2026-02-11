import argparse
import configparser
import os
import sys
from typing import Literal

from dotenv import load_dotenv
from pydantic import computed_field, validator
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    """
    应用配置
    """

    app_env: str = 'dev'
    app_name: str = 'RuoYi-FastAPI-Auth'
    app_root_path: str = ''
    app_host: str = '0.0.0.0'  # 在Docker中需要监听所有接口
    app_port: int = 9098  # 认证服务使用不同的端口
    app_version: str = '1.0.0'
    app_reload: bool = False  # 在Docker中关闭自动重载
    app_ip_location_query: bool = True
    app_same_time_login: bool = False


class JwtSettings(BaseSettings):
    """
    Jwt配置
    """

    jwt_secret: str = 'b01c66dc2c58dc6a0aabfe2144256be36226de378bf87f72c0c795dda67f4d55'
    jwt_algorithm: str = 'HS256'
    jwt_expire_minutes: int = 1440
    jwt_redis_expire_minutes: int = 30


class DataBaseSettings(BaseSettings):
    """
    数据库配置
    """

    db_type: Literal['mysql', 'postgresql'] = 'mysql'
    db_host: str = 'ruoyi-mysql'  # Docker Compose服务名
    db_port: int = 3306  # 容器内部端口
    db_username: str = 'root'
    db_password: str = 'root'  # 与Docker Compose中配置的MYSQL_ROOT_PASSWORD一致
    db_database: str = 'ruoyi-fastapi'
    db_echo: bool = False  # 在生产环境中关闭SQL日志
    db_max_overflow: int = 10
    db_pool_size: int = 50
    db_pool_recycle: int = 3600
    db_pool_timeout: int = 30

    @computed_field
    @property
    def sqlglot_parse_dialect(self) -> str:
        if self.db_type == 'postgresql':
            return 'postgres'
        return self.db_type


class RedisSettings(BaseSettings):
    """
    Redis配置
    """

    redis_host: str = 'ruoyi-redis'  # Docker Compose服务名
    redis_port: int = 6379  # 容器内部端口
    redis_username: str = ''
    redis_password: str = ''
    redis_database: int = 2


class ConsulSettings(BaseSettings):
    """
    Consul配置
    """

    consul_host: str = 'consul'  # Docker Compose服务名
    consul_port: int = 8500  # 容器内部端口
    consul_service_name: str = 'auth'  # 使用SERVICE_NAME环境变量或默认值
    consul_service_tags: str = 'fastapi,auth'
    consul_check_interval: str = '10s'
    consul_check_timeout: str = '5s'
    consul_enabled: bool = True  # 启用Consul服务发现

    class Config:
        env_file = '.env.dockermy'  # 使用.env.dockermy环境文件
        env_prefix = ''
        env_file_encoding = 'utf-8'
        extra = 'ignore'  # 忽略多余的环境变量


# 加载环境变量
load_dotenv()

class CachePathConfig:
    """
    缓存目录配置
    """

    PATH = os.path.join(os.path.abspath(os.getcwd()), 'caches')
    PATHSTR = 'caches'
# 实例化配置对象
AppConfig = AppSettings()
JwtConfig = JwtSettings()
DataBaseConfig = DataBaseSettings()
RedisConfig = RedisSettings()
CachePathConfig = CachePathConfig()

# 手动设置Consul服务名称，优先使用SERVICE_NAME环境变量
ConsulConfig = ConsulSettings()
if os.getenv('SERVICE_NAME'):
    ConsulConfig.consul_service_name = os.getenv('SERVICE_NAME')
elif os.getenv('CONSUL_SERVICE_NAME'):
    ConsulConfig.consul_service_name = os.getenv('CONSUL_SERVICE_NAME')