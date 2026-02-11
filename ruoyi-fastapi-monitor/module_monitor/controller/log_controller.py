"""
日志监控控制器
暴露日志查询的HTTP接口
"""
from typing import List, Optional, Dict
from fastapi import Depends, HTTPException, Response
from common.router import APIRouterPro
from module_monitor.service.log_service import LogService
from module_monitor.entity.vo.log_vo import (
    LogQueryParams, LogQueryResult, LogStats, LogLevelCount
)
from utils.response_util import ResponseUtil
from utils.log_util import logger
from shared.config import es_config
from config.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession


router = APIRouterPro(
    prefix="/monitor/log",
    tags=["日志监控"],
    order_num=2,
)


@router.post(
    "/search",
    summary="搜索日志",
    description="根据条件搜索日志，可以按级别、分类、关键字等过滤",
    response_model=LogQueryResult
)
async def search_logs(params: LogQueryParams):
    """
    搜索日志
    """
    try:
        result = await LogService.search_logs(params)
        return ResponseUtil.success(data=result.model_dump(), msg="搜索日志成功")
    except Exception as e:
        logger.error(f"搜索日志失败: {e}")
        return ResponseUtil.failure(msg="搜索日志失败")


@router.get(
    "/stats",
    summary="获取日志统计信息",
    description="获取日志的统计信息，包括按级别、分类、应用的统计",
    response_model=LogStats
)
async def get_log_stats(
    start_time: Optional[str] = None,
    end_time: Optional[str] = None
):
    """
    获取日志统计信息
    """
    try:
        from datetime import datetime, timedelta
        
        # 解析时间参数
        if start_time:
            start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        else:
            # 默认最近7天
            start_dt = datetime.now() - timedelta(days=7)
        
        if end_time:
            end_dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
        else:
            end_dt = datetime.now()
        
        # 验证时间范围
        if start_dt > end_dt:
            return ResponseUtil.bad_request(msg="开始时间不能晚于结束时间")
        
        result = await LogService.get_log_stats(start_dt, end_dt)
        return ResponseUtil.success(data=result.model_dump(), msg="获取日志统计信息成功")
    except ValueError as e:
        logger.error(f"时间参数解析失败: {e}")
        return ResponseUtil.bad_request(msg="时间参数格式错误，正确格式: YYYY-MM-DD HH:MM:SS")
    except Exception as e:
        logger.error(f"获取日志统计信息失败: {e}")
        return ResponseUtil.failure(msg="获取日志统计信息失败")


@router.get(
    "/level-stats",
    summary="获取日志级别统计",
    description="获取日志按级别统计的信息，包括数量和占比",
    response_model=List[LogLevelCount]
)
async def get_log_level_stats(
    start_time: Optional[str] = None,
    end_time: Optional[str] = None
):
    """
    获取日志级别统计
    """
    try:
        from datetime import datetime, timedelta
        
        # 解析时间参数
        if start_time:
            start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
        else:
            # 默认最近7天
            start_dt = datetime.now() - timedelta(days=7)
        
        if end_time:
            end_dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
        else:
            end_dt = datetime.now()
        
        # 验证时间范围
        if start_dt > end_dt:
            return ResponseUtil.bad_request(msg="开始时间不能晚于结束时间")
        
        result = await LogService.get_log_level_stats(start_dt, end_dt)
        return ResponseUtil.success(data=result, msg="获取日志级别统计成功")
    except ValueError as e:
        logger.error(f"时间参数解析失败: {e}")
        return ResponseUtil.bad_request(msg="时间参数格式错误，正确格式: YYYY-MM-DD HH:MM:SS")
    except Exception as e:
        logger.error(f"获取日志级别统计失败: {e}")
        return ResponseUtil.failure(msg="获取日志级别统计失败")


@router.get(
    "/indices",
    summary="获取日志索引列表",
    description="获取所有日志索引的列表",
)
async def get_log_indices():
    """
    获取日志索引列表
    """
    try:
        from datetime import datetime, timedelta
        from extensions.es_client import es_client
        
        # 获取最近30天的索引列表
        end_dt = datetime.now()
        start_dt = end_dt - timedelta(days=30)
        indices = await LogService.get_indices_by_date_range(start_dt, end_dt)
        
        # 检查索引是否存在
        existing_indices = await es_client.get_indices(f"{es_config.index_prefix}*")
        
        # 过滤出存在的索引
        available_indices = [index for index in indices if index in existing_indices]
        
        return ResponseUtil.success(data=available_indices, msg="获取日志索引列表成功")
    except Exception as e:
        logger.error(f"获取日志索引列表失败: {e}")
        return ResponseUtil.failure(msg="获取日志索引列表失败")


@router.post(
    "/export",
    summary="导出日志",
    description="根据条件导出日志，可以选择JSON或CSV格式",
)
async def export_logs(params: LogQueryParams, format: Optional[str] = "json"):
    """
    导出日志
    """
    try:
        # 调用日志服务导出日志
        export_result = await LogService.export_logs(params, format)
        
        # 返回文件下载响应
        return Response(
            content=export_result["content"],
            media_type="application/json" if format == "json" else "text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={export_result['filename']}",
                "Content-Type": "application/json" if format == "json" else "text/csv",
            }
        )
    except Exception as e:
        logger.error(f"导出日志失败: {e}")
        return ResponseUtil.failure(msg="导出日志失败")


@router.post(
    "",
    summary="接收日志",
    description="接收来自其他微服务的日志并存储"
)
async def receive_log(log_data: dict):
    """
    接收日志
    """
    try:
        # 调用日志服务存储日志
        await LogService.save_log(log_data)
        return ResponseUtil.success(msg="日志接收成功")
    except Exception as e:
        logger.error(f"接收日志失败: {e}")
        return ResponseUtil.failure(msg="接收日志失败")


@router.post(
    "/login",
    summary="记录登录日志",
    description="接收来自其他微服务的登录日志并存储到sys_logininfor表"
)
async def receive_login_log(
    login_log: dict,
    query_db: AsyncSession = Depends(get_db)
):
    """
    记录登录日志
    """
    try:
        from module_monitor.service.logininfor_service import LogininforService
        
        # 调用登录日志服务存储日志
        await LogininforService.add_logininfor_service(
            query_db=query_db,
            user_name=login_log.get('userName', ''),
            ipaddr=login_log.get('ipaddr', ''),
            login_location=login_log.get('loginLocation', ''),
            browser=login_log.get('browser', ''),
            os=login_log.get('os', ''),
            status=login_log.get('status', '0'),
            msg=login_log.get('msg', '')
        )
        return ResponseUtil.success(msg="登录日志记录成功")
    except Exception as e:
        logger.error(f"记录登录日志失败: {e}")
        return ResponseUtil.failure(msg="登录日志记录失败")
