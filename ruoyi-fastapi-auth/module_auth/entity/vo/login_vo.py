import re
from typing import Optional, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel

from exceptions.exception import ModelValidatorException


class UserLogin(BaseModel):
    # 移除alias_generator配置，使用下划线格式的字段名

    user_name: str = Field(description='用户名称')
    password: str = Field(description='用户密码')
    code: Optional[str] = Field(default=None, description='验证码')
    uuid: Optional[str] = Field(default=None, description='会话编号')
    login_info: Optional[dict] = Field(default=None, description='登录信息，前端无需传递')
    captcha_enabled: Optional[bool] = Field(default=None, description='是否启用验证码，前端无需传递')

    # 新增短信验证相关字段
    verification_method: Optional[str] = Field(default=None, description='验证方式：captcha-图片验证码，sms-短信验证码')
    phone_number: Optional[str] = Field(default=None, description='手机号码')
    sms_code: Optional[str] = Field(default=None, description='短信验证码')


class LoginRequestModel(BaseModel):
    """登录请求模型，用于接收JSON格式的登录请求"""
    username: str = Field(description='用户名称')
    password: str = Field(description='用户密码')
    code: Optional[str] = Field(default=None, description='验证码')
    uuid: Optional[str] = Field(default=None, description='会话编号')
    login_info: Optional[dict] = Field(default=None, description='登录信息')
    verification_method: Optional[str] = Field(default=None, description='验证方式：captcha-图片验证码，sms-短信验证码')
    phone_number: Optional[str] = Field(default=None, description='手机号码')
    sms_code: Optional[str] = Field(default=None, description='短信验证码')
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "admin",
                "password": "123456",
                "code": "1234",
                "uuid": "uuid",
                "login_info": {
                    "browser": "Mozilla/5.0...",
                    "os": "Linux",
                    "loginTime": "2026-01-26T10:00:00.000Z"
                },
                "verification_method": "captcha"
            }
        }


class UserRegister(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel)

    username: str = Field(description='用户名称')
    password: str = Field(description='用户密码')
    confirm_password: str = Field(description='用户二次确认密码')
    code: Optional[str] = Field(default=None, description='验证码')
    uuid: Optional[str] = Field(default=None, description='会话编号')

    @model_validator(mode='after')
    def check_password(self) -> 'UserRegister':
        pattern = r"""^[^<>'"|\\]+$"""
        if self.password is None or re.match(pattern, self.password):
            return self
        raise ModelValidatorException(message='密码不能包含非法字符：< > " \' \\ |')


class Token(BaseModel):
    access_token: str = Field(description='token信息')
    token_type: str = Field(description='token类型')


class CaptchaCode(BaseModel):
    captcha_enabled: Optional[bool] = Field(default=None, description='是否启用验证码')
    register_enabled: Optional[bool] = Field(default=None, description='是否启用注册')
    img: str = Field(description='验证码图片')
    uuid: str = Field(description='会话编号')


class SmsCode(BaseModel):
    is_success: Optional[bool] = Field(default=None, description='操作是否成功')
    sms_code: str = Field(description='短信验证码')
    session_id: str = Field(description='会话编号')
    message: Optional[str] = Field(default=None, description='响应信息')


class MetaModel(BaseModel):
    title: Optional[str] = Field(default=None, description='菜单标题')
    icon: Optional[str] = Field(default=None, description='菜单图标')
    no_cache: Optional[bool] = Field(default=None, description='是否缓存')
    link: Optional[str] = Field(default=None, description='菜单链接')

    model_config = ConfigDict(alias_generator=to_camel)


class MenuTreeModel(BaseModel):
    menu_id: Optional[int] = Field(default=None, description='菜单ID')
    parent_id: Optional[int] = Field(default=None, description='父菜单ID')
    menu_name: Optional[str] = Field(default=None, description='菜单名称')
    menu_type: Optional[str] = Field(default=None, description='菜单类型')
    visible: Optional[str] = Field(default=None, description='显示状态')
    is_cache: Optional[int] = Field(default=None, description='是否缓存')
    icon: Optional[str] = Field(default=None, description='菜单图标')
    path: Optional[str] = Field(default=None, description='路由地址')
    component: Optional[str] = Field(default=None, description='组件路径')
    query: Optional[str] = Field(default=None, description='路由参数')
    order_num: Optional[int] = Field(default=None, description='排序')
    route_name: Optional[str] = Field(default=None, description='路由名称')
    is_frame: Optional[int] = Field(default=None, description='是否为外链')
    children: Optional[list['MenuTreeModel']] = Field(default=None, description='子菜单')

    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel)


class RouterModel(BaseModel):
    hidden: Optional[bool] = Field(default=None, description='是否隐藏')
    name: Optional[str] = Field(default=None, description='路由名称')
    path: Optional[str] = Field(default=None, description='路由路径')
    component: Optional[str] = Field(default=None, description='组件路径')
    query: Optional[str] = Field(default=None, description='路由参数')
    meta: Optional[MetaModel] = Field(default=None, description='路由元信息')
    always_show: Optional[bool] = Field(default=None, description='是否总是显示')
    redirect: Optional[str] = Field(default=None, description='重定向路径')
    children: Optional[list['RouterModel']] = Field(default=None, description='子路由')

    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel)