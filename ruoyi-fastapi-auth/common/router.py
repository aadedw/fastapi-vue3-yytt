import importlib
import os
from typing import Type

from fastapi import APIRouter, FastAPI

from common.apirouter import APIRouterPro
from utils.log_util import logger


class RouterUtil:
    """
    路由工具类
    """

    @classmethod
    def get_controllers(cls, module_path: str) -> list[str]:
        """
        获取指定模块下的所有控制器文件

        :param module_path: 模块路径
        :return: 控制器文件列表
        """
        # 获取模块所在目录的绝对路径
        module_dir = os.path.abspath(module_path)
        controllers = []
        
        # 遍历目录下的所有文件
        for filename in os.listdir(module_dir):
            # 只处理以_controller.py结尾的文件
            if filename.endswith('_controller.py') and os.path.isfile(os.path.join(module_dir, filename)):
                # 获取控制器模块名称（去除.py后缀）
                controller_name = filename[:-3]
                controllers.append(controller_name)
        
        return controllers


    @classmethod
    def get_router_name(cls, controller_name: str) -> str:
        """
        获取路由名称

        :param controller_name: 控制器名称
        :return: 路由名称
        """
        # 去除_controller后缀，将下划线命名转换为中划线命名
        router_name = controller_name[:-11].replace('_', '-')
        return router_name


    @classmethod
    def get_api_prefix(cls, module_name: str, router_name: str) -> str:
        """
        获取API前缀

        :param module_name: 模块名称
        :param router_name: 路由名称
        :return: API前缀
        """
        # 去除module_前缀
        module_name = module_name[7:]
        
        # 拼接API前缀
        api_prefix = f"/{module_name}/{router_name}"
        return api_prefix


    @classmethod
    def register_router(cls, app: FastAPI, module_path: str, module_name: str) -> None:
        """
        注册路由

        :param app: FastAPI实例
        :param module_path: 模块路径
        :param module_name: 模块名称
        :return:
        """
        # 获取模块下的所有控制器
        controllers = cls.get_controllers(module_path)
        
        # 遍历控制器并注册路由
        for controller_name in controllers:
            # 获取路由名称
            router_name = cls.get_router_name(controller_name)
            
            # 获取API前缀
            api_prefix = cls.get_api_prefix(module_name, router_name)
            
            # 导入控制器模块
            try:
                module = importlib.import_module(f"{module_name}.controller.{controller_name}")
                
                # 获取控制器类实例（假设控制器类名与模块名相同，首字母大写，去除_controller后缀）
                controller_class_name = controller_name[:-11].capitalize() + 'Controller'
                if hasattr(module, controller_class_name):
                    controller_class: Type = getattr(module, controller_class_name)
                    controller_instance = controller_class()
                    
                    # 获取路由器实例
                    router_attr_name = f"{controller_name[:-11]}_controller"
                    if hasattr(controller_instance, router_attr_name):
                        router: APIRouter = getattr(controller_instance, router_attr_name)
                        
                        # 注册路由
                        app.include_router(router, prefix=api_prefix, tags=[f"{module_name[7:].capitalize()}-{controller_name[:-11].capitalize()}"])
                        
                        logger.info(f"✅ 路由注册成功: {api_prefix} -> {controller_name}")
                    else:
                        # 如果没有找到控制器实例的路由属性，尝试直接从模块获取路由实例
                        if hasattr(module, controller_name):
                            router: APIRouter = getattr(module, controller_name)
                            app.include_router(router, prefix=api_prefix, tags=[f"{module_name[7:].capitalize()}-{controller_name[:-11].capitalize()}"])
                            logger.info(f"✅ 路由注册成功: {api_prefix} -> {controller_name}")
                        else:
                            logger.warning(f"⚠️  未找到路由实例: {controller_name}")
                else:
                    # 如果没有找到控制器类，尝试直接从模块获取路由实例
                    if hasattr(module, controller_name):
                        router: APIRouter = getattr(module, controller_name)
                        app.include_router(router, prefix=api_prefix, tags=[f"{module_name[7:].capitalize()}-{controller_name[:-11].capitalize()}"])
                        logger.info(f"✅ 路由注册成功: {api_prefix} -> {controller_name}")
                    else:
                        logger.warning(f"⚠️  未找到控制器类或路由实例: {controller_name}")
            except Exception as e:
                logger.error(f"❌ 路由注册失败: {controller_name} -> {e}")


def auto_register_routers(app: FastAPI) -> None:
    """
    自动注册所有路由

    :param app: FastAPI实例
    :return:
    """
    logger.info("开始自动注册路由...")
    
    # 获取当前文件所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 获取项目根目录
    project_root = os.path.abspath(os.path.join(current_dir, '..'))
    
    # 遍历项目根目录下的所有module_开头的目录
    for dirname in os.listdir(project_root):
        if dirname.startswith('module_') and os.path.isdir(os.path.join(project_root, dirname)):
            # 获取模块路径
            module_path = os.path.join(project_root, dirname, 'controller')
            
            # 检查控制器目录是否存在
            if os.path.exists(module_path):
                # 注册路由
                RouterUtil.register_router(app, module_path, dirname)
    
    logger.info("路由自动注册完成")