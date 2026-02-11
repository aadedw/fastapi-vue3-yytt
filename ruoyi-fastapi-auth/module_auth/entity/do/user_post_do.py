from sqlalchemy import Column, Integer
from config.database import Base


class UserPostDo(Base):
    """
    用户岗位关联表
    """
    __tablename__ = 'sys_user_post'

    user_id = Column(Integer, primary_key=True, comment='用户ID')
    post_id = Column(Integer, primary_key=True, comment='岗位ID')