"""
登录日志模型
"""
from sqlalchemy import Column, Integer, String, DateTime, Index
from shared.database.database import Base


class SysLogininfor(Base):
    """
    系统访问记录
    """
    __tablename__ = "sys_logininfor"
    
    info_id = Column(Integer, primary_key=True, autoincrement=True, comment="访问ID")
    user_name = Column(String(50), default="", comment="用户账号")
    ipaddr = Column(String(128), default="", comment="登录IP地址")
    login_location = Column(String(255), default="", comment="登录地点")
    browser = Column(String(50), default="", comment="浏览器类型")
    os = Column(String(50), default="", comment="操作系统")
    status = Column(String(1), default="0", comment="登录状态（0成功 1失败）")
    msg = Column(String(255), default="", comment="提示消息")
    login_time = Column(DateTime, comment="访问时间")
    
    # 索引
    __table_args__ = (
        Index('idx_sys_logininfor_s', 'status'),
        Index('idx_sys_logininfor_lt', 'login_time'),
    )
