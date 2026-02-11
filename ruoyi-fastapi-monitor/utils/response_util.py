"""
响应工具类
提供统一的API响应格式
"""
from typing import Any, Optional, TypeVar
from fastapi import Response
from fastapi.responses import JSONResponse


T = TypeVar('T')


class ResponseUtil:
    """
    响应工具类，提供统一的API响应格式
    """
    
    @staticmethod
    def success(
        data: Any = None,
        msg: str = "操作成功",
        code: int = 200,
        headers: Optional[dict] = None
    ) -> Response:
        """
        成功响应
        
        :param data: 响应数据
        :param msg: 响应消息
        :param code: 响应代码
        :param headers: 响应头
        :return: JSON响应
        """
        response_data = {
            "code": code,
            "msg": msg,
            "success": True,
            "data": data
        }
        
        return JSONResponse(
            content=response_data,
            status_code=code,
            headers=headers
        )
    
    @staticmethod
    def failure(
        msg: str = "操作失败",
        code: int = 500,
        data: Any = None,
        headers: Optional[dict] = None
    ) -> Response:
        """
        失败响应
        
        :param msg: 响应消息
        :param code: 响应代码
        :param data: 响应数据
        :param headers: 响应头
        :return: JSON响应
        """
        response_data = {
            "code": code,
            "msg": msg,
            "success": False,
            "data": data
        }
        
        return JSONResponse(
            content=response_data,
            status_code=code if code in range(100, 600) else 500,
            headers=headers
        )
    
    @staticmethod
    def unauthorized(
        msg: str = "未授权访问",
        code: int = 401,
        headers: Optional[dict] = None
    ) -> Response:
        """
        未授权响应
        
        :param msg: 响应消息
        :param code: 响应代码
        :param headers: 响应头
        :return: JSON响应
        """
        return ResponseUtil.failure(msg=msg, code=code, headers=headers)
    
    @staticmethod
    def forbidden(
        msg: str = "无权限访问",
        code: int = 403,
        headers: Optional[dict] = None
    ) -> Response:
        """
        禁止访问响应
        
        :param msg: 响应消息
        :param code: 响应代码
        :param headers: 响应头
        :return: JSON响应
        """
        return ResponseUtil.failure(msg=msg, code=code, headers=headers)
    
    @staticmethod
    def not_found(
        msg: str = "资源不存在",
        code: int = 404,
        headers: Optional[dict] = None
    ) -> Response:
        """
        资源不存在响应
        
        :param msg: 响应消息
        :param code: 响应代码
        :param headers: 响应头
        :return: JSON响应
        """
        return ResponseUtil.failure(msg=msg, code=code, headers=headers)
    
    @staticmethod
    def bad_request(
        msg: str = "请求参数错误",
        code: int = 400,
        data: Any = None,
        headers: Optional[dict] = None
    ) -> Response:
        """
        请求参数错误响应
        
        :param msg: 响应消息
        :param code: 响应代码
        :param data: 响应数据
        :param headers: 响应头
        :return: JSON响应
        """
        return ResponseUtil.failure(msg=msg, code=code, data=data, headers=headers)
