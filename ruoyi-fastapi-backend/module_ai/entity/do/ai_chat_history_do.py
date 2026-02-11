from datetime import datetime

from sqlalchemy import JSON, BigInteger, Column, DateTime, String, Text

from config.database import Base
from config.env import DataBaseConfig
from utils.common_util import SqlalchemyUtil


class AiChatHistory(Base):
    """
    AI对话历史记录表
    """

    __tablename__ = 'ai_chat_history'
    __table_args__ = {'comment': 'AI对话历史记录表'}

    history_id = Column(BigInteger, primary_key=True, nullable=False, autoincrement=True, comment='历史记录ID')
    user_id = Column(BigInteger, nullable=False, comment='用户ID')
    session_id = Column(String(64), nullable=False, comment='会话ID')
    message = Column(Text, nullable=False, comment='用户消息')
    response = Column(Text, nullable=False, comment='AI回复')
    model_name = Column(String(50), nullable=False, comment='使用的模型名称')
    temperature = Column(String(10), nullable=True, comment='温度参数')
    max_tokens = Column(String(10), nullable=True, comment='最大token数')
    usage = Column(JSON, nullable=True, comment='token使用情况')
    create_time = Column(DateTime, nullable=True, comment='创建时间', default=datetime.now())
    update_time = Column(DateTime, nullable=True, comment='更新时间', default=datetime.now())
    remark = Column(
        String(500),
        nullable=True,
        server_default=SqlalchemyUtil.get_server_default_null(DataBaseConfig.db_type),
        comment='备注',
    )