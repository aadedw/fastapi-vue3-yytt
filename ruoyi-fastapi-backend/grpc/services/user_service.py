from typing import List

import grpc
from sqlalchemy.ext.asyncio import AsyncSession

from grpc.generated import user_service_pb2, user_service_pb2_grpc
from module_admin.service.user_service import UserService as UserServiceImpl
from module_admin.entity.vo.user_vo import UserPageQueryModel
from config.get_db import get_db


class UserService(user_service_pb2_grpc.UserServiceServicer):
    """
    用户服务gRPC实现
    """
    
    async def GetUserList(self, request: user_service_pb2.GetUserListRequest, context: grpc.aio.ServicerContext):
        """
        获取用户列表
        """
        try:
            # 获取数据库连接
            async with get_db() as db:
                # 构建查询参数
                query_model = UserPageQueryModel(
                    page_num=request.page,
                    page_size=request.page_size,
                    user_name=request.user_name,
                    nick_name=request.nick_name
                )
                
                # 调用业务逻辑
                result = await UserServiceImpl.get_user_list_services(db, query_model)
                
                # 构建响应
                users = []
                for user in result.items:
                    users.append(user_service_pb2.UserInfo(
                        user_id=user.user_id,
                        user_name=user.user_name,
                        nick_name=user.nick_name,
                        email=user.email,
                        phone_number=user.phonenumber,
                        avatar=user.avatar,
                        status=user.status
                    ))
                
                return user_service_pb2.GetUserListResponse(
                    total=result.total,
                    users=users
                )
        except Exception as e:
            await context.abort(grpc.StatusCode.INTERNAL, f"获取用户列表失败: {str(e)}")
    
    async def GetUserDetail(self, request: user_service_pb2.GetUserDetailRequest, context: grpc.aio.ServicerContext):
        """
        获取用户详情
        """
        try:
            # 获取数据库连接
            async with get_db() as db:
                # 调用业务逻辑
                result = await UserServiceImpl.get_user_detail_services(db, request.user_id)
                
                # 构建响应
                if result:
                    return user_service_pb2.GetUserDetailResponse(
                        user=user_service_pb2.UserInfo(
                            user_id=result.user_id,
                            user_name=result.user_name,
                            nick_name=result.nick_name,
                            email=result.email,
                            phone_number=result.phonenumber,
                            avatar=result.avatar,
                            status=result.status
                        )
                    )
                else:
                    await context.abort(grpc.StatusCode.NOT_FOUND, f"用户不存在: {request.user_id}")
        except Exception as e:
            await context.abort(grpc.StatusCode.INTERNAL, f"获取用户详情失败: {str(e)}")
    
    async def CreateUser(self, request: user_service_pb2.CreateUserRequest, context: grpc.aio.ServicerContext):
        """
        创建用户
        """
        try:
            # 获取数据库连接
            async with get_db() as db:
                # 构建用户信息
                from module_admin.entity.vo.user_vo import AddUserModel
                from utils.common_util import CamelCaseUtil
                
                user_data = {
                    "user_name": request.user.user_name,
                    "nick_name": request.user.nick_name,
                    "email": request.user.email,
                    "phonenumber": request.user.phone_number,
                    "avatar": request.user.avatar,
                    "status": request.user.status
                }
                
                user_model = AddUserModel(**CamelCaseUtil.transform_dict(user_data))
                
                # 调用业务逻辑
                result = await UserServiceImpl.add_user_services(db, user_model)
                
                # 构建响应
                return user_service_pb2.CreateUserResponse(
                    success=True,
                    user_id=result.data,
                    message="创建用户成功"
                )
        except Exception as e:
            await context.abort(grpc.StatusCode.INTERNAL, f"创建用户失败: {str(e)}")
