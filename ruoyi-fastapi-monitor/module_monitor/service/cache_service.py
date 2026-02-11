from fastapi import Request

from common.enums import RedisInitKeyConfig
from common.vo import CrudResponseModel
from extensions.redis_client import redis_client
from module_monitor.entity.vo.cache_vo import CacheInfoModel, CacheMonitorModel


class CacheService:
    """
    缓存监控模块服务层
    """

    @classmethod
    async def get_cache_monitor_statistical_info_services(cls, request: Request) -> dict:
        """
        获取缓存监控信息service

        :param request: Request对象
        :return: 缓存监控信息
        """
        redis = await redis_client.get_client()
        info = await redis.info()
        db_size = await redis.dbsize()
        command_stats_dict = await redis.info('commandstats')
        command_stats = [
            {'name': key.split('_')[1], 'value': str(value.get('calls'))} for key, value in command_stats_dict.items()
        ]
        result = CacheMonitorModel(command_stats=command_stats, db_size=db_size, info=info)

        return result.model_dump()

    @classmethod
    async def get_cache_monitor_cache_name_services(cls) -> list[dict]:
        """
        获取缓存名称列表信息service

        :return: 缓存名称列表信息
        """
        name_list = [
            CacheInfoModel(
                cache_key='',
                cache_name=key_config.value.get('key'),
                cache_value='',
                remark=key_config.value.get('remark'),
            ).model_dump()
            for key_config in RedisInitKeyConfig
        ]

        return name_list

    @classmethod
    async def get_cache_monitor_cache_key_services(cls, request: Request, cache_name: str) -> list[str]:
        """
        获取缓存键名列表信息service

        :param request: Request对象
        :param cache_name: 缓存名称
        :return: 缓存键名列表信息
        """
        redis = await redis_client.get_client()
        cache_keys: list[str] = await redis.keys(f'{cache_name}*')
        cache_key_list = [key.split(':', 1)[1] for key in cache_keys if key.startswith(f'{cache_name}:')]

        return cache_key_list

    @classmethod
    async def get_cache_monitor_cache_value_services(
        cls, request: Request, cache_name: str, cache_key: str
    ) -> dict:
        """
        获取缓存内容信息service

        :param request: Request对象
        :param cache_name: 缓存名称
        :param cache_key: 缓存键名
        :return: 缓存内容信息
        """
        redis = await redis_client.get_client()
        cache_value = await redis.get(f'{cache_name}:{cache_key}')

        return CacheInfoModel(cache_key=cache_key, cache_name=cache_name, cache_value=cache_value, remark='').model_dump()

    @classmethod
    async def clear_cache_monitor_cache_name_services(cls, request: Request, cache_name: str) -> CrudResponseModel:
        """
        清除缓存名称对应所有键值service

        :param request: Request对象
        :param cache_name: 缓存名称
        :return: 操作缓存响应信息
        """
        redis = await redis_client.get_client()
        cache_keys = await redis.keys(f'{cache_name}*')
        if cache_keys:
            await redis.delete(*cache_keys)

        return CrudResponseModel(is_success=True, message=f'{cache_name}对应键值清除成功')

    @classmethod
    async def clear_cache_monitor_cache_key_services(cls, request: Request, cache_key: str) -> CrudResponseModel:
        """
        清除指定缓存键值service

        :param request: Request对象
        :param cache_key: 缓存键名
        :return: 操作缓存响应信息
        """
        redis = await redis_client.get_client()
        cache_keys = await redis.keys(f'*{cache_key}*')
        if cache_keys:
            await redis.delete(*cache_keys)

        return CrudResponseModel(is_success=True, message=f'{cache_key}键值清除成功')
