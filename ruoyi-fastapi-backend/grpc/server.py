import asyncio
import grpc
from grpc.aio import server
from grpc_health.v1 import health_pb2
from grpc_health.v1 import health_pb2_grpc
from grpc_health.v1.health import HealthServicer

from grpc.generated import user_service_pb2_grpc
from grpc.services.user_service import UserService
from config.env import AppConfig
from utils.log_util import logger


class HealthCheck(HealthServicer):
    """
    gRPC健康检查服务
    """
    
    async def Check(self, request, context):
        """
        健康检查
        """
        return health_pb2.HealthCheckResponse(
            status=health_pb2.HealthCheckResponse.SERVING
        )
    
    async def Watch(self, request, context):
        """
        健康检查监视
        """
        response = health_pb2.HealthCheckResponse(
            status=health_pb2.HealthCheckResponse.SERVING
        )
        await context.write(response)
        # 保持连接
        await context.done_writing()


class GrpcServerManager:
    """
    gRPC服务器管理器
    """
    
    def __init__(self):
        self.server = None
        self.port = 50051  # 默认gRPC端口
        
    async def start_server(self):
        """
        启动gRPC服务器
        """
        try:
            # 创建gRPC服务器
            self.server = server()
            
            # 注册健康检查服务
            health_pb2_grpc.add_HealthServicer_to_server(HealthCheck(), self.server)
            
            # 注册用户服务
            user_service_pb2_grpc.add_UserServiceServicer_to_server(UserService(), self.server)
            
            # 添加服务器端口
            listen_addr = f'[::]:{self.port}'
            self.server.add_insecure_port(listen_addr)
            
            # 启动服务器
            await self.server.start()
            logger.info(f'✅ gRPC服务器已启动，监听地址: {listen_addr}')
            
            # 保持服务器运行
            await self.server.wait_for_termination()
            
        except Exception as e:
            logger.error(f'❌ 启动gRPC服务器失败: {e}')
            raise
    
    async def stop_server(self):
        """
        停止gRPC服务器
        """
        if self.server:
            try:
                # 停止服务器，等待5秒
                await self.server.stop(5)
                logger.info('✅ gRPC服务器已停止')
            except Exception as e:
                logger.error(f'❌ 停止gRPC服务器失败: {e}')


# 全局gRPC服务器管理器实例
grpc_server_manager = GrpcServerManager()


async def start_grpc_server():
    """
    启动gRPC服务器的协程函数
    """
    await grpc_server_manager.start_server()


async def stop_grpc_server():
    """
    停止gRPC服务器的协程函数
    """
    await grpc_server_manager.stop_server()
