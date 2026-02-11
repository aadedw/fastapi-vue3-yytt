"""
登录日志服务
"""
from typing import Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
from module_monitor.entity.model.logininfor_model import SysLogininfor
from utils.log_util import logger


class LogininforService:
    """
    登录日志服务
    """
    
    @staticmethod
    async def add_logininfor_service(
        query_db: AsyncSession,
        user_name: str,
        ipaddr: str,
        login_location: str,
        browser: str,
        os: str,
        status: str,
        msg: str
    ) -> bool:
        """
        添加登录日志

        :param query_db: 数据库会话
        :param user_name: 用户账号
        :param ipaddr: 登录IP地址
        :param login_location: 登录地点
        :param browser: 浏览器类型
        :param os: 操作系统
        :param status: 登录状态（0成功 1失败）
        :param msg: 提示消息
        :return: 添加结果
        """
        try:
            # 创建登录日志对象
            logininfor = SysLogininfor(
                user_name=user_name,
                ipaddr=ipaddr,
                login_location=login_location,
                browser=browser,
                os=os,
                status=status,
                msg=msg,
                login_time=datetime.now()
            )
            
            # 插入登录日志
            await query_db.execute(
                insert(SysLogininfor),
                logininfor.__dict__
            )
            await query_db.commit()
            
            logger.info(f"添加登录日志成功: {user_name} - {status}")
            return True
        except Exception as e:
            logger.error(f"添加登录日志失败: {e}")
            await query_db.rollback()
            return False
