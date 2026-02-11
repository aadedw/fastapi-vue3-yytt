"""
模块基类 - 所有业务模块的父类
"""
from abc import ABC, abstractmethod
from fastapi import FastAPI
from typing import Optional


class BaseModule(ABC):
    """
    业务模块基类
    
    职责：
    1. 定义模块标准接口
    2. 规范模块注册流程
    3. 统一模块生命周期管理
    """
    
    def __init__(self, name: str, version: str = '1.0.0', description: str = ''):
        self.name = name
        self.version = version
        self.description = description
        self._app: Optional[FastAPI] = None
        self._enabled = True
    
    @property
    def app(self) -> FastAPI:
        """获取模块关联的FastAPI应用"""
        return self._app
    
    @app.setter
    def app(self, value: FastAPI):
        """设置模块关联的FastAPI应用"""
        self._app = value
    
    @property
    def enabled(self) -> bool:
        """模块是否启用"""
        return self._enabled
    
    @enabled.setter
    def enabled(self, value: bool):
        """设置模块启用状态"""
        self._enabled = value
    
    @abstractmethod
    def register_router(self) -> None:
        """
        注册模块路由
        子类必须实现此方法注册API路由
        """
        pass
    
    @abstractmethod
    def registerMiddleware(self) -> None:
        """
        注册模块中间件
        子类必须实现此方法配置中间件
        """
        pass
    
    def on_startup(self) -> None:
        """
        服务启动时执行
        可选重写：初始化数据库连接、缓存等
        """
        pass
    
    def on_shutdown(self) -> None:
        """
        服务关闭时执行
        可选重写：清理资源、关闭连接等
        """
        pass
    
    def get_health_info(self) -> dict:
        """
        获取模块健康状态
        可选重写：自定义健康检查逻辑
        """
        return {
            'name': self.name,
            'version': self.version,
            'status': 'healthy'
        }


class ModuleRegistry:
    """
    模块注册中心 - 管理所有已注册的模块
    """
    
    _instance = None
    _modules: dict[str, BaseModule] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def register(self, module: BaseModule) -> None:
        """
        注册模块
        
        :param module: 模块实例
        """
        if module.name in self._modules:
            raise ValueError(f"模块 {module.name} 已注册")
        self._modules[module.name] = module
    
    def get(self, name: str) -> Optional[BaseModule]:
        """
        获取指定模块
        
        :param name: 模块名称
        :return: 模块实例
        """
        return self._modules.get(name)
    
    def list_modules(self) -> list[BaseModule]:
        """
        列出所有已注册的模块
        
        :return: 模块列表
        """
        return list(self._modules.values())
    
    def list_enabled(self) -> list[BaseModule]:
        """
        列出所有已启用的模块
        
        :return: 已启用模块列表
        """
        return [m for m in self._modules.values() if m.enabled]
    
    def get_health_info(self) -> list[dict]:
        """
        获取所有模块的健康状态
        
        :return: 健康信息列表
        """
        return [m.get_health_info() for m in self._modules.values()]


def get_module_registry() -> ModuleRegistry:
    """获取模块注册中心单例"""
    return ModuleRegistry()
