from enum import Enum
from typing import Optional


class BusinessType(str, Enum):
    """
    业务类型枚举
    """
    OTHER = 'other'  # 其他
    INSERT = 'insert'  # 新增
    UPDATE = 'update'  # 修改
    DELETE = 'delete'  # 删除
    GRANT = 'grant'  # 授权
    EXPORT = 'export'  # 导出
    IMPORT = 'import'  # 导入
    FORCE = 'force'  # 强退
    GEN_CODE = 'gen_code'  # 生成代码
    CLEAN = 'clean'  # 清理数据
    
    def __str__(self) -> str:
        return self.value


class RedisInitKeyConfig:
    """
    Redis初始化键配置
    """
    
    def __init__(self, key: str, description: str, need_schedule: bool = False, schedule_time: Optional[str] = None):
        self.key = key
        self.description = description
        self.need_schedule = need_schedule
        self.schedule_time = schedule_time


class RedisInitKeyConfigFactory:
    """
    Redis初始化键配置工厂
    """
    
    ACCESS_TOKEN = RedisInitKeyConfig(
        key='access_token',
        description='访问令牌'
    )
    
    SMS_CODE = RedisInitKeyConfig(
        key='sms_code',
        description='短信验证码'
    )
    
    SYS_CONFIG = RedisInitKeyConfig(
        key='sys_config',
        description='系统配置'
    )
    
    SYS_DICT = RedisInitKeyConfig(
        key='sys_dict',
        description='系统字典'
    )
    
    ACCOUNT_LOCK = RedisInitKeyConfig(
        key='account_lock',
        description='账户锁定'
    )
    
    PASSWORD_ERROR_COUNT = RedisInitKeyConfig(
        key='password_error_count',
        description='密码错误次数'
    )
    
    CAPTCHA_CODES = RedisInitKeyConfig(
        key='captcha_codes',
        description='验证码'
    )


# 为了保持兼容性，直接将RedisInitKeyConfigFactory的属性赋值给RedisInitKeyConfig
for attr_name in dir(RedisInitKeyConfigFactory):
    if not attr_name.startswith('_'):
        attr_value = getattr(RedisInitKeyConfigFactory, attr_name)
        setattr(RedisInitKeyConfig, attr_name, attr_value)