"""
缓存监控控制器
暴露缓存监控的HTTP接口
"""
from fastapi import Request, Path
from common.router import APIRouterPro
from module_monitor.service.cache_service import CacheService
from module_monitor.entity.vo.cache_vo import CacheInfoModel, CacheMonitorModel
from utils.response_util import ResponseUtil
from utils.log_util import logger


router = APIRouterPro(
    prefix="/monitor/cache",
    tags=["缓存监控"],
    order_num=4,
)


@router.get(
    "",
    summary="获取缓存监控信息",
    description="获取缓存监控信息",
)
async def get_monitor_cache_info(request: Request):
    """
    获取缓存监控信息
    """
    try:
        cache_info_query_result = await CacheService.get_cache_monitor_statistical_info_services(request)
        return ResponseUtil.success(data=cache_info_query_result, msg="获取缓存监控信息成功")
    except Exception as e:
        logger.error(f"获取缓存监控信息失败: {e}")
        return ResponseUtil.failure(msg="获取缓存监控信息失败")


@router.get(
    "/getNames",
    summary="获取缓存名称列表",
    description="获取缓存名称列表",
)
async def get_monitor_cache_name(request: Request):
    """
    获取缓存名称列表
    """
    try:
        cache_name_list_result = await CacheService.get_cache_monitor_cache_name_services()
        return ResponseUtil.success(data=cache_name_list_result, msg="获取缓存名称列表成功")
    except Exception as e:
        logger.error(f"获取缓存名称列表失败: {e}")
        return ResponseUtil.failure(msg="获取缓存名称列表失败")


@router.get(
    "/getKeys/{cache_name}",
    summary="获取缓存键列表",
    description="获取指定缓存名称下的所有缓存键列表",
)
async def get_monitor_cache_key(request: Request, cache_name: str = Path(..., description="缓存名称")):
    """
    获取缓存键列表
    """
    try:
        cache_key_list_result = await CacheService.get_cache_monitor_cache_key_services(request, cache_name)
        return ResponseUtil.success(data=cache_key_list_result, msg="获取缓存键列表成功")
    except Exception as e:
        logger.error(f"获取缓存键列表失败: {e}")
        return ResponseUtil.failure(msg="获取缓存键列表失败")


@router.get(
    "/getValue/{cache_name}/{cache_key}",
    summary="获取缓存值",
    description="获取指定缓存名称和键的缓存值",
)
async def get_monitor_cache_value(request: Request, 
                               cache_name: str = Path(..., description="缓存名称"),
                               cache_key: str = Path(..., description="缓存键名")):
    """
    获取缓存值
    """
    try:
        cache_value_list_result = await CacheService.get_cache_monitor_cache_value_services(request, cache_name, cache_key)
        return ResponseUtil.success(data=cache_value_list_result, msg="获取缓存值成功")
    except Exception as e:
        logger.error(f"获取缓存值失败: {e}")
        return ResponseUtil.failure(msg="获取缓存值失败")


@router.delete(
    "/clearCacheName/{cache_name}",
    summary="清除缓存名称",
    description="清除指定缓存名称下的所有缓存键值对",
)
async def clear_monitor_cache_name(request: Request, cache_name: str = Path(..., description="缓存名称")):
    """
    清除缓存名称
    """
    try:
        clear_cache_name_result = await CacheService.clear_cache_monitor_cache_name_services(request, cache_name)
        return ResponseUtil.success(msg=clear_cache_name_result.message)
    except Exception as e:
        logger.error(f"清除缓存名称失败: {e}")
        return ResponseUtil.failure(msg="清除缓存名称失败")


@router.delete(
    "/clearCacheKey/{cache_key}",
    summary="清除缓存键",
    description="清除包含指定键名的所有缓存键值对",
)
async def clear_monitor_cache_key(request: Request, cache_key: str = Path(..., description="缓存键名")):
    """
    清除缓存键
    """
    try:
        clear_cache_key_result = await CacheService.clear_cache_monitor_cache_key_services(request, cache_key)
        return ResponseUtil.success(msg=clear_cache_key_result.message)
    except Exception as e:
        logger.error(f"清除缓存键失败: {e}")
        return ResponseUtil.failure(msg="清除缓存键失败")
