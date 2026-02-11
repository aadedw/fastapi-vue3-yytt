from sqlalchemy import Column, Integer
from config.database import Base


class UserRoleDo(Base):
    """
    用户角色关联表
    """
    __tablename__ = 'sys_user_role'

    user_id = Column(Integer, primary_key=True, comment='用户ID')
    role_id = Column(Integer, primary_key=True, comment='角色ID')