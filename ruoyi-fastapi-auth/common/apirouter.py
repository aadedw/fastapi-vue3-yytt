from fastapi import APIRouter


class APIRouterPro(APIRouter):
    """
    扩展FastAPI的APIRouter，支持排序和更多功能
    """
    
    def __init__(self, order_num: int = 0, **kwargs):
        """
        初始化APIRouterPro
        
        :param order_num: 路由排序号，用于控制路由注册顺序
        :param kwargs: 传递给APIRouter的参数
        """
        super().__init__(**kwargs)
        self.order_num = order_num