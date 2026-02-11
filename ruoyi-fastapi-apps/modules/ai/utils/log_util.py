from loguru import logger
import sys
from pathlib import Path

class LoggerInitializer:
    """日志初始化类 - 与backend保持一致的日志格式"""
    def __init__(self) -> None:
        self.log_dir = Path(__file__).parent.parent.parent.parent / "logs"
        self.log_dir.mkdir(exist_ok=True)
        
    @staticmethod
    def _filter(log: dict) -> dict:
        """自定义日志过滤器，添加trace_id支持"""
        # 这里可以添加trace_id支持，与backend保持一致
        return log

    def init_log(self) -> logger:
        """初始化日志配置"""
        # 自定义日志格式 - 与backend保持一致
        format_str = (
            '<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | ' \
            '<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | ' \
            '<level>{level: <8}</level> | ' \
            '<level>{message}</level>'
        )
        
        # 移除默认的日志处理器
        logger.remove()
        
        # 添加控制台日志
        logger.add(
            sys.stderr,
            filter=self._filter,
            format=format_str,
            enqueue=True,
            level="INFO"
        )
        
        # 添加普通日志文件
        logger.add(
            sink=str(self.log_dir / "ai_apps.log"),
            filter=self._filter,
            format=format_str,
            level="INFO",
            rotation="50 MB",
            encoding="utf-8",
            enqueue=True,
            compression="zip",
        )
        
        # 添加错误日志文件
        logger.add(
            sink=str(self.log_dir / "ai_apps_error.log"),
            filter=self._filter,
            format=format_str + "\n{exception}",
            level="ERROR",
            rotation="50 MB",
            encoding="utf-8",
            enqueue=True,
            compression="zip",
        )
        
        return logger

# 初始化日志处理器
log_initializer = LoggerInitializer()
logger = log_initializer.init_log()
