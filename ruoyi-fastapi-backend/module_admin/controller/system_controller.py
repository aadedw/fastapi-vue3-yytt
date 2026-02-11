from typing import Annotated

from fastapi import Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from common.aspect.db_seesion import DBSessionDependency
from common.aspect.interface_auth import UserInterfaceAuthDependency
from common.aspect.pre_auth import CurrentUserDependency, PreAuthDependency
from common.router import APIRouterPro
from common.vo import DataResponseModel, ResponseBaseModel
from module_admin.entity.vo.menu_vo import MenuModel, MenuQueryModel
from module_admin.entity.vo.user_vo import CurrentUserModel
from module_admin.service.menu_service import MenuService
from utils.log_util import logger
from utils.response_util import ResponseUtil

# 创建系统控制器，处理/system根路径请求
system_controller = APIRouterPro(
    prefix='/system', order_num=2, tags=['系统管理'], dependencies=[PreAuthDependency()]
)


@system_controller.get(
    '/',
    summary='系统管理根路径',
    description='系统管理根路径，返回系统基本信息',
    response_model=ResponseBaseModel,
)
async def get_system_info(
    request: Request,
) -> Response:
    """
    系统管理根路径接口
    返回系统基本信息
    """
    system_info = {
        "system_name": "RuoYi-FastAPI",
        "version": "1.0.0",
        "description": "基于FastAPI的现代化管理系统",
        "modules": [
            "用户管理",
            "角色管理",
            "菜单管理",
            "部门管理",
            "岗位管理",
            "参数管理",
            "字典管理",
            "通知公告管理"
        ]
    }
    logger.info('获取系统信息成功')

    return ResponseUtil.success(data=system_info, msg='获取系统信息成功')


@system_controller.get(
    '/menu',
    summary='系统菜单列表',
    description='获取当前用户可见的菜单列表',
    response_model=DataResponseModel[list[MenuModel]],
    dependencies=[UserInterfaceAuthDependency('system:menu:list')],
)
async def get_system_menu(
    request: Request,
    menu_query: Annotated[MenuQueryModel, Query()],
    query_db: Annotated[AsyncSession, DBSessionDependency()],
    current_user: Annotated[CurrentUserModel, CurrentUserDependency()],
) -> Response:
    """
    获取系统菜单列表接口
    复用MenuService的get_menu_list_services方法
    """
    menu_query_result = await MenuService.get_menu_list_services(query_db, menu_query, current_user)
    logger.info('获取菜单列表成功')

    return ResponseUtil.success(data=menu_query_result)
