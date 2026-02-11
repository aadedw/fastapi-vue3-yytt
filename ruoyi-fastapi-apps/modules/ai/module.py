from typing import Optional

from shared.base import BaseModule, ModuleRegistry


class AIModule(BaseModule):
    def __init__(self):
        super().__init__(
            name='module_ai',
            version='1.0.0',
            description='AI大模型对话服务模块'
        )

    def register_router(self) -> None:
        pass

    def registerMiddleware(self) -> None:
        pass

    def on_startup(self) -> None:
        print(f"[AI Module] Module {self.name} v{self.version} starting...")

    def on_shutdown(self) -> None:
        print(f"[AI Module] Module {self.name} shutdown")

    def get_health_info(self) -> dict:
        return {
            'name': self.name,
            'version': self.version,
            'description': self.description,
            'status': 'healthy'
        }


_ai_module: Optional[AIModule] = None


def get_ai_module() -> AIModule:
    global _ai_module
    if _ai_module is None:
        _ai_module = AIModule()
        registry = ModuleRegistry()
        registry.register(_ai_module)
    return _ai_module


def create_ai_module() -> AIModule:
    return get_ai_module()
