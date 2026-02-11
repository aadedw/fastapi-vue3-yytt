import argparse
import configparser
import os
import sys
from typing import Literal

from dotenv import load_dotenv
from pydantic import computed_field
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    """
    应用配置
    """

    app_env: str = 'dev'
    app_name: str = 'RuoYi-FasAPI'
    app_root_path: str = '/'
    app_host: str = '127.0.0.1'
    app_port: int = 9099
    app_version: str = '1.0.0'
    app_reload: bool = True
    app_ip_location_query: bool = True
    app_same_time_login: bool = True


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
    db_host: str = '127.0.0.1'
    db_port: int = 3306
    db_username: str = 'root'
    db_password: str = 'mysqlroot'
    db_database: str = 'ruoyi-fastapi'
    db_echo: bool = True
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

    redis_host: str = '127.0.0.1'
    redis_port: int = 6379
    redis_username: str = ''
    redis_password: str = ''
    redis_database: int = 2


class ConsulSettings(BaseSettings):
    """
    Consul配置
    """

    consul_host: str = 'consul'
    consul_port: int = 8500
    consul_service_name: str = 'core'  # 使用SERVICE_NAME环境变量或默认值
    consul_service_tags: str = 'fastapi,ruoyi'
    consul_check_interval: str = '10s'
    consul_check_timeout: str = '5s'
    consul_enabled: bool = True

    class Config:
        env_prefix = ''
        fields = {
            'consul_service_name': {
                'env': ['SERVICE_NAME', 'CONSUL_SERVICE_NAME']
            }
        }


class AISettings(BaseSettings):
    """
    AI大模型配置 - 阿里百炼DashScope (OpenAI兼容模式)
    """

    ai_api_key: str = ''
    ai_endpoint: str = 'https://dashscope.aliyuncs.com/compatible-mode/v1'
    ai_model_name: str = 'qwen-turbo'
    ai_timeout: int = 60
    ai_max_tokens: int = 2000
    ai_temperature: float = 0.7


class GenSettings:
    """
    代码生成配置
    """

    author = 'insistence'
    package_name = 'module_admin.system'
    auto_remove_pre = False
    table_prefix = 'sys_'
    allow_overwrite = False

    GEN_PATH = 'vf_admin/gen_path'

    def __init__(self) -> None:
        if not os.path.exists(self.GEN_PATH):
            os.makedirs(self.GEN_PATH)


class UploadSettings:
    """
    上传配置
    """

    UPLOAD_PREFIX = '/profile'
    UPLOAD_PATH = 'vf_admin/upload_path'
    UPLOAD_MACHINE = 'A'
    DEFAULT_ALLOWED_EXTENSION = [
        # 图片
        'bmp',
        'gif',
        'jpg',
        'jpeg',
        'png',
        # word excel powerpoint
        'doc',
        'docx',
        'xls',
        'xlsx',
        'ppt',
        'pptx',
        'html',
        'htm',
        'txt',
        # 压缩文件
        'rar',
        'zip',
        'gz',
        'bz2',
        # 视频格式
        'mp4',
        'avi',
        'rmvb',
        # pdf
        'pdf',
    ]
    DOWNLOAD_PATH = 'vf_admin/download_path'

    def __init__(self) -> None:
        if not os.path.exists(self.UPLOAD_PATH):
            os.makedirs(self.UPLOAD_PATH)
        if not os.path.exists(self.DOWNLOAD_PATH):
            os.makedirs(self.DOWNLOAD_PATH)


class CachePathConfig:
    """
    缓存目录配置
    """

    PATH = os.path.join(os.path.abspath(os.getcwd()), 'caches')
    PATHSTR = 'caches'


class GetConfig:
    """
    获取配置
    """

    def __init__(self) -> None:
        self.parse_cli_args()

    def get_app_config(self) -> AppSettings:
        """
        获取应用配置
        """
        try:
            from common.consul.consul_util import ConsulUtil
            # 直接使用ConsulSettings获取Consul配置，避免导入尚未定义的ConsulConfig
            consul_config = ConsulSettings()
            if consul_config.consul_enabled:
                # 从Consul KV读取应用配置
                app_env = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "app/env")
                if app_env:
                    os.environ["APP_ENV"] = app_env
                
                app_name = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "app/name")
                if app_name:
                    os.environ["APP_NAME"] = app_name
                    
                app_root_path = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "app/root_path")
                if app_root_path:
                    os.environ["APP_ROOT_PATH"] = app_root_path
                    
                app_host = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "app/host")
                if app_host:
                    os.environ["APP_HOST"] = app_host
                    
                app_port = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "app/port")
                if app_port:
                    os.environ["APP_PORT"] = app_port
                    
                app_version = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "app/version")
                if app_version:
                    os.environ["APP_VERSION"] = app_version
                    
                app_reload = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "app/reload")
                if app_reload:
                    os.environ["APP_RELOAD"] = app_reload
        except Exception as e:
            print(f"从Consul KV读取应用配置失败: {e}")
            
        # 实例化应用配置模型
        return AppSettings()

    def get_jwt_config(self) -> JwtSettings:
        """
        获取Jwt配置
        """
        try:
            from common.consul.consul_util import ConsulUtil
            # 直接使用ConsulSettings获取Consul配置，避免导入尚未定义的ConsulConfig
            consul_config = ConsulSettings()
            if consul_config.consul_enabled:
                # 从Consul KV读取JWT配置
                jwt_secret = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "jwt/secret")
                if jwt_secret:
                    os.environ["JWT_SECRET"] = jwt_secret
                    
                jwt_algorithm = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "jwt/algorithm")
                if jwt_algorithm:
                    os.environ["JWT_ALGORITHM"] = jwt_algorithm
                    
                jwt_expire_minutes = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "jwt/expire_minutes")
                if jwt_expire_minutes:
                    os.environ["JWT_EXPIRE_MINUTES"] = jwt_expire_minutes
                    
                jwt_redis_expire_minutes = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "jwt/redis_expire_minutes")
                if jwt_redis_expire_minutes:
                    os.environ["JWT_REDIS_EXPIRE_MINUTES"] = jwt_redis_expire_minutes
        except Exception as e:
            print(f"从Consul KV读取JWT配置失败: {e}")
            
        # 实例化Jwt配置模型
        return JwtSettings()

    def get_database_config(self) -> DataBaseSettings:
        """
        获取数据库配置
        """
        try:
            from common.consul.consul_util import ConsulUtil
            # 直接使用ConsulSettings获取Consul配置，避免导入尚未定义的ConsulConfig
            consul_config = ConsulSettings()
            if consul_config.consul_enabled:
                # 从Consul KV读取数据库配置
                db_type = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "database/type")
                if db_type:
                    os.environ["DB_TYPE"] = db_type
                    
                db_host = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "database/host")
                if db_host:
                    os.environ["DB_HOST"] = db_host
                    
                db_port = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "database/port")
                if db_port:
                    os.environ["DB_PORT"] = db_port
                    
                db_username = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "database/username")
                if db_username:
                    os.environ["DB_USERNAME"] = db_username
                    
                db_password = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "database/password")
                if db_password:
                    os.environ["DB_PASSWORD"] = db_password
                    
                db_database = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "database/database")
                if db_database:
                    os.environ["DB_DATABASE"] = db_database
        except Exception as e:
            print(f"从Consul KV读取数据库配置失败: {e}")
            
        # 实例化数据库配置模型
        return DataBaseSettings()

    def get_redis_config(self) -> RedisSettings:
        """
        获取Redis配置
        """
        try:
            from common.consul.consul_util import ConsulUtil
            # 直接使用ConsulSettings获取Consul配置，避免导入尚未定义的ConsulConfig
            consul_config = ConsulSettings()
            if consul_config.consul_enabled:
                # 从Consul KV读取Redis配置
                redis_host = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "redis/host")
                if redis_host:
                    os.environ["REDIS_HOST"] = redis_host
                    
                redis_port = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "redis/port")
                if redis_port:
                    os.environ["REDIS_PORT"] = redis_port
                    
                redis_username = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "redis/username")
                if redis_username:
                    os.environ["REDIS_USERNAME"] = redis_username
                    
                redis_password = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "redis/password")
                if redis_password:
                    os.environ["REDIS_PASSWORD"] = redis_password
                    
                redis_database = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "redis/database")
                if redis_database:
                    os.environ["REDIS_DATABASE"] = redis_database
        except Exception as e:
            print(f"从Consul KV读取Redis配置失败: {e}")
            
        # 实例化Redis配置模型
        return RedisSettings()

    def get_consul_config(self) -> ConsulSettings:
        """
        获取Consul配置
        """
        try:
            from common.consul.consul_util import ConsulUtil
            # 从本地环境变量先读取Consul基本配置
            consul_config = ConsulSettings()
            if consul_config.consul_enabled:
                # 从Consul KV读取Consul配置
                consul_host = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "consul/host")
                if consul_host:
                    os.environ["CONSUL_HOST"] = consul_host
                    
                consul_port = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "consul/port")
                if consul_port:
                    os.environ["CONSUL_PORT"] = consul_port
                    
                consul_service_name = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "consul/service_name")
                if consul_service_name:
                    os.environ["CONSUL_SERVICE_NAME"] = consul_service_name
                    
                consul_service_tags = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "consul/service_tags")
                if consul_service_tags:
                    os.environ["CONSUL_SERVICE_TAGS"] = consul_service_tags
                    
                consul_check_interval = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "consul/check_interval")
                if consul_check_interval:
                    os.environ["CONSUL_CHECK_INTERVAL"] = consul_check_interval
                    
                consul_check_timeout = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "consul/check_timeout")
                if consul_check_timeout:
                    os.environ["CONSUL_CHECK_TIMEOUT"] = consul_check_timeout
        except Exception as e:
            print(f"从Consul KV读取Consul配置失败: {e}")
            
        return ConsulSettings()

    def get_ai_config(self) -> AISettings:
        """
        获取AI大模型配置
        """
        try:
            from common.consul.consul_util import ConsulUtil
            # 直接使用ConsulSettings获取Consul配置，避免导入尚未定义的ConsulConfig
            consul_config = ConsulSettings()
            if consul_config.consul_enabled:
                # 从Consul KV读取AI配置
                ai_api_key = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "ai/api_key")
                if ai_api_key:
                    os.environ["AI_API_KEY"] = ai_api_key
                    
                ai_endpoint = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "ai/endpoint")
                if ai_endpoint:
                    os.environ["AI_ENDPOINT"] = ai_endpoint
                    
                ai_model_name = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "ai/model_name")
                if ai_model_name:
                    os.environ["AI_MODEL_NAME"] = ai_model_name
                    
                ai_timeout = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "ai/timeout")
                if ai_timeout:
                    os.environ["AI_TIMEOUT"] = ai_timeout
                    
                ai_max_tokens = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "ai/max_tokens")
                if ai_max_tokens:
                    os.environ["AI_MAX_TOKENS"] = ai_max_tokens
                    
                ai_temperature = ConsulUtil.get_kv(consul_config.consul_host, consul_config.consul_port, "ai/temperature")
                if ai_temperature:
                    os.environ["AI_TEMPERATURE"] = ai_temperature
        except Exception as e:
            print(f"从Consul KV读取AI配置失败: {e}")
            
        return AISettings()

    def get_gen_config(self) -> GenSettings:
        """
        获取代码生成配置
        """
        # 实例化代码生成配置
        return GenSettings()

    def get_upload_config(self) -> UploadSettings:
        """
        获取上传配置
        """
        # 实例上传配置
        return UploadSettings()

    @staticmethod
    def parse_cli_args() -> None:
        """
        解析命令行参数
        """
        # 检查是否在alembic环境中运行，如果是则跳过参数解析
        if 'alembic' in sys.argv[0] or any('alembic' in arg for arg in sys.argv):
            ini_config = configparser.ConfigParser()
            ini_config.read('alembic.ini', encoding='utf-8')
            if 'settings' in ini_config:
                # 获取env选项
                env_value = ini_config['settings'].get('env')
                os.environ['APP_ENV'] = env_value if env_value else 'dev'
        elif 'uvicorn' in sys.argv[0]:
            # 使用uvicorn启动时，命令行参数需要按照uvicorn的文档进行配置，无法自定义参数
            pass
        else:
            # 使用argparse定义命令行参数
            parser = argparse.ArgumentParser(description='命令行参数')
            parser.add_argument('--env', type=str, default='', help='运行环境')
            # 解析命令行参数
            args = parser.parse_args()
            # 设置环境变量，如果未设置命令行参数，默认APP_ENV为dev
            os.environ['APP_ENV'] = args.env if args.env else 'dev'
        # 读取运行环境
        run_env = os.environ.get('APP_ENV', '')
        # 运行环境未指定时默认加载.env.dev
        env_file = '.env.dev'
        # 运行环境不为空时按命令行参数加载对应.env文件
        if run_env != '':
            env_file = f'.env.{run_env}'
        # 加载配置 - 使用绝对路径
        env_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', env_file)
        load_dotenv(env_file_path)


# 实例化获取配置类
get_config = GetConfig()
# 应用配置
AppConfig = get_config.get_app_config()
# Jwt配置
JwtConfig = get_config.get_jwt_config()
# 数据库配置
DataBaseConfig = get_config.get_database_config()
# Redis配置
RedisConfig = get_config.get_redis_config()
# Consul配置
ConsulConfig = get_config.get_consul_config()
# AI大模型配置
AIConfig = get_config.get_ai_config()
# 代码生成配置
GenConfig = get_config.get_gen_config()
# 上传配置
UploadConfig = get_config.get_upload_config()
