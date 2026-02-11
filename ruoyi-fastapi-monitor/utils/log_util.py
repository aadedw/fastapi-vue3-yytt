"""
日志工具类
提供统一的日志记录功能
"""
import os
import sys
import logging
import json
from typing import Optional
from loguru import logger as _logger


class LogUtil:
    """
    日志工具类，基于loguru封装
    """
    
    def __init__(self,
                 log_path: str = './logs',
                 log_level: str = 'INFO',
                 logstash_host: Optional[str] = None,
                 logstash_port: int = 5000):
        """
        初始化日志工具类
        """
        self.log_path = log_path
        self.log_level = log_level
        self.logstash_host = logstash_host
        self.logstash_port = logstash_port
        
        # 确保日志目录存在
        os.makedirs(self.log_path, exist_ok=True)
        
        # 配置日志路径
        self.log_path_error = os.path.join(self.log_path, 'error.log')
        self.log_path_info = os.path.join(self.log_path, 'info.log')

    @staticmethod
    def __filter(log: dict) -> dict:
        """
        自定义日志过滤器, 添加trace_id
        """
        # 这里可以添加trace_id支持
        return log

    def init_log(self) -> logging.Logger:
        """
        初始化日志配置
        """
        # 自定义日志格式
        format_str = (
            '<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | '  
            '<level>{level: <8}</level> | '  
            '<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - '  
            '<level>{message}</level>'
        )
        
        # JSON格式，用于发送到Logstash
        json_format = {
            "time": "{time:YYYY-MM-DD HH:mm:ss.SSS}",
            "level": "{level}",
            "name": "{name}",
            "function": "{function}",
            "line": "{line}",
            "message": "{message}",
            "app_name": "ruoyi-fastapi-monitor",
            "environment": os.environ.get('APP_ENV', 'dev')
        }
        
        _logger.remove()
        # 移除后重新添加sys.stderr, 目的: 控制台输出与文件日志内容和结构一致
        _logger.add(sys.stderr, filter=self.__filter, format=format_str, enqueue=True)
        
        # 添加文件输出
        _logger.add(
            self.log_path_error,
            filter=self.__filter,
            format=format_str,
            level='ERROR',
            rotation='50MB',
            encoding='utf-8',
            enqueue=True,
            compression='zip',
        )
        
        _logger.add(
            self.log_path_info,
            filter=self.__filter,
            format=format_str,
            level='INFO',
            rotation='50MB',
            encoding='utf-8',
            enqueue=True,
            compression='zip',
        )
        
        # 添加Logstash输出（如果配置了LOGSTASH_HOST）
        if self.logstash_host:
            try:
                from loguru_logstash import LogstashHandler
                import gzip
                import io
                
                def gzip_serializer(record):
                    # 序列化日志数据
                    json_data = json.dumps(record, default=str).encode('utf-8')
                    # 压缩日志数据
                    compressed_data = io.BytesIO()
                    with gzip.GzipFile(fileobj=compressed_data, mode='w', compresslevel=6) as f:
                        f.write(json_data)
                    return compressed_data.getvalue()
                
                _logger.add(
                    LogstashHandler(
                        host=self.logstash_host,
                        port=self.logstash_port,
                        version=1,
                        json_serializer=lambda record: json_format,
                        message_serializer=gzip_serializer,  # 使用压缩序列化器
                        batching=True,  # 启用批量传输
                        batch_size=100,  # 批量大小
                        batch_timeout=5  # 批量超时时间（秒）
                    ),
                    filter=self.__filter,
                    format=lambda record: "{message}",
                    level='INFO',
                    enqueue=True
                )
                _logger.info(f"Logstash输出已配置: {self.logstash_host}:{self.logstash_port}")
            except ImportError:
                _logger.warning("loguru_logstash模块未安装，无法配置Logstash输出")
            except Exception as e:
                _logger.error(f"配置Logstash输出失败: {e}")
        
        return _logger


# 创建全局日志工具实例
log_util = LogUtil()
# 初始化日志配置
logger = log_util.init_log()
