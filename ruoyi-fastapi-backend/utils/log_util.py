import os
import sys
import time

from loguru import logger as _logger
from loguru._logger import Logger

from middlewares.trace_middleware import TraceCtx


class LoggerInitializer:
    def __init__(self) -> None:
        self.log_path = os.path.join(os.getcwd(), 'logs')
        self.__ensure_log_directory_exists()
        self.log_path_error = os.path.join(self.log_path, f'{time.strftime("%Y-%m-%d")}_error.log')

    def __ensure_log_directory_exists(self) -> None:
        """
        确保日志目录存在，如果不存在则创建
        """
        if not os.path.exists(self.log_path):
            os.mkdir(self.log_path)

    @staticmethod
    def __filter(log: dict) -> dict:
        """
        自定义日志过滤器，添加trace_id
        """
        log['trace_id'] = TraceCtx.get_id()
        return log

    def init_log(self) -> Logger:
        """
        初始化日志配置
        """
        # 自定义日志格式
        format_str = (
            '<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | '
            '<cyan>{trace_id}</cyan> | '
            '<level>{level: <8}</level> | '
            '<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - '
            '<level>{message}</level>'
        )
        
        # JSON格式，用于发送到Logstash
        json_format = {
            "time": "{time:YYYY-MM-DD HH:mm:ss.SSS}",
            "trace_id": "{trace_id}",
            "level": "{level}",
            "name": "{name}",
            "function": "{function}",
            "line": "{line}",
            "message": "{message}",
            "app_name": "RuoYi-FastAPI",
            "environment": "${APP_ENV:-dev}"
        }
        
        _logger.remove()
        # 移除后重新添加sys.stderr, 目的: 控制台输出与文件日志内容和结构一致
        _logger.add(sys.stderr, filter=self.__filter, format=format_str, enqueue=True)
        
        # 添加文件输出
        _logger.add(
            self.log_path_error,
            filter=self.__filter,
            format=format_str,
            rotation='50MB',
            encoding='utf-8',
            enqueue=True,
            compression='zip',
        )
        
        # 添加Logstash输出（如果配置了LOGSTASH_HOST）
        logstash_host = os.environ.get('LOGSTASH_HOST')
        if logstash_host:
            try:
                import socket
                host, port = logstash_host.split(':')
                _logger.add(
                    f'tcp://{host}:{port}',
                    filter=self.__filter,
                    format=str(json_format),
                    enqueue=True,
                    level='INFO'
                )
            except Exception as e:
                print(f"Failed to connect to Logstash: {e}")

        return _logger


# 初始化日志处理器
log_initializer = LoggerInitializer()
logger = log_initializer.init_log()
