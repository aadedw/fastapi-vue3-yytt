"""
监控中心微服务配置文件
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings


class AppConfig(BaseSettings):
    """应用基本配置"""
    app_name: str = "ruoyi-fastapi-monitor"
    app_version: str = "1.0.0"
    app_env: str = "dev"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 9201
    secret_key: str = "ruoyi-fastapi-monitor-secret-key"
    app_same_time_login: bool = False
    
    class Config:
        env_file = ".env"
        env_prefix = "APP_"


class JwtConfig(BaseSettings):
    """JWT配置"""
    jwt_secret: str = "b01c66dc2c58dc6a0aabfe2144256be36226de378bf87f72c0c795dda67f4d55"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    jwt_redis_expire_minutes: int = 30
    
    class Config:
        env_file = ".env"
        env_prefix = "JWT_"


class DatabaseConfig(BaseSettings):
    """数据库配置"""
    db_url: str = "mysql+asyncmy://root:root@ruoyi-mysql:3306/ruoyi-fastapi?charset=utf8mb4"
    echo: bool = False
    pool_size: int = 10
    max_overflow: int = 20
    
    class Config:
        env_file = ".env"
        env_prefix = "DB_"


class RedisConfig(BaseSettings):
    """Redis配置"""
    host: str = "ruoyi-redis"
    port: int = 6379
    db: int = 2
    password: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_prefix = "REDIS_"


class ConsulConfig(BaseSettings):
    """Consul配置"""
    enabled: bool = True
    host: str = "localhost"
    port: int = 8500
    service_name: str = "monitor"
    service_id: str = "monitor-001"
    tags: list[str] = ["monitor", "v1"]
    check_interval: str = "10s"
    check_timeout: str = "5s"
    
    class Config:
        env_file = ".env"
        env_prefix = "CONSUL_"


class PrometheusConfig(BaseSettings):
    """Prometheus监控配置"""
    enabled: bool = True
    endpoint: str = "/metrics"
    excluded_handlers: list[str] = ["/metrics", "/health"]
    
    class Config:
        env_file = ".env"
        env_prefix = "PROMETHEUS_"


class LogConfig(BaseSettings):
    """日志配置"""
    level: str = "INFO"
    log_path: str = "./logs"
    logstash_host: Optional[str] = None
    logstash_port: int = 5000
    
    class Config:
        env_file = ".env"
        env_prefix = "LOG_"


class ElasticsearchConfig(BaseSettings):
    """Elasticsearch配置"""
    enabled: bool = True
    host: str = "elasticsearch"
    port: int = 9200
    username: Optional[str] = None
    password: Optional[str] = None
    index_prefix: str = "application-logs-"
    max_result_window: int = 10000
    
    class Config:
        env_file = ".env"
        env_prefix = "ES_"


# 实例化配置对象
app_config = AppConfig()
db_config = DatabaseConfig()
redis_config = RedisConfig()
consul_config = ConsulConfig()
prometheus_config = PrometheusConfig()
log_config = LogConfig()
es_config = ElasticsearchConfig()
jwt_config = JwtConfig()
