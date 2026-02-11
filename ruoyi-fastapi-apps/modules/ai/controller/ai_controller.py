

from fastapi import Request, Response
from pydantic import BaseModel
from fastapi.responses import StreamingResponse

from ..common.router import APIRouterPro
from ..common.vo import DataResponseModel, DynamicResponseModel
from ..entity.vo.ai_vo import AIChatRequest, AIStreamChatRequest, AIBatchChatRequest
from ..service.ai_service import AIService
from ..utils.log_util import logger
from ..utils.response_util import ResponseUtil

# 保存对话历史请求模型
class AISaveHistoryRequest(BaseModel):
    message: str
    response: str
    model_name: str
    temperature: float
    max_tokens: int


ai_controller = APIRouterPro(prefix='/ai', tags=['AI大模型模块'])


@ai_controller.post(
    '/chat',
    summary='AI对话接口',
    description='调用百炼AI大模型进行对话，支持多轮对话历史上下文',
    response_model=DynamicResponseModel,
    responses={
        200: {"description": "对话成功", "content": {"application/json": {"example": {"code": 200, "msg": "AI对话响应生成成功", "data": {"response": "这是AI的回复内容", "model_name": "qwen-turbo", "usage": {"prompt_tokens": 20, "completion_tokens": 30, "total_tokens": 50}}}}}},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权访问"},
        500: {"description": "服务器内部错误"}
    }
)
async def chat_ai(request: Request, chat_request: AIChatRequest) -> Response:
    try:
        logger.info(f'收到AI对话请求: {chat_request.message[:50]}...')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            # 简化的用户对象格式
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.unauthorized(msg='获取用户ID失败')
        
        # 打印用户ID信息（AI对话页面）
        logger.info(f'[AI Chat] 用户对话请求 - 用户ID: {user_id}, 消息: {chat_request.message[:50]}...')
        
        result = await AIService.chat(
            message=chat_request.message,
            history=chat_request.history,
            model_name=chat_request.model_name,
            temperature=chat_request.temperature,
            max_tokens=chat_request.max_tokens,
            user_id=user_id,
            request=request
        )

        logger.info('AI对话响应生成完成')

        return ResponseUtil.success(data=result, msg='AI对话响应生成成功')

    except Exception as e:
        logger.exception(f'AI对话处理异常: {e}')
        return ResponseUtil.failure(msg=f'AI对话失败: {str(e)}')


@ai_controller.get(
    '/chat/history',
    summary='获取对话历史接口',
    description='根据用户ID获取对话历史记录，支持分页查询',
    response_model=DynamicResponseModel,
    responses={
        200: {"description": "获取成功", "content": {"application/json": {"example": {"code": 200, "msg": "获取对话历史成功", "data": {"list": [{"message": "你好", "response": "你好！我是AI助手", "model_name": "qwen-turbo", "create_time": "2024-01-01 12:00:00"}], "total": 10}}}}},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权访问"},
        500: {"description": "服务器内部错误"}
    }
)
async def get_chat_history(request: Request) -> Response:
    try:
        logger.info('收到获取对话历史请求')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            # 简化的用户对象格式
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.unauthorized(msg='获取用户ID失败')
        
        # 打印用户ID信息（AI对话历史页面）
        logger.info(f'[AI History] 用户获取对话历史 - 用户ID: {user_id}')
        
        result = await AIService.get_chat_history(
            request=request,
            user_id=user_id,
        )

        logger.info(f'获取对话历史完成: {result.get("total")}条记录')

        return ResponseUtil.success(data=result, msg='获取对话历史成功')

    except Exception as e:
        logger.exception(f'获取对话历史异常: {e}')
        return ResponseUtil.failure(msg=f'获取对话历史失败: {str(e)}')


@ai_controller.delete(
    '/chat/history',
    summary='删除对话历史接口',
    description='根据用户ID删除所有对话历史记录',
    response_model=DynamicResponseModel,
    responses={
        200: {"description": "删除成功", "content": {"application/json": {"example": {"code": 200, "msg": "删除对话历史成功"}}}},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权访问"},
        500: {"description": "服务器内部错误"}
    }
)
async def delete_chat_history(request: Request) -> Response:
    try:
        logger.info('收到删除对话历史请求')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            # 简化的用户对象格式
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.failure(msg='获取用户ID失败')
        
        result = await AIService.delete_chat_history(
            request=request,
            user_id=user_id,
        )

        if result:
            logger.info('删除对话历史成功')
            return ResponseUtil.success(msg='删除对话历史成功')
        else:
            logger.error('删除对话历史失败')
            return ResponseUtil.failure(msg='删除对话历史失败')

    except Exception as e:
        logger.exception(f'删除对话历史异常: {e}')
        return ResponseUtil.failure(msg=f'删除对话历史失败: {str(e)}')


@ai_controller.post(
    '/chat/history',
    summary='保存对话历史接口',
    description='手动保存AI对话历史记录',
    response_model=DynamicResponseModel,
    responses={
        200: {"description": "保存成功", "content": {"application/json": {"example": {"code": 200, "msg": "保存对话历史成功"}}}},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权访问"},
        500: {"description": "服务器内部错误"}
    }
)
async def save_chat_history(request: Request, history_request: AISaveHistoryRequest) -> Response:
    try:
        logger.info('收到保存对话历史请求')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            # 简化的用户对象格式
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.failure(msg='获取用户ID失败')

        result = await AIService.save_chat_history(
            message=history_request.message,
            response=history_request.response,
            model_name=history_request.model_name,
            temperature=history_request.temperature,
            max_tokens=history_request.max_tokens,
            user_id=user_id,
            request=request,
        )

        if result:
            logger.info('保存对话历史成功')
            return ResponseUtil.success(msg='保存对话历史成功')
        else:
            logger.error('保存对话历史失败')
            return ResponseUtil.failure(msg='保存对话历史失败')

    except Exception as e:
        logger.exception(f'保存对话历史异常: {e}')
        return ResponseUtil.failure(msg=f'保存对话历史失败: {str(e)}')


@ai_controller.post(
    '/stream/chat',
    summary='AI流式对话接口',
    description='调用百炼AI大模型进行流式对话，实时返回AI回复内容',
    responses={
        200: {"description": "流式对话成功", "content": {"text/event-stream": {"example": "data: {\"choices\": [{\"delta\": {\"content\": \"这是\"}}]}\\n\\ndata: {\"choices\": [{\"delta\": {\"content\": \"AI的\"}}]}\\n\\ndata: {\"choices\": [{\"delta\": {\"content\": \"回复\"}}]}\\n\\ndata: [DONE]\\n\\n"}}},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权访问"},
        500: {"description": "服务器内部错误"}
    }
)
async def stream_chat_ai(request: Request, stream_request: AIStreamChatRequest) -> StreamingResponse:
    try:
        # 记录完整请求体以调试422错误
        body = await request.body()
        logger.info(f'收到AI流式对话请求，完整请求体: {body.decode()[:100]}...')
        logger.info(f'解析后的请求参数: message={stream_request.message[:50]}..., history={stream_request.history[:2] if stream_request.history else None}, model_name={stream_request.model_name}, temperature={stream_request.temperature}')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            # 简化的用户对象格式
            user_id = user.user_id
        
        if not user_id:
            return StreamingResponse(iter(['data: error: 获取用户ID失败\n\n']), media_type='text/event-stream')

        async def generate():
            async for chunk in AIService.stream_chat(
                message=stream_request.message,
                history=stream_request.history,
                model_name=stream_request.model_name,
                temperature=stream_request.temperature,
                user_id=user_id,
                request=request
            ):
                yield chunk

        return StreamingResponse(generate(), media_type='text/event-stream')

    except Exception as e:
        logger.exception(f'AI流式对话处理异常: {e}')
        return StreamingResponse(iter([f'data: error: {str(e)}\n\n']), media_type='text/event-stream')


@ai_controller.post(
    '/batch/chat',
    summary='AI批量对话接口',
    description='批量调用百炼AI大模型进行对话，支持同时处理多条消息',
    response_model=DataResponseModel,
    responses={
        200: {"description": "批量对话成功", "content": {"application/json": {"example": {"code": 200, "msg": "批量对话成功", "data": [{"response": "回复1", "model_name": "qwen-turbo"}, {"response": "回复2", "model_name": "qwen-turbo"}]}}}},
        400: {"description": "请求参数错误"},
        500: {"description": "服务器内部错误"}
    }
)
async def batch_chat_ai(request: Request, batch_request: AIBatchChatRequest) -> Response:
    try:
        logger.info(f'收到AI批量对话请求，共{len(batch_request.messages)}条消息')

        results = await AIService.batch_chat(
            messages=batch_request.messages,
            model_name=batch_request.model_name,
            temperature=batch_request.temperature,
        )

        logger.info('AI批量对话响应生成完成')

        return ResponseUtil.success(data={'results': results}, msg='AI批量对话响应生成成功')

    except Exception as e:
        logger.exception(f'AI批量对话处理异常: {e}')
        return ResponseUtil.failure(msg=f'AI批量对话失败: {str(e)}')


@ai_controller.get(
    '/models',
    summary='获取支持的模型列表',
    description='返回支持的AI模型列表',
)
async def get_models() -> Response:
    try:
        models = AIService.get_supported_models()
        return ResponseUtil.success(data=models, msg='模型列表获取成功')
    except Exception as e:
        logger.exception(f'获取模型列表异常: {e}')
        return ResponseUtil.failure(msg=f'获取模型列表失败: {str(e)}')


@ai_controller.get(
    '/info',
    summary='获取AI模块信息',
    description='返回AI模块的版本和描述信息',
)
async def get_info() -> Response:
    try:
        from ..module import get_ai_module
        module = get_ai_module()
        info = {
            'name': module.name,
            'version': module.version,
            'description': module.description,
            'status': 'healthy'
        }
        return ResponseUtil.success(data=info, msg='AI模块信息获取成功')
    except Exception as e:
        logger.exception(f'获取AI模块信息异常: {e}')
        return ResponseUtil.failure(msg=f'获取AI模块信息失败: {str(e)}')
