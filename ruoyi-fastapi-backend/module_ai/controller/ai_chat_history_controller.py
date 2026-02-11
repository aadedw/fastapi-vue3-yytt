from typing import Annotated, Any, Optional

from fastapi import Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from common.annotation.log_annotation import Log
from common.aspect.db_seesion import DBSessionDependency
from common.aspect.pre_auth import CurrentUserDependency
from common.enums import BusinessType
from common.router import APIRouterPro
from common.vo import CrudResponseModel, DataResponseModel, DynamicResponseModel, ResponseBaseModel
from module_ai.entity.vo.ai_chat_history_vo import AiChatHistoryCreateVo, AiChatHistoryPageQueryVo, AiChatHistoryVo
from module_ai.service.ai_chat_history_service import AiChatHistoryService
from utils.log_util import logger
from utils.response_util import ResponseUtil


ai_chat_history_controller = APIRouterPro(order_num=8, tags=['AI模块'])


@ai_chat_history_controller.post(
    '/ai/chat/history',
    summary='创建AI对话历史记录接口',
    description='用于创建AI对话历史记录',
    response_model=DynamicResponseModel[AiChatHistoryVo],
)
async def create_ai_chat_history(
    request: Request,
    create_object: AiChatHistoryCreateVo,
    query_db: Annotated[AsyncSession, DBSessionDependency()],
    current_user: Annotated[Any, CurrentUserDependency()],
) -> Response:
    """
    创建AI对话历史记录接口
    """
    try:
        # 调试日志：打印所有请求头
        logger.info(f'创建AI对话历史记录请求，请求头: {dict(request.headers)}')
        logger.info(f'当前用户信息: {current_user}')
        logger.info(f'请求体内容: {create_object}')
        
        # 尝试获取user_id（处理不同的用户对象格式）
        user_id = None
        if hasattr(current_user, 'user') and current_user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(current_user.user, 'user_id', None)
            logger.info(f'当前用户ID (完整格式): {user_id}')
        elif hasattr(current_user, 'user_id'):
            # 简化的用户对象格式
            user_id = current_user.user_id
            logger.info(f'当前用户ID (简化格式): {user_id}')
        
        # 只有当传入的user_id为空时，才从当前用户获取user_id
        if not create_object.user_id and user_id:
            create_object.user_id = user_id
        
        # 如果session_id为空，自动生成一个唯一的会话ID
        if not create_object.session_id:
            import uuid
            create_object.session_id = str(uuid.uuid4())
            logger.info(f'会话ID为空，自动生成唯一会话ID: {create_object.session_id}')
        
        logger.info(f'创建AI对话历史记录，用户ID: {create_object.user_id}，会话ID: {create_object.session_id}')
        create_result = await AiChatHistoryService.create_ai_chat_history_services(query_db, create_object)
        logger.info(f'创建AI对话历史记录成功: {create_result.history_id}，用户ID: {create_object.user_id}')
        return ResponseUtil.success(data=create_result, msg='创建AI对话历史记录成功')
    except Exception as e:
        logger.exception(f'创建AI对话历史记录失败: {e}')
        return ResponseUtil.failure(msg=f'创建AI对话历史记录失败: {str(e)}')


@ai_chat_history_controller.get(
    '/ai/chat/history',
    summary='根据用户ID获取AI对话历史记录接口',
    description='用于根据用户ID获取AI对话历史记录',
    response_model=DynamicResponseModel,
)
async def get_ai_chat_history_by_user_id(
    request: Request,
    query_db: Annotated[AsyncSession, DBSessionDependency()],
    current_user: Annotated[Any, CurrentUserDependency()],
    user_id: Optional[int] = None,
) -> Response:
    """
    根据用户ID获取AI对话历史记录接口
    """
    try:
        # 获取当前用户的实际user_id
        current_user_id = None
        if hasattr(current_user, 'user') and current_user.user:
            # 完整的CurrentUserModel格式
            current_user_id = getattr(current_user.user, 'user_id', None)
        elif hasattr(current_user, 'user_id'):
            # 简化的用户对象格式
            current_user_id = current_user.user_id
        
        # 强制使用当前用户ID，防止访问其他用户的历史记录
        user_id = current_user_id
        logger.info(f'根据用户ID获取AI对话历史记录请求: {user_id}，当前用户ID: {current_user_id}')
        
        history_list = await AiChatHistoryService.get_ai_chat_history_by_user_id_services(
            query_db, user_id
        )
        
        # 转换为前端需要的格式
        history = []
        for chat_item in history_list:
            # 添加用户消息
            history.append({
                'role': 'user',
                'content': chat_item.message
            })
            # 添加AI回复
            history.append({
                'role': 'assistant',
                'content': chat_item.response
            })
        
        logger.info(f'根据用户ID获取AI对话历史记录成功: {len(history_list)}条记录')
        return ResponseUtil.success(data={
            'history': history,
            'total': len(history_list)
        }, msg='获取AI对话历史记录成功')
    except Exception as e:
        logger.exception(f'根据用户ID获取AI对话历史记录失败: {e}')
        return ResponseUtil.failure(msg=f'获取AI对话历史记录失败: {str(e)}')


@ai_chat_history_controller.post(
    '/ai/chat/history/list',
    summary='获取AI对话历史记录列表接口',
    description='用于获取AI对话历史记录列表',
    response_model=DynamicResponseModel,
)
async def get_ai_chat_history_list(
    request: Request,
    query_object: AiChatHistoryPageQueryVo,
    query_db: Annotated[AsyncSession, DBSessionDependency()],
    current_user: Annotated[Any, CurrentUserDependency()],
) -> Response:
    """
    获取AI对话历史记录列表接口
    """
    try:
        # 尝试获取user_id（处理不同的用户对象格式）
        user_id = None
        if hasattr(current_user, 'user') and current_user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(current_user.user, 'user_id', None)
        elif hasattr(current_user, 'user_id'):
            # 简化的用户对象格式
            user_id = current_user.user_id
        logger.info(f'获取AI对话历史记录列表请求，当前用户ID: {user_id}')
        
        # 强制设置当前用户ID作为过滤条件，确保用户只能查看自己的历史记录
        if not query_object.query:
            from module_ai.entity.vo.ai_chat_history_vo import AiChatHistoryQueryVo
            query_object.query = AiChatHistoryQueryVo()
        query_object.query.user_id = user_id
        
        result = await AiChatHistoryService.get_ai_chat_history_list_services(query_db, query_object, is_page=True)
        logger.info(f'获取AI对话历史记录列表成功: {result["total"]}条记录，用户ID: {user_id}')
        return ResponseUtil.success(data=result, msg='获取AI对话历史记录列表成功')
    except Exception as e:
        logger.exception(f'获取AI对话历史记录列表失败: {e}')
        return ResponseUtil.failure(msg=f'获取AI对话历史记录列表失败: {str(e)}')


@ai_chat_history_controller.delete(
    '/ai/chat/history',
    summary='根据用户ID删除AI对话历史记录接口',
    description='用于根据用户ID删除AI对话历史记录',
    response_model=ResponseBaseModel,
)
async def delete_ai_chat_history_by_user_id(
    request: Request,
    query_db: Annotated[AsyncSession, DBSessionDependency()],
    current_user: Annotated[Any, CurrentUserDependency()],
    user_id: Optional[int] = None,
) -> Response:
    """
    根据用户ID删除AI对话历史记录接口
    """
    try:
        # 获取当前用户的实际user_id
        current_user_id = None
        if hasattr(current_user, 'user') and current_user.user:
            # 完整的CurrentUserModel格式
            current_user_id = getattr(current_user.user, 'user_id', None)
        elif hasattr(current_user, 'user_id'):
            # 简化的用户对象格式
            current_user_id = current_user.user_id
        
        # 强制使用当前用户ID，防止删除其他用户的历史记录
        user_id = current_user_id
        logger.info(f'根据用户ID删除AI对话历史记录请求: {user_id}，当前用户ID: {current_user_id}')
        
        delete_result = await AiChatHistoryService.delete_ai_chat_history_by_user_id_services(
            query_db, user_id
        )
        logger.info(f'根据用户ID删除AI对话历史记录成功: {user_id}')
        return ResponseUtil.success(msg='删除AI对话历史记录成功')
    except Exception as e:
        logger.exception(f'根据用户ID删除AI对话历史记录失败: {e}')
        return ResponseUtil.failure(msg=f'删除AI对话历史记录失败: {str(e)}')