import grpc
from grpc.generated import user_service_pb2, user_service_pb2_grpc
from config.env import AppConfig, ConsulConfig
from common.consul.consul_util import ConsulUtil


class UserGrpcClient:
    """
    用户服务gRPC客户端
    """
    
    def __init__(self):
        self.channel = None
        self.stub = None
        self.service_name = "ruoyi-fastapi"  # 用户服务的名称
        
    def get_channel(self):
        """
        获取gRPC通道
        """
        try:
            if not self.channel or self.channel._closed:
                # 从Consul发现服务
                if ConsulConfig.consul_enabled:
                    instances = ConsulUtil.discover_service(
                        host=ConsulConfig.consul_host,
                        port=ConsulConfig.consul_port,
                        service_name=self.service_name
                    )
                    
                    if instances:
                        # 简单轮询选择一个实例
                        import random
                        instance = random.choice(instances)
                        server_address = f"{instance['ip']}:50051"  # gRPC默认端口
                    else:
                        # 使用默认地址
                        server_address = f"{AppConfig.app_host}:50051"
                else:
                    # 使用默认地址
                    server_address = f"{AppConfig.app_host}:50051"
                
                # 创建通道
                self.channel = grpc.insecure_channel(server_address)
                # 创建存根
                self.stub = user_service_pb2_grpc.UserServiceStub(self.channel)
                
            return self.stub
            
        except Exception as e:
            raise Exception(f"创建gRPC客户端失败: {e}")
    
    def close(self):
        """
        关闭gRPC通道
        """
        if self.channel:
            self.channel.close()
    
    def get_user_list(self, page=1, page_size=10, user_name="", nick_name=""):
        """
        获取用户列表
        """
        try:
            stub = self.get_channel()
            request = user_service_pb2.GetUserListRequest(
                page=page,
                page_size=page_size,
                user_name=user_name,
                nick_name=nick_name
            )
            response = stub.GetUserList(request)
            return response
        except Exception as e:
            raise Exception(f"调用获取用户列表gRPC接口失败: {e}")
    
    def get_user_detail(self, user_id):
        """
        获取用户详情
        """
        try:
            stub = self.get_channel()
            request = user_service_pb2.GetUserDetailRequest(user_id=user_id)
            response = stub.GetUserDetail(request)
            return response
        except Exception as e:
            raise Exception(f"调用获取用户详情gRPC接口失败: {e}")
    
    def create_user(self, user_info):
        """
        创建用户
        """
        try:
            stub = self.get_channel()
            user_proto = user_service_pb2.UserInfo(
                user_name=user_info.get("user_name"),
                nick_name=user_info.get("nick_name"),
                email=user_info.get("email"),
                phone_number=user_info.get("phone_number"),
                avatar=user_info.get("avatar"),
                status=user_info.get("status")
            )
            request = user_service_pb2.CreateUserRequest(user=user_proto)
            response = stub.CreateUser(request)
            return response
        except Exception as e:
            raise Exception(f"调用创建用户gRPC接口失败: {e}")


# 创建全局客户端实例
user_grpc_client = UserGrpcClient()
