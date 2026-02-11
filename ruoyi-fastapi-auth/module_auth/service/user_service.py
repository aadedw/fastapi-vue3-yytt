from datetime import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from module_auth.entity.vo.user_vo import EditUserModel
from utils.log_util import logger


class UserService:
    """
    用户服务类
    """
    
    @classmethod
    async def edit_user_services(cls, query_db: AsyncSession, edit_user: EditUserModel) -> bool:
        """
        修改用户信息

        :param query_db: 数据库会话
        :param edit_user: 用户修改模型
        :return: 是否修改成功
        """
        try:
            from module_auth.dao.user_dao import UserDao
            
            # 如果是修改用户状态
            if edit_user.type == 'status':
                await UserDao.edit_user_status(query_db, edit_user.user_id, edit_user.login_date)
            elif edit_user.type == 'info':
                # 这里可以添加修改用户基本信息的逻辑
                pass
            elif edit_user.type == 'password':
                # 这里可以添加修改密码的逻辑
                pass
            
            return True
        except Exception as e:
            logger.error(f"修改用户信息失败: {e}")
            return False