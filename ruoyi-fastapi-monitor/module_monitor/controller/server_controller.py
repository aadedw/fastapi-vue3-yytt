"""
服务器监控控制器
暴露服务器监控的HTTP接口
"""
from fastapi import Depends, HTTPException
from common.router import APIRouterPro
from module_monitor.service.server_service import ServerService
from module_monitor.entity.vo.server_vo import (
    ServerMonitorModel, ServiceMonitorModel
)
from utils.response_util import ResponseUtil
from utils.log_util import logger


router = APIRouterPro(
    prefix="/monitor/server",
    tags=["服务器监控"],
    order_num=1,
)


@router.get(
    "/",
    summary="获取服务器监控信息",
    description="获取服务器的CPU、内存、磁盘等监控信息",
    response_model=ServerMonitorModel
)
async def get_server_monitor_info():
    """
    获取服务器监控信息
    """
    try:
        server_info = await ServerService.get_server_monitor_info()
        return ResponseUtil.success(data=server_info, msg="获取服务器监控信息成功")
    except Exception as e:
        logger.error(f"获取服务器监控信息失败: {e}")
        return ResponseUtil.failure(msg="获取服务器监控信息失败")


@router.get(
    "/service",
    summary="获取服务监控信息",
    description="获取Consul中注册的服务监控信息",
    response_model=ServiceMonitorModel
)
async def get_service_monitor_info():
    """
    获取服务监控信息
    """
    try:
        service_info = await ServerService.get_service_monitor_info()
        return ResponseUtil.success(data=service_info, msg="获取服务监控信息成功")
    except Exception as e:
        logger.error(f"获取服务监控信息失败: {e}")
        return ResponseUtil.failure(msg="获取服务监控信息失败")


@router.get(
    "/process",
    summary="获取进程监控信息",
    description="获取服务器进程监控信息",
)
async def get_process_monitor_info():
    """
    获取进程监控信息
    """
    try:
        process_info = await ServerService.get_process_monitor_info()
        return ResponseUtil.success(data=process_info, msg="获取进程监控信息成功")
    except Exception as e:
        logger.error(f"获取进程监控信息失败: {e}")
        return ResponseUtil.failure(msg="获取进程监控信息失败")
