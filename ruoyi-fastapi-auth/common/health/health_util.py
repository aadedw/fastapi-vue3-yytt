import time
from typing import Dict, Any
from fastapi import Request


async def default_health_check_handler(request: Request) -> Dict[str, Any]:
    """
    默认健康检查处理器

    :param request: FastAPI请求对象
    :return: 健康检查结果
    """
    return {
        "status": "UP",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "service": "ruoyi-fastapi-auth",
        "path": request.url.path,
        "method": request.method
    }


class HealthChecker:
    """
    健康检查器
    """
    
    def __init__(self):
        self.checks = []
    
    def add_check(self, check_func):
        """
        添加健康检查函数
        
        :param check_func: 健康检查函数，应返回bool或Dict[str, Any]
        """
        self.checks.append(check_func)
    
    async def run_checks(self, request: Request) -> Dict[str, Any]:
        """
        运行所有健康检查
        
        :param request: FastAPI请求对象
        :return: 健康检查结果
        """
        result = await default_health_check_handler(request)
        result["checks"] = {}
        
        for check in self.checks:
            try:
                check_result = await check()
                result["checks"][check.__name__] = check_result
            except Exception as e:
                result["checks"][check.__name__] = {"status": "DOWN", "error": str(e)}
        
        # 检查是否所有检查都通过
        all_up = all(check.get("status", True) == "UP" if isinstance(check, dict) else check 
                     for check in result["checks"].values())
        result["status"] = "UP" if all_up else "DOWN"
        
        return result


# 创建全局健康检查器实例
health_checker = HealthChecker()