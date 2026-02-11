import uuid
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import ColumnElement
from sqlalchemy.ext.asyncio import AsyncSession

from module_ai.dao.ai_chat_history_dao import AiChatHistoryDao
from module_ai.entity.do.ai_chat_history_do import AiChatHistory
from module_ai.entity.vo.ai_chat_history_vo import AiChatHistoryCreateVo, AiChatHistoryPageQueryVo, AiChatHistoryVo


class AiChatHistoryService:
    """
    AI对话历史记录管理服务层
    """

    @classmethod
    async def get_ai_chat_history_list_services(
        cls,
        query_db: AsyncSession,
        query_object: AiChatHistoryPageQueryVo,
        data_scope_sql: Optional[ColumnElement] = None,
        is_page: bool = False
    ) -> dict[str, Any]:
        """
        获取AI对话历史记录列表信息service

        :param query_db: orm对象
        :param query_object: 查询参数对象
        :param data_scope_sql: 数据权限对应的查询sql语句
        :param is_page: 是否开启分页
        :return: AI对话历史记录列表信息
        """
        query_result = await AiChatHistoryDao.get_ai_chat_history_list(
            query_db, query_object, data_scope_sql, is_page
        )

        # 转换为VO对象
        if is_page:
            result_items = [
                AiChatHistoryVo.model_validate(item.__dict__)
                for item in query_result['items']
            ]
            return {'items': result_items, 'total': query_result['total']}
        result_items = [
            AiChatHistoryVo.model_validate(item.__dict__)
            for item in query_result['items']
        ]
        return {'items': result_items}

    @classmethod
    async def get_ai_chat_history_detail_services(
        cls,
        query_db: AsyncSession,
        history_id: int
    ) -> Optional[AiChatHistoryVo]:
        """
        获取AI对话历史记录详情信息service

        :param query_db: orm对象
        :param history_id: 历史记录ID
        :return: AI对话历史记录详情信息
        """
        query_result = await AiChatHistoryDao.get_ai_chat_history_detail(
            query_db, history_id
        )
        if query_result:
            return AiChatHistoryVo.model_validate(query_result.__dict__)
        return None

    @classmethod
    async def create_ai_chat_history_services(
        cls,
        query_db: AsyncSession,
        create_object: AiChatHistoryCreateVo
    ) -> Optional[AiChatHistoryVo]:
        """
        创建AI对话历史记录信息service

        :param query_db: orm对象
        :param create_object: 创建参数对象
        :return: 创建后的AI对话历史记录信息
        """
        # 检查是否已存在相同的对话历史记录，防止重复插入
        from utils.log_util import logger
        logger.info(f'开始检查重复对话历史记录: 用户ID={create_object.user_id}, 模型={create_object.model_name}')
        logger.info(f'用户消息前50字符: {create_object.message[:50]}...')
        
        existing_history = await AiChatHistoryDao.get_ai_chat_history_by_content(
            query_db,
            create_object.user_id,
            create_object.message,
            create_object.response,
            create_object.model_name
        )
        
        if existing_history:
            # 如果已存在相同记录，直接返回，不重复插入
            logger.info(f'✓ 发现重复的对话历史记录，跳过插入: 用户ID={create_object.user_id}, 模型={create_object.model_name}, 历史记录ID={existing_history.history_id}')
            logger.info(f'已有记录消息前50字符: {existing_history.message[:50]}...')
            return AiChatHistoryVo.model_validate(existing_history.__dict__)
        else:
            logger.info(f'✗ 未发现重复记录，继续插入新记录')
        
        # 创建实体对象
        ai_chat_history = AiChatHistory(
            user_id=create_object.user_id,
            session_id=create_object.session_id,
            message=create_object.message,
            response=create_object.response,
            model_name=create_object.model_name,
            temperature=str(create_object.temperature) if create_object.temperature else None,
            max_tokens=str(create_object.max_tokens) if create_object.max_tokens else None,
            usage=create_object.usage,
            create_time=datetime.now(),
            update_time=datetime.now(),
            remark=create_object.remark
        )

        # 保存到数据库
        create_result = await AiChatHistoryDao.create_ai_chat_history(
            query_db, ai_chat_history
        )

        if create_result:
            return AiChatHistoryVo.model_validate(create_result.__dict__)
        return None

    @classmethod
    async def batch_delete_ai_chat_history_services(
        cls,
        query_db: AsyncSession,
        history_ids: list[int]
    ) -> bool:
        """
        批量删除AI对话历史记录信息service

        :param query_db: orm对象
        :param history_ids: 历史记录ID列表
        :return: 删除结果
        """
        await AiChatHistoryDao.batch_delete_ai_chat_history(
            query_db, history_ids
        )
        return True

    @classmethod
    async def get_ai_chat_history_by_session_id_services(
        cls,
        query_db: AsyncSession,
        session_id: str,
        user_id: Optional[int] = None
    ) -> list[AiChatHistoryVo]:
        """
        根据会话ID获取AI对话历史记录列表service

        :param query_db: orm对象
        :param session_id: 会话ID
        :param user_id: 用户ID（可选，用于数据权限控制）
        :return: AI对话历史记录列表
        """
        query_result = await AiChatHistoryDao.get_ai_chat_history_by_session_id(
            query_db, session_id, user_id
        )

        # 转换为VO对象
        result_items = [
            AiChatHistoryVo.model_validate(item.__dict__)
            for item in query_result
        ]

        return result_items

    @classmethod
    async def generate_session_id(cls) -> str:
        """
        生成会话ID

        :return: 会话ID
        """
        return str(uuid.uuid4())

    @classmethod
    async def get_ai_chat_history_by_user_id_services(
        cls,
        query_db: AsyncSession,
        user_id: int
    ) -> list[AiChatHistoryVo]:
        """
        根据用户ID获取AI对话历史记录列表service

        :param query_db: orm对象
        :param user_id: 用户ID
        :return: AI对话历史记录列表
        """
        query_result = await AiChatHistoryDao.get_ai_chat_history_by_user_id(
            query_db, user_id
        )

        # 转换为VO对象
        result_items = [
            AiChatHistoryVo.model_validate(item.__dict__)
            for item in query_result
        ]

        return result_items

    @classmethod
    async def delete_ai_chat_history_by_user_id_services(
        cls,
        query_db: AsyncSession,
        user_id: int
    ) -> bool:
        """
        根据用户ID删除AI对话历史记录service

        :param query_db: orm对象
        :param user_id: 用户ID
        :return: 删除结果
        """
        await AiChatHistoryDao.delete_ai_chat_history_by_user_id(
            query_db, user_id
        )
        return True

    @classmethod
    async def delete_ai_chat_history_by_session_id_services(
        cls,
        query_db: AsyncSession,
        session_id: str,
        user_id: Optional[int] = None
    ) -> bool:
        """
        根据会话ID删除AI对话历史记录service

        :param query_db: orm对象
        :param session_id: 会话ID
        :param user_id: 用户ID（可选，用于数据权限控制）
        :return: 删除结果
        """
        await AiChatHistoryDao.delete_ai_chat_history_by_session_id(
            query_db, session_id, user_id
        )
        return True