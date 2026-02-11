"""
定时任务监控控制器
暴露定时任务监控的HTTP接口
"""
from fastapi import Request, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from common.router import APIRouterPro
from module_monitor.service.job_service import JobService
from module_monitor.service.job_log_service import JobLogService
from module_monitor.entity.vo.job_vo import (
    DeleteJobModel, DeleteJobLogModel, JobLogModel, 
    JobLogPageQueryModel, JobModel, JobPageQueryModel
)
from utils.response_util import ResponseUtil
from utils.log_util import logger
from config.database import get_db


router = APIRouterPro(
    prefix="/monitor/job",
    tags=["定时任务监控"],
    order_num=3,
)


# 定时任务控制器
@router.get(
    "/list",
    summary="获取定时任务列表",
    description="获取定时任务列表信息",
)
async def get_monitor_job_list(
    request: Request,
    job_page_query: JobPageQueryModel = Query(...),
    query_db: AsyncSession = Depends(get_db),
):
    """
    获取定时任务列表
    """
    try:
        job_list_result = await JobService.get_job_list_services(query_db, job_page_query, is_page=True)
        return ResponseUtil.success(data=job_list_result, msg="获取定时任务列表成功")
    except Exception as e:
        logger.error(f"获取定时任务列表失败: {e}")
        return ResponseUtil.failure(msg="获取定时任务列表失败")


# 定时任务日志控制器
@router.get(
    "/log/list",
    summary="获取定时任务日志列表",
    description="获取定时任务日志列表信息",
)
async def get_monitor_job_log_list(
    request: Request,
    job_log_page_query: JobLogPageQueryModel = Query(...),
    query_db: AsyncSession = Depends(get_db),
):
    """
    获取定时任务日志列表
    """
    try:
        job_log_list_result = await JobLogService.get_job_log_list_services(query_db, job_log_page_query, is_page=True)
        return ResponseUtil.success(data=job_log_list_result, msg="获取定时任务日志列表成功")
    except Exception as e:
        logger.error(f"获取定时任务日志列表失败: {e}")
        return ResponseUtil.failure(msg="获取定时任务日志列表失败")


@router.delete(
    "/log/clean",
    summary="清空定时任务日志",
    description="清空所有定时任务日志",
)
async def clear_monitor_job_log(request: Request, query_db: AsyncSession = Depends(get_db)):
    """
    清空定时任务日志
    """
    try:
        result = await JobLogService.clear_job_log_services(query_db)
        return ResponseUtil.success(msg=result.message)
    except Exception as e:
        logger.error(f"清空定时任务日志失败: {e}")
        return ResponseUtil.failure(msg="清空定时任务日志失败")


@router.delete(
    "/log/{job_log_ids}",
    summary="删除定时任务日志",
    description="删除指定的定时任务日志",
)
async def delete_monitor_job_log(request: Request, job_log_ids: str, query_db: AsyncSession = Depends(get_db)):
    """
    删除定时任务日志
    """
    try:
        delete_job_log_model = DeleteJobLogModel(job_log_ids=job_log_ids)
        result = await JobLogService.delete_job_log_services(query_db, delete_job_log_model)
        return ResponseUtil.success(msg=result.message)
    except Exception as e:
        logger.error(f"删除定时任务日志失败: {e}")
        return ResponseUtil.failure(msg="删除定时任务日志失败")
