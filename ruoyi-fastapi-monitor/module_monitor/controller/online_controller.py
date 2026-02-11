"""
在线用户监控控制器
暴露在线用户监控的HTTP接口
"""
from fastapi import Request, Query
from common.router import APIRouterPro
from module_monitor.service.online_service import OnlineService
from module_monitor.entity.vo.online_vo import DeleteOnlineModel, OnlineModel, OnlinePageResponseModel, OnlineQueryModel
from utils.response_util import ResponseUtil
from utils.log_util import logger


router = APIRouterPro(
    prefix="/monitor/online",
    tags=["在线用户监控"],
    order_num=2,
)


@router.get(
    "/list",
    summary="获取在线用户列表",
    description="获取当前在线用户列表信息",
    response_model=OnlinePageResponseModel
)
async def get_monitor_online_list(request: Request, 
                             online_page_query: OnlineQueryModel = Query(...)):
    """
    获取在线用户列表
    """
    try:
        logger.info(f"获取在线用户列表参数: {online_page_query}")
        online_query_result = await OnlineService.get_online_list_services(request, online_page_query)
        logger.info(f"获取在线用户列表结果: {online_query_result}")
        return ResponseUtil.success(
            data=OnlinePageResponseModel(rows=online_query_result, total=len(online_query_result)).model_dump(by_alias=True),
            msg="获取在线用户列表成功"
        )
    except Exception as e:
        logger.error(f"获取在线用户列表失败: {e}")
        return ResponseUtil.failure(msg="获取在线用户列表失败")


@router.delete(
    "/{token_ids}",
    summary="强退在线用户",
    description="强制退出指定的在线用户",
)
async def delete_monitor_online(request: Request, token_ids: str):
    """
    强退在线用户
    """
    try:
        delete_online_model = DeleteOnlineModel(token_ids=token_ids)
        result = await OnlineService.delete_online_services(request, delete_online_model)
        return ResponseUtil.success(msg=result.message)
    except Exception as e:
        logger.error(f"强退在线用户失败: {e}")
        return ResponseUtil.failure(msg="强退在线用户失败")
