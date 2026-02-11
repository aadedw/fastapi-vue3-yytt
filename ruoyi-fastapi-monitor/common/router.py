"""
路由工具类
提供统一的API路由定义方式
"""
from typing import Any, Callable, List, Optional, TypeVar
from fastapi import APIRouter, Depends
from fastapi.routing import APIRoute


T = TypeVar('T')


class APIRouterPro(APIRouter):
    """
    增强版APIRouter，支持路由排序和统一依赖
    """
    
    def __init__(
        self,
        prefix: str = '',
        tags: Optional[List[str]] = None,
        dependencies: Optional[List[Depends]] = None,
        default_response_class: Any = None,
        responses: Optional[dict] = None,
        callbacks: Optional[List[APIRoute]] = None,
        routes: Optional[List[APIRoute]] = None,
        redirect_slashes: bool = True,
        default: Optional[Callable[..., Any]] = None,
        dependencies_for_all_routes: Optional[List[Depends]] = None,
        generate_unique_id_function: Optional[Callable[[APIRoute], str]] = None,
        order_num: int = 0,
    ):
        """
        初始化增强版APIRouter
        
        :param prefix: 路由前缀
        :param tags: 路由标签
        :param dependencies: 路由依赖
        :param default_response_class: 默认响应类
        :param responses: 响应定义
        :param callbacks: 回调路由
        :param routes: 路由列表
        :param redirect_slashes: 是否重定向斜杠
        :param default: 默认路由处理函数
        :param dependencies_for_all_routes: 所有路由的依赖
        :param generate_unique_id_function: 生成唯一ID的函数
        :param order_num: 路由排序号，用于文档展示顺序
        """
        # 将dependencies_for_all_routes合并到dependencies中
        if dependencies_for_all_routes:
            if dependencies:
                dependencies.extend(dependencies_for_all_routes)
            else:
                dependencies = dependencies_for_all_routes
        
        # 构建父类构造函数的参数
        super_kwargs = {
            'prefix': prefix,
            'tags': tags,
            'dependencies': dependencies,
            'default_response_class': default_response_class,
            'responses': responses,
            'callbacks': callbacks,
            'routes': routes,
            'redirect_slashes': redirect_slashes,
            'default': default
        }
        
        # 只有在generate_unique_id_function不是None时才添加该参数
        if generate_unique_id_function is not None:
            super_kwargs['generate_unique_id_function'] = generate_unique_id_function
        
        super().__init__(**super_kwargs)
        
        # 添加路由排序号属性
        self.order_num = order_num
    
    def get(
        self,
        path: str,
        *, 
        summary: str = '',
        description: str = '',
        response_model: Any = None,
        status_code: int = 200,
        dependencies: Optional[List[Depends]] = None,
        tags: Optional[List[str]] = None,
        responses: Optional[dict] = None,
        deprecated: Optional[bool] = None,
        operation_id: Optional[str] = None,
        response_description: str = "Successful Response",
        responses_for_swagger: Optional[dict] = None,
        include_in_schema: Optional[bool] = True,
        **kwargs
    ):
        """
        GET请求装饰器
        
        :param path: 路由路径
        :param summary: 路由摘要
        :param description: 路由描述
        :param response_model: 响应模型
        :param status_code: 状态码
        :param dependencies: 路由依赖
        :param tags: 路由标签
        :param responses: 响应定义
        :param deprecated: 是否废弃
        :param operation_id: 操作ID
        :param response_description: 响应描述
        :param responses_for_swagger: Swagger响应定义
        :param include_in_schema: 是否包含在API文档中
        :param kwargs: 其他参数
        :return: 装饰器
        """
        return super().get(
            path,
            summary=summary,
            description=description,
            response_model=response_model,
            status_code=status_code,
            dependencies=dependencies,
            tags=tags,
            responses=responses,
            deprecated=deprecated,
            operation_id=operation_id,
            response_description=response_description,
            include_in_schema=include_in_schema,
            **kwargs
        )
    
    def post(
        self,
        path: str,
        *, 
        summary: str = '',
        description: str = '',
        response_model: Any = None,
        status_code: int = 201,
        dependencies: Optional[List[Depends]] = None,
        tags: Optional[List[str]] = None,
        responses: Optional[dict] = None,
        deprecated: Optional[bool] = None,
        operation_id: Optional[str] = None,
        response_description: str = "Successful Response",
        responses_for_swagger: Optional[dict] = None,
        include_in_schema: Optional[bool] = True,
        **kwargs
    ):
        """
        POST请求装饰器
        
        :param path: 路由路径
        :param summary: 路由摘要
        :param description: 路由描述
        :param response_model: 响应模型
        :param status_code: 状态码
        :param dependencies: 路由依赖
        :param tags: 路由标签
        :param responses: 响应定义
        :param deprecated: 是否废弃
        :param operation_id: 操作ID
        :param response_description: 响应描述
        :param responses_for_swagger: Swagger响应定义
        :param include_in_schema: 是否包含在API文档中
        :param kwargs: 其他参数
        :return: 装饰器
        """
        return super().post(
            path,
            summary=summary,
            description=description,
            response_model=response_model,
            status_code=status_code,
            dependencies=dependencies,
            tags=tags,
            responses=responses,
            deprecated=deprecated,
            operation_id=operation_id,
            response_description=response_description,
            include_in_schema=include_in_schema,
            **kwargs
        )
    
    def put(
        self,
        path: str,
        *, 
        summary: str = '',
        description: str = '',
        response_model: Any = None,
        status_code: int = 200,
        dependencies: Optional[List[Depends]] = None,
        tags: Optional[List[str]] = None,
        responses: Optional[dict] = None,
        deprecated: Optional[bool] = None,
        operation_id: Optional[str] = None,
        response_description: str = "Successful Response",
        responses_for_swagger: Optional[dict] = None,
        include_in_schema: Optional[bool] = True,
        **kwargs
    ):
        """
        PUT请求装饰器
        
        :param path: 路由路径
        :param summary: 路由摘要
        :param description: 路由描述
        :param response_model: 响应模型
        :param status_code: 状态码
        :param dependencies: 路由依赖
        :param tags: 路由标签
        :param responses: 响应定义
        :param deprecated: 是否废弃
        :param operation_id: 操作ID
        :param response_description: 响应描述
        :param responses_for_swagger: Swagger响应定义
        :param include_in_schema: 是否包含在API文档中
        :param kwargs: 其他参数
        :return: 装饰器
        """
        return super().put(
            path,
            summary=summary,
            description=description,
            response_model=response_model,
            status_code=status_code,
            dependencies=dependencies,
            tags=tags,
            responses=responses,
            deprecated=deprecated,
            operation_id=operation_id,
            response_description=response_description,
            include_in_schema=include_in_schema,
            **kwargs
        )
    
    def delete(
        self,
        path: str,
        *, 
        summary: str = '',
        description: str = '',
        response_model: Any = None,
        status_code: int = 204,
        dependencies: Optional[List[Depends]] = None,
        tags: Optional[List[str]] = None,
        responses: Optional[dict] = None,
        deprecated: Optional[bool] = None,
        operation_id: Optional[str] = None,
        response_description: str = "Successful Response",
        responses_for_swagger: Optional[dict] = None,
        include_in_schema: Optional[bool] = True,
        **kwargs
    ):
        """
        DELETE请求装饰器
        
        :param path: 路由路径
        :param summary: 路由摘要
        :param description: 路由描述
        :param response_model: 响应模型
        :param status_code: 状态码
        :param dependencies: 路由依赖
        :param tags: 路由标签
        :param responses: 响应定义
        :param deprecated: 是否废弃
        :param operation_id: 操作ID
        :param response_description: 响应描述
        :param responses_for_swagger: Swagger响应定义
        :param include_in_schema: 是否包含在API文档中
        :param kwargs: 其他参数
        :return: 装饰器
        """
        return super().delete(
            path,
            summary=summary,
            description=description,
            response_model=response_model,
            status_code=status_code,
            dependencies=dependencies,
            tags=tags,
            responses=responses,
            deprecated=deprecated,
            operation_id=operation_id,
            response_description=response_description,
            include_in_schema=include_in_schema,
            **kwargs
        )
