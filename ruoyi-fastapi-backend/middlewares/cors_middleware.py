from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def add_cors_middleware(app: FastAPI) -> None:
    """
    添加跨域中间件

    :param app: FastAPI对象
    :return:
    """
    # 前端页面url
    origins = [
        'http://localhost:80',
        'http://127.0.0.1:80',
        'http://localhost:5173',
        'http://127.0.0.1:5173',
    ]

    # 后台api允许跨域
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        allow_headers=[
            'Content-Type', 
            'Authorization', 
            'X-User-Id', 
            'X-User-Name', 
            'X-Forwarded-For'
        ],
        expose_headers=['Content-Length', 'Content-Disposition'],
        max_age=86400,  # 预检请求结果缓存24小时
    )
