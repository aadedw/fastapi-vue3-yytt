from typing import Optional

from sqlalchemy import Row, select
from sqlalchemy.ext.asyncio import AsyncSession

from module_auth.entity.do.user_do import SysUser
from module_auth.entity.do.dept_do import SysDept


async def login_by_account(query_db: AsyncSession, user_name: str) -> Optional[Row[tuple[SysUser, SysDept]]]:
    """
    根据账号密码校验用户登录

    :param query_db: 数据库会话
    :param user_name: 用户名
    :return: 用户信息和部门信息的元组
    """
    stmt = select(SysUser, SysDept).join(
        SysDept, SysUser.dept_id == SysDept.dept_id, isouter=True
    ).where(
        SysUser.user_name == user_name,
        SysUser.del_flag == '0'
    )
    result = await query_db.execute(stmt)
    return result.fetchone()