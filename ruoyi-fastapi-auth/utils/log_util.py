import os
import sys
from datetime import datetime

from loguru import logger

# 创建logs目录
if not os.path.exists('logs'):
    os.mkdir('logs')

# 设置日志格式
log_format = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"

# 移除默认的控制台日志
logger.remove()

# 添加控制台日志
logger.add(
    sink=sys.stdout,
    format=log_format,
    level="DEBUG"
)

# 添加文件日志
logger.add(
    sink=f"logs/auth_{datetime.now().strftime('%Y-%m-%d')}.log",
    format=log_format,
    level="DEBUG",
    rotation="00:00",
    retention="7 days"
)