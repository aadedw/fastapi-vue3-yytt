import uuid
from datetime import datetime, timedelta
from typing import Annotated, Optional

import jwt
from fastapi import Depends, Request, Response, Query
from sqlalchemy.ext.asyncio import AsyncSession

from common.annotation.log_annotation import Log
from common.aspect.db_session import DBSessionDependency
from common.aspect.pre_auth import CurrentUserDependency
from common.enums import BusinessType, RedisInitKeyConfig
from common.apirouter import APIRouterPro
from common.vo import CrudResponseModel, DataResponseModel, DynamicResponseModel, ResponseBaseModel
from config.env import AppConfig, JwtConfig
from module_auth.entity.vo.login_vo import CaptchaCode, SmsCode, Token, UserLogin, UserRegister, RouterModel, LoginRequestModel
from module_auth.entity.vo.user_vo import CurrentUserModel, EditUserModel, UserInfoModel
from exceptions.exception import AuthException
from module_auth.service.login_service import CustomOAuth2PasswordRequestForm, LoginService, oauth2_scheme
from module_auth.service.sms_service import SmsService
from module_auth.service.user_service import UserService
from utils.camel_case_util import CamelCaseUtil
from utils.log_util import logger
from utils.response_util import ResponseUtil

login_controller = APIRouterPro(order_num=1, tags=['登录模块'])


@login_controller.post(
    '/login',
    summary='登录接口',
    description='用于用户登录',
    response_model=DynamicResponseModel[Token],
)
@Log(title='用户登录', business_type=BusinessType.OTHER, log_type='login')
async def login(
    request: Request,
    form_data: Annotated[CustomOAuth2PasswordRequestForm, Depends()],
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
) -> Response:
    # 直接使用表单数据调用登录服务，避免UserLogin模型的验证问题
    access_token, request_from_swagger, request_from_redoc = await LoginService.login_user(request, query_db, form_data)
    
    logger.info('登录成功')
    
    # 登录日志由Log装饰器统一处理，不需要在这里重复实现
    
    # 判断请求是否来自于api文档，如果是返回指定格式的结果，用于修复api文档认证成功后token显示undefined的bug
    if request_from_swagger or request_from_redoc:
        return {'access_token': access_token, 'token_type': 'Bearer'}
    return ResponseUtil.success(msg='登录成功', dict_content={'token': access_token})


@login_controller.post(
    '/login/json',
    summary='登录接口（JSON格式）',
    description='用于用户登录，接收JSON格式的请求',
    response_model=DynamicResponseModel[Token],
)
@Log(title='用户登录', business_type=BusinessType.OTHER, log_type='login')
async def login_json(
    request: Request,
    login_request: LoginRequestModel,
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
) -> Response:
    # 打印登录请求信息
    logger.info(f"LoginRequestModel: {login_request}")
    logger.info(f"LoginRequestModel.login_info: {login_request.login_info}")
    logger.info(f"LoginRequestModel.model_dump(): {login_request.model_dump()}")
    
    # 打印原始请求体
    try:
        import json
        body = await request.body()
        logger.info(f"原始请求体: {body.decode('utf-8')}")
    except Exception as e:
        logger.error(f"读取请求体失败: {e}")
    
    # 将LoginRequestModel转换为字典，调用登录服务
    access_token, request_from_swagger, request_from_redoc = await LoginService.login_user(request, query_db, login_request.model_dump())
    
    logger.info('登录成功')
    
    # 登录日志由Log装饰器统一处理，不需要在这里重复实现
    
    # 判断请求是否来自于api文档，如果是返回指定格式的结果，用于修复api文档认证成功后token显示undefined的bug
    if request_from_swagger or request_from_redoc:
        return {'access_token': access_token, 'token_type': 'Bearer'}
    return ResponseUtil.success(msg='登录成功', dict_content={'token': access_token})


@login_controller.get(
    '/getInfo',
    summary='获取用户信息接口',
    description='用于获取当前登录用户的信息',
    response_model=DynamicResponseModel[CurrentUserModel],
)
async def get_login_user_info(
    request: Request, current_user: Annotated[CurrentUserModel, Depends(CurrentUserDependency)]
) -> Response:
    logger.info('获取成功')

    return ResponseUtil.success(model_content=current_user)


@login_controller.get(
    '/getRouters',
    summary='获取用户路由接口',
    description='用于获取当前登录用户的路由信息',
    response_model=DataResponseModel[list[RouterModel]],
)
async def get_login_user_routers(
    request: Request,
    current_user: Annotated[CurrentUserModel, Depends(CurrentUserDependency)],
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
) -> Response:
    
    # 确保current_user.user不为None
    if current_user.user is None:
        logger.error('current_user.user为None')
        raise AuthException(data='', message='无法获取用户信息')
    
    # 直接从token中获取用户ID，避免依赖current_user.user.user_id
    from fastapi import Request
    from config.env import JwtConfig
    import jwt
    from exceptions.exception import AuthException
    
    # 获取token
    token = request.headers.get('Authorization')
    if not token:
        logger.error('无法获取token')
        raise AuthException(data='', message='无法获取token')
    
    # 统一处理Bearer前缀（带或不带空格）
    if token.startswith('Bearer'):
        token = token.split(' ', 1)[1] if ' ' in token else token[6:]
    
    # 解析token获取用户ID
    try:
        payload = jwt.decode(token, JwtConfig.jwt_secret, algorithms=[JwtConfig.jwt_algorithm])
        user_id: str = payload.get('user_id')
        if not user_id:
            logger.error('token中没有用户ID')
            raise AuthException(data='', message='无法获取用户ID')
        user_id = int(user_id)
    except Exception as e:
        logger.error(f'解析token失败：{e}')
        raise AuthException(data='', message='无法获取用户ID')
    user_routers = await LoginService.get_current_user_routers(user_id, query_db)
    return ResponseUtil.success(data=user_routers)


@login_controller.post(
    '/register',
    summary='注册接口',
    description='用于用户注册',
    response_model=DataResponseModel[CrudResponseModel],
)
async def register_user(
    request: Request,
    user_register: UserRegister,
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
) -> Response:
    user_register_result = await LoginService.register_user_services(request, query_db, user_register)
    logger.info(user_register_result.message)

    return ResponseUtil.success(data=user_register_result, msg=user_register_result.message)


@login_controller.post(
    '/logout',
    summary='退出登录接口',
    description='用于用户退出登录',
    response_model=ResponseBaseModel,
)
async def logout(request: Request, token: Annotated[Optional[str], Depends(oauth2_scheme)]) -> Response:
    if token:
        try:
            payload = jwt.decode(
                token, JwtConfig.jwt_secret, algorithms=[JwtConfig.jwt_algorithm], options={'verify_exp': False}
            )
            if AppConfig.app_same_time_login:
                token_id: str = payload.get('session_id')
            else:
                token_id: str = payload.get('user_id')
            await LoginService.logout_services(request, token_id)
            logger.info('退出成功')
        except Exception as e:
            logger.warning(f'退出登录时token处理异常: {e!s}')
    # 无论token是否有效，都返回成功，清除客户端token
    return ResponseUtil.success(msg='退出成功')


@login_controller.get(
    '/captchaImage',
    summary='获取图片验证码接口',
    description='用于获取图片验证码',
    response_model=DynamicResponseModel[CaptchaCode],
)
async def get_captcha_image(request: Request) -> Response:
    from module_auth.service.captcha_service import CaptchaService
    
    captcha_enabled = (
        await request.app.state.redis.get(f'{RedisInitKeyConfig.SYS_CONFIG.key}:sys.account.captchaEnabled') == 'true'
    )
    register_enabled = (
        await request.app.state.redis.get(f'{RedisInitKeyConfig.SYS_CONFIG.key}:sys.account.registerUser') == 'true'
    )
    session_id = str(uuid.uuid4())
    captcha_result = await CaptchaService.create_captcha_image_service()
    image = captcha_result[0]
    computed_result = captcha_result[1]
    await request.app.state.redis.set(
        f'{RedisInitKeyConfig.CAPTCHA_CODES.key}:{session_id}', computed_result, ex=timedelta(minutes=2)
    )
    logger.info(f'编号为{session_id}的会话获取图片验证码成功')

    return ResponseUtil.success(
        model_content=CaptchaCode(
            captchaEnabled=captcha_enabled, registerEnabled=register_enabled, img=image, uuid=session_id
        )
    )


@login_controller.post(
    '/sendSmsCode',
    summary='发送短信验证码接口',
    description='根据用户名发送短信验证码到用户绑定的手机号',
    response_model=DynamicResponseModel[SmsCode],
)
async def send_sms_code(
    request: Request,
    username: str,
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
) -> Response:
    from module_auth.dao.user_dao import UserDao

    logger.info(f'收到发送短信验证码请求，用户名：{username}')

    user_info = await UserDao.get_user_by_name(query_db, username)

    logger.info(f'查询用户结果：{user_info}')

    if not user_info:
        logger.warning(f'用户{username}不存在')
        return ResponseUtil.error(msg='用户不存在或未绑定手机号')

    logger.info(f'用户手机号：{user_info.phonenumber}')

    if not user_info.phonenumber:
        logger.warning(f'用户{username}未绑定手机号')
        return ResponseUtil.error(msg='用户不存在或未绑定手机号')

    phone_number = user_info.phonenumber

    # 生成6位数字验证码
    import random
    sms_code = ''.join([str(random.randint(0, 9)) for _ in range(6)])

    # 发送短信验证码
    str(uuid.uuid4())

    try:
        # 这里调用短信服务发送验证码（需要配置短信服务商）
        logger.info(f'开始发送短信验证码到：{phone_number}')
        await SmsService.send_sms_code(phone_number, sms_code)
        logger.info('短信验证码发送完成')

        # 将验证码存储到Redis中，使用手机号作为key，设置5分钟过期
        await request.app.state.redis.set(
            f'{RedisInitKeyConfig.SMS_CODE.key}:{phone_number}',
            sms_code,
            ex=timedelta(minutes=5)
        )

        logger.info(f'短信验证码发送成功：{phone_number}')

        return ResponseUtil.success(
            model_content=SmsCode(
                is_success=True,
                sms_code=sms_code,  # 开发环境下返回验证码，生产环境应该删除此字段
                session_id=phone_number,  # 使用手机号作为session_id
                message='短信验证码发送成功'
            ),
            msg='短信验证码发送成功'
        )
    except Exception as e:
        logger.error(f'短信验证码发送失败：{e}')
        return ResponseUtil.error(msg='短信验证码发送失败，请稍后重试')


@login_controller.post(
    '/verifyToken',
    summary='验证令牌接口',
    description='验证JWT令牌的有效性并返回用户信息',
    response_model=DynamicResponseModel[CurrentUserModel],
)
async def verify_token(
    request: Request,
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
    token: Optional[str] = None,
) -> Response:
    """
    验证令牌接口，供其他服务调用
    """
    try:
        # 从请求头获取token（优先级最高）
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer'):
            token = auth_header.split(' ', 1)[1] if ' ' in auth_header else auth_header[6:]
        # 如果请求头中没有token，再从表单数据获取
        if not token:
            form_data = await request.form()
            token = form_data.get('token')
        # 如果表单数据中没有token，再从JSON数据获取
        if not token:
            json_data = await request.json()
            token = json_data.get('token')
        
        if not token:
            raise AuthException(data='', message='用户未登录，请先完成登录')
            
        current_user = await LoginService.get_current_user(request, token, query_db)
        return ResponseUtil.success(model_content=current_user)
    except Exception as e:
        logger.warning(f'令牌验证失败: {e!s}')
        return ResponseUtil.error(msg=str(e))


@login_controller.post(
    '/getUserInfo',
    summary='获取用户信息接口',
    description='根据用户ID获取用户详细信息',
    response_model=DynamicResponseModel[CurrentUserModel],
)
async def get_user_info(
    request: Request,
    user_id: int,
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
) -> Response:
    """
    根据用户ID获取用户信息，供其他服务调用
    """
    try:
        from module_auth.dao.user_dao import UserDao
        
        query_user = await UserDao.get_user_by_id(query_db, user_id=user_id)
        if not query_user.get('user_basic_info'):
            return ResponseUtil.error(msg='用户不存在')
        
        # 构建用户信息响应
        role_id_list = [item.role_id for item in query_user.get('user_role_info')]
        if 1 in role_id_list:  # 超级管理员
            permissions = ['*:*:*']
        else:
            permissions = [row.perms for row in query_user.get('user_menu_info')]
        post_ids = ','.join([str(row.post_id) for row in query_user.get('user_post_info')])
        role_ids = ','.join([str(row.role_id) for row in query_user.get('user_role_info')])
        roles = [row.role_key for row in query_user.get('user_role_info')]
        
        current_user = CurrentUserModel(
            permissions=permissions,
            roles=roles,
            user=UserInfoModel(
                **CamelCaseUtil.transform_result(query_user.get('user_basic_info')),
                postIds=post_ids,
                roleIds=role_ids,
                dept=CamelCaseUtil.transform_result(query_user.get('user_dept_info')),
                role=CamelCaseUtil.transform_result(query_user.get('user_role_info')),
            ),
            isDefaultModifyPwd=False,
            isPasswordExpired=False,
        )
        
        return ResponseUtil.success(model_content=current_user)
    except Exception as e:
        logger.error(f'获取用户信息失败: {e!s}')
        return ResponseUtil.error(msg=str(e))


@login_controller.post(
    '/checkPermission',
    summary='检查用户权限接口',
    description='检查用户是否拥有指定的细粒度权限',
)
async def check_permission(
    request: Request,
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
    user_id: int = Query(...),
    permission: str = Query(...),
) -> Response:
    """
    检查用户是否拥有指定的细粒度权限，供其他服务调用
    """
    try:
        has_permission = await LoginService.check_user_permission(
            query_db, user_id, permission
        )
        return ResponseUtil.success(data={'hasPermission': has_permission})
    except Exception as e:
        logger.error(f'权限检查失败: {e!s}')
        return ResponseUtil.error(msg=str(e))