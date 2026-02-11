"""自定义异常类 - 与backend保持一致的异常体系"""

from typing import Optional


class BaseCustomException(Exception):
    """自定义异常基类"""

    def __init__(self, message: str = '', data: Optional[dict] = None):
        self.message = message
        self.data = data
        super().__init__(self.message)


class AuthException(BaseCustomException):
    """认证异常"""
    pass


class LoginException(BaseCustomException):
    """登录异常"""
    pass


class ModelValidatorException(BaseCustomException):
    """模型验证异常"""
    pass


class PermissionException(BaseCustomException):
    """权限异常"""
    pass


class ServiceException(BaseCustomException):
    """服务异常"""
    pass


class ServiceWarning(BaseCustomException):
    """服务警告"""
    pass
