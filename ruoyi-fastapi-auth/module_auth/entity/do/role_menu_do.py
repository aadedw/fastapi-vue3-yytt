from sqlalchemy import Column, Integer
from config.database import Base


class RoleMenuDo(Base):
    """
    角色菜单关联表
    """
    __tablename__ = 'sys_role_menu'

    role_id = Column(Integer, primary_key=True, comment='角色ID')
    menu_id = Column(Integer, primary_key=True, comment='菜单ID')