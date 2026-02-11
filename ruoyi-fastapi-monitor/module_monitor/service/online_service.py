from typing import Any

import jwt
from fastapi import Request

from common.enums import RedisInitKeyConfig
from common.vo import CrudResponseModel
from exceptions.exception import ServiceException
from extensions.redis_client import redis_client
from module_monitor.entity.vo.online_vo import DeleteOnlineModel, OnlineQueryModel
from shared.config import app_config, jwt_config
from utils.common_util import CamelCaseUtil
from utils.log_util import logger

class OnlineService:
    """
    在线用户管理模块服务层
    """

    @classmethod
    async def get_online_list_services(cls, request: Request, query_object: OnlineQueryModel) -> list[dict[str, Any]]:
        """
        获取在线用户表信息service

        :param request: Request对象
        :param query_object: 查询参数对象
        :return: 在线用户列表信息
        """
        try:
            
            redis = await redis_client.get_client()
            logger.info("Redis连接成功")
            
            access_token_keys = await redis.keys(f'{RedisInitKeyConfig.ACCESS_TOKEN.key}*')
            logger.info(f"access_token_keys: {access_token_keys}")
            if not access_token_keys:
                access_token_keys = []
            access_token_values_list = [await redis.get(key) for key in access_token_keys]
            logger.info(f"access_token_values_list: {access_token_values_list}")
            # 过滤掉 None 值
            access_token_values_list = [item for item in access_token_values_list if item]
            logger.info(f"Filtered access_token_values_list: {access_token_values_list}")
            online_info_list = []
            for item in access_token_values_list:
                logger.info(f"Processing token: {item}")
                payload = jwt.decode(item, jwt_config.jwt_secret, algorithms=[jwt_config.jwt_algorithm])
                login_info = payload.get('login_info') or {}
                online_dict = {
                    'token_id': payload.get('session_id') if app_config.app_same_time_login else payload.get('user_id'),
                    'user_name': payload.get('user_name'),
                    'dept_name': payload.get('dept_name'),
                    'ipaddr': login_info.get('ipaddr'),
                    'login_location': login_info.get('loginLocation'),
                    'browser': login_info.get('browser'),
                    'os': login_info.get('os'),
                    'login_time': login_info.get('loginTime'),
                }
                logger.info(f"在线日志信息：{online_dict}")
                if query_object.user_name == payload.get('user_name'):
                    online_info_list = [online_dict]
                    break
                elif not query_object.user_name and query_object.ipaddr:
                    if query_object.ipaddr == login_info.get('ipaddr'):
                        online_info_list = [online_dict]
                        break
                elif query_object.user_name and query_object.ipaddr:
                    if query_object.user_name == payload.get('user_name') and query_object.ipaddr == login_info.get('ipaddr'):
                        online_info_list = [online_dict]
                        break
                else:
                    online_info_list.append(online_dict)

            return online_info_list
        except Exception as e:
            logger.error(f"获取在线用户列表失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return []

    @classmethod
    async def delete_online_services(cls, request: Request, page_object: DeleteOnlineModel) -> CrudResponseModel:
        """
        强退在线用户信息service

        :param request: Request对象
        :param page_object: 强退在线用户对象
        :return: 强退在线用户校验结果
        """
        if page_object.token_ids:
            redis = await redis_client.get_client()
            token_id_list = page_object.token_ids.split(',')
            for token_id in token_id_list:
                await redis.delete(f'{RedisInitKeyConfig.ACCESS_TOKEN.key}:{token_id}')
            return CrudResponseModel(is_success=True, message='强退成功')
        raise ServiceException(message='传入session_id为空')
