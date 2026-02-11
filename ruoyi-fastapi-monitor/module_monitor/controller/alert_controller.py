"""
日志告警控制器
提供告警规则和告警记录的API接口
"""
import logging
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from module_monitor.entity.vo.alert_vo import (
    AlertRuleCreate, AlertRuleUpdate, AlertRuleResponse, AlertRecordResponse,
    AlertRuleQuery, AlertRecordQuery
)
from module_monitor.service.alert_service import AlertService
from utils.response_util import ResponseUtil

logger = logging.getLogger(__name__)

# 创建路由
router = APIRouter()


@router.post("/alert/rules", summary="创建告警规则", tags=["日志告警"])
async def create_alert_rule(rule_data: AlertRuleCreate):
    """
    创建告警规则
    
    :param rule_data: 告警规则数据
    :return: 创建结果
    """
    try:
        rule = await AlertService.create_alert_rule(rule_data)
        return ResponseUtil.success(data=rule, msg="创建告警规则成功")
    except Exception as e:
        logger.error(f"创建告警规则失败: {e}")
        return ResponseUtil.failure(msg=f"创建告警规则失败: {str(e)}")


@router.put("/alert/rules/{rule_id}", summary="更新告警规则", tags=["日志告警"])
async def update_alert_rule(rule_id: str, rule_data: AlertRuleUpdate):
    """
    更新告警规则
    
    :param rule_id: 告警规则ID
    :param rule_data: 更新的告警规则数据
    :return: 更新结果
    """
    try:
        rule = await AlertService.update_alert_rule(rule_id, rule_data)
        return ResponseUtil.success(data=rule, msg="更新告警规则成功")
    except ValueError as e:
        logger.error(f"更新告警规则失败: {e}")
        return ResponseUtil.not_found(msg=str(e))
    except Exception as e:
        logger.error(f"更新告警规则失败: {e}")
        return ResponseUtil.failure(msg=f"更新告警规则失败: {str(e)}")


@router.delete("/alert/rules/{rule_id}", summary="删除告警规则", tags=["日志告警"])
async def delete_alert_rule(rule_id: str):
    """
    删除告警规则
    
    :param rule_id: 告警规则ID
    :return: 删除结果
    """
    try:
        await AlertService.delete_alert_rule(rule_id)
        return ResponseUtil.success(msg="删除告警规则成功")
    except Exception as e:
        logger.error(f"删除告警规则失败: {e}")
        return ResponseUtil.failure(msg=f"删除告警规则失败: {str(e)}")


@router.get("/alert/rules/{rule_id}", summary="获取告警规则详情", tags=["日志告警"])
async def get_alert_rule(rule_id: str):
    """
    获取告警规则详情
    
    :param rule_id: 告警规则ID
    :return: 告警规则详情
    """
    try:
        rule = await AlertService.get_alert_rule(rule_id)
        if not rule:
            return ResponseUtil.not_found(msg="告警规则不存在")
        
        return ResponseUtil.success(data=rule)
    except Exception as e:
        logger.error(f"获取告警规则详情失败: {e}")
        return ResponseUtil.failure(msg=f"获取告警规则详情失败: {str(e)}")


@router.get("/alert/rules", summary="获取告警规则列表", tags=["日志告警"])
async def list_alert_rules(
    page: int = 1,
    page_size: int = 10,
    name: str = None,
    level: str = None,
    enabled: bool = None,
    create_time_start: str = None,
    create_time_end: str = None
):
    """
    获取告警规则列表
    
    :param page: 页码
    :param page_size: 每页大小
    :param name: 规则名称
    :param level: 告警级别
    :param enabled: 是否启用
    :param create_time_start: 创建时间开始
    :param create_time_end: 创建时间结束
    :return: 告警规则列表
    """
    try:
        from datetime import datetime
        
        # 转换时间参数
        create_time_start_dt = None
        if create_time_start:
            create_time_start_dt = datetime.fromisoformat(create_time_start)
        
        create_time_end_dt = None
        if create_time_end:
            create_time_end_dt = datetime.fromisoformat(create_time_end)
        
        # 构建查询参数
        query = AlertRuleQuery(
            page=page,
            page_size=page_size,
            name=name,
            level=level,
            enabled=enabled,
            create_time_start=create_time_start_dt,
            create_time_end=create_time_end_dt
        )
        
        # 获取规则列表
        result = await AlertService.list_alert_rules(query)
        return ResponseUtil.success(data=result)
    except Exception as e:
        logger.error(f"获取告警规则列表失败: {e}")
        return ResponseUtil.failure(msg=f"获取告警规则列表失败: {str(e)}")


@router.post("/alert/records/{record_id}/resolve", summary="解决告警", tags=["日志告警"])
async def resolve_alert(record_id: str):
    """
    解决告警
    
    :param record_id: 告警记录ID
    :return: 解决结果
    """
    try:
        record = await AlertService.resolve_alert(record_id)
        return ResponseUtil.success(data=record, msg="解决告警成功")
    except ValueError as e:
        logger.error(f"解决告警失败: {e}")
        return ResponseUtil.not_found(msg=str(e))
    except Exception as e:
        logger.error(f"解决告警失败: {e}")
        return ResponseUtil.failure(msg=f"解决告警失败: {str(e)}")


@router.get("/alert/records", summary="获取告警记录列表", tags=["日志告警"])
async def list_alert_records(
    page: int = 1,
    page_size: int = 10,
    rule_id: str = None,
    rule_name: str = None,
    level: str = None,
    status: str = None,
    trigger_time_start: str = None,
    trigger_time_end: str = None
):
    """
    获取告警记录列表
    
    :param page: 页码
    :param page_size: 每页大小
    :param rule_id: 规则ID
    :param rule_name: 规则名称
    :param level: 告警级别
    :param status: 告警状态
    :param trigger_time_start: 触发时间开始
    :param trigger_time_end: 触发时间结束
    :return: 告警记录列表
    """
    try:
        from datetime import datetime
        
        # 转换时间参数
        trigger_time_start_dt = None
        if trigger_time_start:
            trigger_time_start_dt = datetime.fromisoformat(trigger_time_start)
        
        trigger_time_end_dt = None
        if trigger_time_end:
            trigger_time_end_dt = datetime.fromisoformat(trigger_time_end)
        
        # 构建查询参数
        query = AlertRecordQuery(
            page=page,
            page_size=page_size,
            rule_id=rule_id,
            rule_name=rule_name,
            level=level,
            status=status,
            trigger_time_start=trigger_time_start_dt,
            trigger_time_end=trigger_time_end_dt
        )
        
        # 获取记录列表
        result = await AlertService.list_alert_records(query)
        return ResponseUtil.success(data=result)
    except Exception as e:
        logger.error(f"获取告警记录列表失败: {e}")
        return ResponseUtil.failure(msg=f"获取告警记录列表失败: {str(e)}")


@router.post("/alert/check", summary="手动触发告警检查", tags=["日志告警"])
async def manual_check_alerts():
    """
    手动触发告警检查
    
    :return: 检查结果
    """
    try:
        await AlertService.check_alerts()
        return ResponseUtil.success(msg="告警检查触发成功")
    except Exception as e:
        logger.error(f"手动触发告警检查失败: {e}")
        return ResponseUtil.failure(msg=f"手动触发告警检查失败: {str(e)}")
