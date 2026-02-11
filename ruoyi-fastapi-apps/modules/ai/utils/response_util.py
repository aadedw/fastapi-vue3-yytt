from collections.abc import Mapping
from datetime import datetime
from typing import Any, Optional

from fastapi import status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, Response, StreamingResponse
from pydantic import BaseModel
from starlette.background import BackgroundTask


class ResponseUtil:
    @classmethod
    def success(
        cls,
        msg: str = '操作成功',
        data: Optional[Any] = None,
        rows: Optional[Any] = None,
        dict_content: Optional[dict] = None,
        model_content: Optional[BaseModel] = None,
        headers: Optional[Mapping[str, str]] = None,
        media_type: Optional[str] = None,
        background: Optional[BackgroundTask] = None,
    ) -> Response:
        result = {'code': 200, 'msg': msg}
        if data is not None:
            result['data'] = data
        if rows is not None:
            result['rows'] = rows
        if dict_content is not None:
            result.update(dict_content)
        if model_content is not None:
            result.update(model_content.model_dump(by_alias=True))
        result.update({'success': True, 'time': datetime.now()})
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=jsonable_encoder(result),
            headers=headers,
            media_type=media_type,
            background=background,
        )

    @classmethod
    def failure(
        cls,
        msg: str = '操作失败',
        data: Optional[Any] = None,
        code: int = 500,
        status_code: int = status.HTTP_200_OK,
        headers: Optional[Mapping[str, str]] = None,
        background: Optional[BackgroundTask] = None,
    ) -> Response:
        result = {'code': code, 'msg': msg}
        if data is not None:
            result['data'] = data
        result.update({'success': False, 'time': datetime.now()})
        return JSONResponse(
            status_code=status_code,
            content=jsonable_encoder(result),
            headers=headers,
            background=background,
        )

    @classmethod
    def bad_request(
        cls,
        msg: str = '请求参数错误',
        data: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        background: Optional[BackgroundTask] = None,
    ) -> Response:
        return cls.failure(
            msg=msg,
            data=data,
            code=400,
            status_code=status.HTTP_400_BAD_REQUEST,
            headers=headers,
            background=background,
        )

    @classmethod
    def unauthorized(
        cls,
        msg: str = '未授权访问',
        data: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        background: Optional[BackgroundTask] = None,
    ) -> Response:
        return cls.failure(
            msg=msg,
            data=data,
            code=401,
            status_code=status.HTTP_401_UNAUTHORIZED,
            headers=headers,
            background=background,
        )

    @classmethod
    def forbidden(
        cls,
        msg: str = '禁止访问',
        data: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        background: Optional[BackgroundTask] = None,
    ) -> Response:
        return cls.failure(
            msg=msg,
            data=data,
            code=403,
            status_code=status.HTTP_403_FORBIDDEN,
            headers=headers,
            background=background,
        )

    @classmethod
    def not_found(
        cls,
        msg: str = '资源不存在',
        data: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        background: Optional[BackgroundTask] = None,
    ) -> Response:
        return cls.failure(
            msg=msg,
            data=data,
            code=404,
            status_code=status.HTTP_404_NOT_FOUND,
            headers=headers,
            background=background,
        )

    @classmethod
    def internal_error(
        cls,
        msg: str = '服务器内部错误',
        data: Optional[Any] = None,
        headers: Optional[Mapping[str, str]] = None,
        background: Optional[BackgroundTask] = None,
    ) -> Response:
        return cls.failure(
            msg=msg,
            data=data,
            code=500,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            headers=headers,
            background=background,
        )

    @classmethod
    def stream(
        cls,
        generator,
        media_type: str = 'text/event-stream',
        headers: Optional[Mapping[str, str]] = None,
    ) -> StreamingResponse:
        return StreamingResponse(
            generator,
            media_type=media_type,
            headers=headers,
        )
