from typing import Any, Optional

from sqlalchemy import ColumnElement, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from module_ai.entity.do.ai_chat_history_do import AiChatHistory
from module_ai.entity.vo.ai_chat_history_vo import AiChatHistoryPageQueryVo


class AiChatHistoryDao:
    """
    AI对话历史记录管理DAO
    """

    @classmethod
    async def get_ai_chat_history_list(
        cls,
        query_db: AsyncSession,
        query_object: AiChatHistoryPageQueryVo,
        data_scope_sql: Optional[ColumnElement] = None,
        is_page: bool = False
    ) -> dict[str, Any]:
        """
        获取AI对话历史记录列表信息

        :param query_db: orm对象
        :param query_object: 查询参数对象
        :param data_scope_sql: 数据权限对应的查询sql语句
        :param is_page: 是否开启分页
        :return: AI对话历史记录列表信息
        """
        query = select(AiChatHistory)

        # 添加查询条件
        if query_object.query:
            if query_object.query.user_id:
                query = query.where(AiChatHistory.user_id == query_object.query.user_id)
            if query_object.query.session_id:
                query = query.where(AiChatHistory.session_id == query_object.query.session_id)
            if query_object.query.model_name:
                query = query.where(AiChatHistory.model_name == query_object.query.model_name)
            if query_object.query.start_time:
                query = query.where(AiChatHistory.create_time >= query_object.query.start_time)
            if query_object.query.end_time:
                query = query.where(AiChatHistory.create_time <= query_object.query.end_time)

        # 添加数据权限
        if data_scope_sql:
            query = query.where(data_scope_sql)

        # 执行查询
        if is_page:
            total = await query_db.execute(select(func.count()).select_from(query.subquery()))
            total_count = total.scalar()
            items = await query_db.execute(
                query.offset((query_object.page - 1) * query_object.size).limit(query_object.size)
            )
            items_result = items.scalars().all()
            return {'items': items_result, 'total': total_count}
        items = await query_db.execute(query)
        items_result = items.scalars().all()
        return {'items': items_result}

    @classmethod
    async def get_ai_chat_history_detail(
        cls,
        query_db: AsyncSession,
        history_id: int
    ) -> Optional[AiChatHistory]:
        """
        获取AI对话历史记录详情信息

        :param query_db: orm对象
        :param history_id: 历史记录ID
        :return: AI对话历史记录详情信息
        """
        result = await query_db.execute(select(AiChatHistory).where(AiChatHistory.history_id == history_id))
        return result.scalar_one_or_none()

    @classmethod
    async def create_ai_chat_history(
        cls,
        query_db: AsyncSession,
        ai_chat_history: AiChatHistory
    ) -> Optional[AiChatHistory]:
        """
        创建AI对话历史记录信息

        :param query_db: orm对象
        :param ai_chat_history: AI对话历史记录对象
        :return: 创建后的AI对话历史记录信息
        """
        query_db.add(ai_chat_history)
        await query_db.commit()
        await query_db.refresh(ai_chat_history)
        return ai_chat_history

    @classmethod
    async def batch_delete_ai_chat_history(
        cls,
        query_db: AsyncSession,
        history_ids: list[int]
    ) -> None:
        """
        批量删除AI对话历史记录信息

        :param query_db: orm对象
        :param history_ids: 历史记录ID列表
        :return: None
        """
        await query_db.execute(
            select(AiChatHistory).where(AiChatHistory.history_id.in_(history_ids))
        )
        await query_db.commit()

    @classmethod
    async def get_ai_chat_history_by_session_id(
        cls,
        query_db: AsyncSession,
        session_id: str,
        user_id: Optional[int] = None
    ) -> list[AiChatHistory]:
        """
        根据会话ID获取AI对话历史记录列表

        :param query_db: orm对象
        :param session_id: 会话ID
        :param user_id: 用户ID（可选，用于数据权限控制）
        :return: AI对话历史记录列表
        """
        query = select(AiChatHistory).where(AiChatHistory.session_id == session_id)
        if user_id:
            query = query.where(AiChatHistory.user_id == user_id)
        result = await query_db.execute(query.order_by(AiChatHistory.create_time))
        return result.scalars().all()

    @classmethod
    async def get_ai_chat_history_by_user_id(
        cls,
        query_db: AsyncSession,
        user_id: int
    ) -> list[AiChatHistory]:
        """
        根据用户ID获取AI对话历史记录列表

        :param query_db: orm对象
        :param user_id: 用户ID
        :return: AI对话历史记录列表
        """
        query = select(AiChatHistory).where(AiChatHistory.user_id == user_id)
        result = await query_db.execute(query.order_by(AiChatHistory.create_time))
        return result.scalars().all()

    @classmethod
    async def delete_ai_chat_history_by_session_id(
        cls,
        query_db: AsyncSession,
        session_id: str,
        user_id: Optional[int] = None
    ) -> None:
        """
        根据会话ID删除AI对话历史记录

        :param query_db: orm对象
        :param session_id: 会话ID
        :param user_id: 用户ID（可选，用于数据权限控制）
        :return: None
        """
        query = select(AiChatHistory).where(AiChatHistory.session_id == session_id)
        if user_id:
            query = query.where(AiChatHistory.user_id == user_id)
        result = await query_db.execute(query)
        items = result.scalars().all()
        for item in items:
            await query_db.delete(item)
        await query_db.commit()

    @classmethod
    async def delete_ai_chat_history_by_user_id(
        cls,
        query_db: AsyncSession,
        user_id: int
    ) -> None:
        """
        根据用户ID删除AI对话历史记录

        :param query_db: orm对象
        :param user_id: 用户ID
        :return: None
        """
        query = select(AiChatHistory).where(AiChatHistory.user_id == user_id)
        result = await query_db.execute(query)
        items = result.scalars().all()
        for item in items:
            await query_db.delete(item)
        await query_db.commit()
    
    @classmethod
    async def get_ai_chat_history_by_content(
        cls,
        query_db: AsyncSession,
        user_id: int,
        message: str,
        response: str,
        model_name: str
    ) -> Optional[AiChatHistory]:
        """
        根据对话内容检查是否已存在相同的对话历史记录

        :param query_db: orm对象
        :param user_id: 用户ID
        :param message: 用户消息
        :param response: AI回复
        :param model_name: 模型名称
        :return: 存在则返回AiChatHistory对象，否则返回None
        """
        from sqlalchemy import func
        from datetime import datetime, timedelta
        
        # 对用户消息进行截断，只比较前200个字符
        message_truncated = message[:200]
        
        # 检查最近10分钟内是否有相同的用户消息，忽略AI回复的差异
        ten_minutes_ago = datetime.now() - timedelta(minutes=10)
        
        query = select(AiChatHistory).where(
            AiChatHistory.user_id == user_id,
            func.length(AiChatHistory.message) > 0,  # 确保消息不为空
            func.left(AiChatHistory.message, 200) == message_truncated,
            AiChatHistory.model_name == model_name,
            AiChatHistory.create_time >= ten_minutes_ago  # 只检查最近10分钟的记录
        ).order_by(AiChatHistory.create_time.desc())  # 按时间倒序，返回最新的记录
        
        result = await query_db.execute(query)
        return result.scalar_one_or_none()