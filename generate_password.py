import sys
import os

# 添加项目路径到sys.path
sys.path.append('/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-auth')

from utils.pwd_util import PwdUtil

# 生成123456的哈希值
password_hash = PwdUtil.get_password_hash('123456')
print(f'Password hash for "123456": {password_hash}')