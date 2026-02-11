# RuoYi-Vue3-FastAPI Apps 模块结构与开发规范

## 一、项目概述

`ruoyi-fastapi-apps` 是基于 FastAPI 的业务微服务模块集合，采用模块化架构设计，支持独立部署和 Consul 服务注册发现。所有业务模块遵循统一的文件结构规范，便于维护和扩展。

## 二、目录结构

```
ruoyi-fastapi-apps/
├── app.py                    # 应用启动入口，Consul服务注册
├── modules/                  # 业务模块目录
│   └── ai/                   # AI大模型业务模块（示例）
│       ├── __init__.py       # 模块初始化，导出控制器
│       ├── module.py         # 模块注册与配置
│       ├── controller/       # 接口层：API路由定义
│       │   ├── __init__.py
│       │   └── ai_controller.py  # AI对话接口实现
│       ├── service/          # 服务层：业务逻辑处理
│       │   ├── __init__.py
│       │   └── ai_service.py     # AI服务核心逻辑
│       ├── entity/           # 实体层：数据模型定义
│       │   ├── __init__.py
│       │   └── vo/
│       │       ├── __init__.py
│       │       └── ai_vo.py      # AI相关请求/响应VO
│       ├── common/           # 公共组件：路由/响应模型
│       │   ├── __init__.py
│       │   ├── router.py     # 扩展路由类（APIRouterPro）
│       │   └── vo.py         # 统一响应模型
│       └── utils/            # 工具层：日志/响应工具
│           ├── __init__.py
│           ├── log_util.py   # 日志封装
│           └── response_util.py # 响应封装工具
├── shared/                   # 共享组件：全模块复用
│   ├── __init__.py
│   ├── base/                 # 基础框架组件
│   │   ├── __init__.py       # 导出BaseModule、ModuleRegistry
│   │   └── module.py         # 模块基类与注册机制
│   └── config/               # 配置管理组件
│       ├── __init__.py       # 导出所有配置类
│       ├── env.py            # 环境配置加载（Pydantic Settings）
│       └── ai_settings.py    # AI模块配置类
├── extensions/               # 扩展组件：外部能力集成
│   ├── __init__.py
│   └── consul_client.py      # Consul服务注册发现客户端
├── .env.dev                  # 开发环境配置
├── .env.prod                 # 生产环境配置
├── requirements.txt          # Python依赖
└── Dockerfile                # 容器化部署配置
```

## 三、层级职责说明

### 3.1 业务模块（modules/）

业务模块存放于 `modules/` 目录下，采用独立子目录命名。每个模块是一个独立的业务域，可独立部署为微服务。

| 目录/文件 | 职责 | 说明 |
|-----------|------|------|
| `app.py` | 启动入口 | 初始化 FastAPI 应用，注册路由，集成 Consul（位于根目录） |
| `modules/ai/` | AI模块 | AI大模型对话业务模块 |
| `modules/xxx/` | 业务模块 | xxx 为模块名，如 order、user 等 |
| `shared/` | 共享组件 | 全模块复用的基础组件和配置 |
| `extensions/` | 扩展组件 | 外部系统集成（Consul、Redis等） |
| `.env.dev` | 开发配置 | 开发环境变量，包含 Consul、服务、AI模型等配置 |
| `.env.prod` | 生产配置 | 生产环境变量，与开发配置结构一致 |
| `modules/ai/service/` | 服务层 | AI对话核心业务逻辑，调用外部AI模型和后端服务 |
| `modules/ai/entity/` | 实体层 | AI模块请求/响应数据模型（VO） |
| `modules/ai/common/` | 公共组件 | 路由扩展、响应模型等通用组件 |
| `modules/ai/utils/` | 工具层 | 日志、响应工具等辅助函数 |
| `shared/config/ai_settings.py` | AI配置 | AI模块配置类，管理AI模型参数 |

### 3.2 共享组件（shared）

所有业务模块共享的基础组件，确保代码复用和一致性。

| 目录/文件 | 职责 | 说明 |
|-----------|------|------|
| `base/module.py` | 模块框架 | 定义 BaseModule 基类和 ModuleRegistry 注册机制 |
| `config/env.py` | 配置管理 | 使用 Pydantic BaseSettings 加载环境变量 |
| `config/__init__.py` | 统一导出 | 集中导出所有配置类，便于引用 |

### 3.3 扩展组件（extensions）

集成外部系统能力的客户端或适配器。

| 目录/文件 | 职责 | 说明 |
|-----------|------|------|

| `consul_client.py` | 服务发现 | Consul 服务注册、发现、健康检查 |

## 四、新增业务模块指南

新增业务模块需遵循以下6个核心步骤，确保与现有架构保持一致：

### 4.1 创建模块目录结构

基于AI模块模板创建新模块目录结构：

```bash
# 复制AI模块作为新模块模板
cp -r /home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/modules/ai /home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/modules/xxx
```

### 4.2 定义数据模型

使用Pydantic定义请求/响应数据结构：

```python
# modules/xxx/entity/vo/xxx_vo.py
from pydantic import BaseModel, Field, validator
from typing import Optional, List

class XXXRequest(BaseModel):
    """XXX请求模型"""
    content: str = Field(..., description='请求内容', min_length=1, max_length=5000)
    param: Optional[str] = Field(default=None, description='额外参数')
    
    @validator('content')
    def validate_content(cls, v):
        """验证请求内容"""
        if not v.strip():
            raise ValueError('请求内容不能为空')
        return v

class XXXResponse(BaseModel):
    """XXX响应模型"""
    result: str = Field(..., description='处理结果')
    process_id: str = Field(..., description='处理ID')
    status: str = Field(..., description='处理状态', regex='^(success|failed)$')
```

### 4.3 实现服务层逻辑

封装核心业务处理流程：

```python
# modules/xxx/service/xxx_service.py
import aiohttp
from typing import Optional

from ..utils.log_util import logger
from ..entity.vo.xxx_vo import XXXRequest
from shared.config.env import BaseSettings
from functools import lru_cache

# 定义配置类
class XXXSettings(BaseSettings):
    """XXX服务配置类"""
    xxx_api_key: str = Field(..., description='XXX服务API密钥')
    xxx_endpoint: str = Field(..., description='XXX服务API地址')
    xxx_timeout: int = Field(default=30, description='请求超时时间')
    xxx_model_name: str = Field(default='default-model', description='使用的模型名称')


@lru_cache()
def get_xxx_settings() -> XXXSettings:
    """获取XXX配置单例"""
    return XXXSettings()


# 配置实例
XXXConfig = get_xxx_settings()

class XXXService:
    """XXX服务实现"""
    
    async def process_content(self, request: XXXRequest) -> dict:
        """处理XXX业务逻辑"""
        logger.info(f'收到XXX请求: {request.content[:50]}...')
        
        try:
            # 1. 参数验证与预处理
            processed_input = self._preprocess_input(request.content)
            
            # 2. 调用外部服务或数据库操作
            external_result = await self._call_external_service(processed_input)
            
            # 3. 结果处理与转换
            final_result = self._postprocess_result(external_result)
            
            # 4. 生成响应
            return {
                "result": final_result,
                "process_id": f"xxx_{id(processed_input)}",
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f'处理XXX请求异常: {e}')
            raise
    
    def _preprocess_input(self, content: str) -> str:
        """预处理输入内容"""
        return content.strip()
    
    async def _call_external_service(self, input_data: str) -> dict:
        """调用外部服务"""
        # 实际实现：调用外部API或服务
        headers = {
            'Authorization': f'Bearer {XXXConfig.xxx_api_key}',
            'Content-Type': 'application/json',
        }
        
        payload = {
            'content': input_data,
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                XXXConfig.xxx_endpoint,
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=XXXConfig.xxx_timeout)
            ) as response:
                result = await response.json()
                if 'error' in result:
                    raise Exception(f'外部服务调用失败: {result["error"].get("message", "未知错误")}')
                return result
    
    def _postprocess_result(self, external_result: dict) -> str:
        """后处理结果"""
        # 实际实现：结果处理逻辑
        return external_result.get("result", "")
```

### 4.4 创建控制器接口

定义RESTful API路由：

```python
# modules/xxx/controller/xxx_controller.py
from fastapi import Request, Response
from fastapi.responses import StreamingResponse

from ..common.router import APIRouterPro
from ..entity.vo.xxx_vo import XXXRequest
from ..service.xxx_service import XXXService
from ..utils.log_util import logger
from ..utils.response_util import ResponseUtil

# 创建路由实例
xxx_controller = APIRouterPro(prefix='/xxx', tags=['XXX模块'])

@xxx_controller.post('/process', summary='处理XXX请求')
async def process_xxx(request: Request, process_request: XXXRequest) -> Response:
    """处理XXX业务请求接口"""
    try:
        logger.info(f'处理XXX请求: {process_request.content[:50]}...')
        
        # 调用服务层处理业务逻辑
        result = await XXXService().process_content(process_request)
        
        logger.info(f'XXX请求处理完成')
        return ResponseUtil.success(data=result, msg='处理成功')
    
    except Exception as e:
        logger.exception(f'XXX请求处理异常: {e}')
        return ResponseUtil.failure(msg=f'处理失败: {str(e)}')
```

### 4.5 注册模块到应用

在app.py中集成模块：

```python
# app.py
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info(f'🚀 应用启动中...')
    
    # 注册XXX模块
    from modules.xxx.module import create_xxx_module
    xxx_module = create_xxx_module()
    xxx_module.app = app
    xxx_module.on_startup()
    
    # 注册路由
    from modules.xxx import xxx_controller
    app.include_router(xxx_controller)
    
    # 服务注册到Consul（如果需要）
    if ConsulConfig.consul_enabled:
        await consul_client.register_service(app)
        logger.info(f'✅ 服务已注册到Consul')
    
    yield
    
    logger.info(f'🔒 应用关闭中...')
    # 关闭模块
    xxx_module.on_shutdown()
```

### 4.6 配置环境变量

更新服务配置信息：

```bash
# .env.dev
# 通用服务配置
SERVICE_NAME=xxx-service
SERVICE_ID=xxx-service-001
SERVICE_HOST=0.0.0.0
SERVICE_PORT=8000

# Consul配置
CONSUL_ENABLED=true
CONSUL_HOST=localhost
CONSUL_PORT=8500

# XXX模块特定配置
XXX_API_KEY=your_api_key
XXX_API_ENDPOINT=http://localhost:8080/xxx
XXX_TIMEOUT=30
```

## 五、新增微服务的操作步骤

### 5.1 微服务与模块的区别

在本架构中，**模块**和**微服务**是两个不同的概念：

- **模块（Module）**：是`apps`微服务内部的业务组件，位于`modules/`目录下，共享同一个应用入口和配置，如第四章所述
- **微服务（Microservice）**：是独立的应用程序，拥有自己的应用入口、配置管理、服务注册和部署流程，可独立运行和扩展

本章将介绍如何基于现有架构创建一个全新的独立微服务。

### 5.2 新增微服务的开发流程

创建新微服务需遵循以下8个标准化步骤：

1. **创建微服务目录结构**
2. **初始化Python项目与依赖**
3. **配置环境变量管理**
4. **实现基础框架组件**
5. **创建业务功能模块**
6. **实现服务注册与发现**
7. **配置容器化部署**
8. **测试与验证**

### 5.3 详细开发步骤

#### 步骤1：创建微服务目录结构

创建独立的微服务目录，完整目录结构如下：

```bash
# 创建微服务根目录
mkdir -p /home/zyzyz/RuoYi-Vue3-FastAPI/xxx-service
cd /home/zyzyz/RuoYi-Vue3-FastAPI/xxx-service

# 创建微服务内部目录结构
mkdir -p modules entity service controller utils shared config extensions

# 创建环境配置文件
touch .env.dev .env.prod

# 创建核心文件
touch app.py requirements.txt Dockerfile
```

微服务目录结构说明：

```
xxx-service/
├── app.py                    # 微服务应用入口
├── modules/                  # 业务模块目录
├── entity/                   # 数据模型定义
├── service/                  # 业务逻辑层
├── controller/               # API控制器层
├── utils/                    # 工具函数
├── shared/                   # 共享组件
├── config/                   # 配置管理
├── extensions/               # 外部集成（如Consul客户端）
├── .env.dev                  # 开发环境配置
├── .env.prod                 # 生产环境配置
├── requirements.txt          # Python依赖
└── Dockerfile                # 容器化部署配置
```

#### 步骤2：初始化Python项目与依赖

创建`requirements.txt`文件，包含微服务所需的核心依赖：

```bash
# requirements.txt
fastapi>=0.100.0
uvicorn>=0.22.0
aiohttp>=3.8.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-consul2>=0.1.5
python-dotenv>=1.0.0
logging>=0.5.1.2
```

安装依赖：

```bash
pip install -r requirements.txt
```

#### 步骤3：配置环境变量管理

创建配置管理文件，使用Pydantic Settings加载环境变量：

```python
# config/env.py
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class BaseAppSettings(BaseSettings):
    """基础应用配置"""
    service_name: str = "xxx-service"
    service_id: str = "xxx-service-001"
    service_host: str = "0.0.0.0"
    service_port: int = 9200
    debug: bool = True
    
    class Config:
        env_file = ".env.dev"
        env_file_encoding = "utf-8"
        case_sensitive = False


class ConsulSettings(BaseSettings):
    """Consul配置"""
    consul_enabled: bool = True
    consul_host: str = "localhost"
    consul_port: int = 8500
    consul_service_tag: str = "xxx-service"
    consul_health_check_path: str = "/api/xxx/health"
    
    class Config:
        env_file = ".env.dev"
        env_file_encoding = "utf-8"
        case_sensitive = False


class XXXServiceSettings(BaseSettings):
    """XXX服务特定配置"""
    xxx_api_key: str = "your_api_key"
    xxx_endpoint: str = "http://localhost:8080/xxx"
    xxx_timeout: int = 30
    xxx_model_name: str = "default-model"
    
    class Config:
        env_file = ".env.dev"
        env_file_encoding = "utf-8"
        case_sensitive = False


# 配置单例获取函数
@lru_cache()
def get_app_settings() -> BaseAppSettings:
    """获取应用配置单例"""
    return BaseAppSettings()


@lru_cache()
def get_consul_settings() -> ConsulSettings:
    """获取Consul配置单例"""
    return ConsulSettings()


@lru_cache()
def get_xxx_settings() -> XXXServiceSettings:
    """获取XXX服务配置单例"""
    return XXXServiceSettings()


# 配置实例
AppConfig = get_app_settings()
ConsulConfig = get_consul_settings()
XXXConfig = get_xxx_settings()
```

创建环境配置文件：

```bash
# .env.dev
# 基础应用配置
SERVICE_NAME=xxx-service
SERVICE_ID=xxx-service-001
SERVICE_HOST=0.0.0.0
SERVICE_PORT=9200
DEBUG=true

# Consul配置
CONSUL_ENABLED=true
CONSUL_HOST=localhost
CONSUL_PORT=8500
CONSUL_SERVICE_TAG=xxx-service
CONSUL_HEALTH_CHECK_PATH=/api/xxx/health

# XXX服务配置
XXX_API_KEY=your_api_key
XXX_ENDPOINT=http://localhost:8080/xxx
XXX_TIMEOUT=30
XXX_MODEL_NAME=default-model
```

#### 步骤4：实现基础框架组件

创建基础框架组件，包括模块管理、路由扩展等：

```python
# shared/base/module.py
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


class BaseModule:
    """模块基类 - 定义模块生命周期"""
    
    def __init__(self, name: str, version: str, description: str):
        self.name = name
        self.version = version
        self.description = description
        self.app = None
    
    def on_startup(self) -> None:
        """模块启动钩子"""
        logger.info(f"[Module] {self.name} v{self.version} starting...")
    
    def on_shutdown(self) -> None:
        """模块关闭钩子"""
        logger.info(f"[Module] {self.name} shutdown")
    
    def register_router(self) -> None:
        """注册路由"""
        pass
    
    def get_health_info(self) -> dict:
        """获取模块健康信息"""
        return {
            'name': self.name,
            'version': self.version,
            'description': self.description,
            'status': 'healthy'
        }


class ModuleRegistry:
    """模块注册表"""
    
    def __init__(self):
        self._modules: List[BaseModule] = []
    
    def register(self, module: BaseModule) -> None:
        """注册模块"""
        if module not in self._modules:
            self._modules.append(module)
            logger.info(f"[Registry] Registered module: {module.name}")
    
    def unregister(self, module: BaseModule) -> None:
        """注销模块"""
        if module in self._modules:
            self._modules.remove(module)
            logger.info(f"[Registry] Unregistered module: {module.name}")
    
    def get_modules(self) -> List[BaseModule]:
        """获取所有注册的模块"""
        return self._modules


# 全局模块注册表
_global_registry = None


def get_module_registry() -> ModuleRegistry:
    """获取全局模块注册表"""
    global _global_registry
    if _global_registry is None:
        _global_registry = ModuleRegistry()
    return _global_registry
```

创建路由扩展组件：

```python
# utils/router.py
from fastapi import APIRouter
from typing import Any, Dict


class APIRouterPro(APIRouter):
    """扩展路由类 - 提供额外功能"""
    
    def __init__(self, prefix: str = "", tags: list = None, **kwargs):
        super().__init__(prefix=prefix, tags=tags, **kwargs)
    
    def add_route(self, path: str, endpoint: Any, methods: list = None, **kwargs):
        """添加路由"""
        if methods is None:
            methods = ["GET"]
        
        for method in methods:
            self.add_api_route(
                path=path,
                endpoint=endpoint,
                methods=[method],
                **kwargs
            )
```

创建响应工具组件：

```python
# utils/response_util.py
from fastapi import Response
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional


class ResponseUtil:
    """响应工具类"""
    
    @staticmethod
    def success(data: Any = None, msg: str = "success") -> Response:
        """成功响应"""
        return JSONResponse(
            status_code=200,
            content={
                "code": 200,
                "msg": msg,
                "data": data
            }
        )
    
    @staticmethod
    def failure(code: int = 500, msg: str = "failure", data: Any = None) -> Response:
        """失败响应"""
        return JSONResponse(
            status_code=code,
            content={
                "code": code,
                "msg": msg,
                "data": data
            }
        )
```

#### 步骤5：创建业务功能模块

创建业务模块示例：

```bash
# 创建业务模块目录
mkdir -p /home/zyzyz/RuoYi-Vue3-FastAPI/xxx-service/modules/xxx
mkdir -p /home/zyzyz/RuoYi-Vue3-FastAPI/xxx-service/modules/xxx/controller
mkdir -p /home/zyzyz/RuoYi-Vue3-FastAPI/xxx-service/modules/xxx/service
mkdir -p /home/zyzyz/RuoYi-Vue3-FastAPI/xxx-service/modules/xxx/entity/vo
```

定义数据模型：

```python
# modules/xxx/entity/vo/xxx_vo.py
from pydantic import BaseModel, Field, validator
from typing import Optional, List


class XXXProcessRequest(BaseModel):
    """XXX处理请求模型"""
    content: str = Field(..., description='请求内容', min_length=1, max_length=5000)
    param: Optional[str] = Field(default=None, description='额外参数')
    
    @validator('content')
    def validate_content(cls, v):
        """验证请求内容"""
        if not v.strip():
            raise ValueError('请求内容不能为空')
        return v


class XXXProcessResponse(BaseModel):
    """XXX处理响应模型"""
    result: str = Field(..., description='处理结果')
    process_id: str = Field(..., description='处理ID')
    status: str = Field(..., description='处理状态', regex='^(success|failed)$')
```

实现服务层：

```python
# modules/xxx/service/xxx_service.py
import aiohttp
from typing import Optional, Dict
import logging

from ...config.env import XXXConfig

logger = logging.getLogger(__name__)


class XXXService:
    """XXX服务实现"""
    
    async def process_content(self, request: 'XXXProcessRequest') -> Dict[str, Any]:
        """处理XXX业务逻辑"""
        logger.info(f'收到XXX请求: {request.content[:50]}...')
        
        try:
            # 1. 参数验证与预处理
            processed_input = self._preprocess_input(request.content)
            
            # 2. 调用外部服务
            external_result = await self._call_external_service(processed_input)
            
            # 3. 结果处理与转换
            final_result = self._postprocess_result(external_result)
            
            # 4. 生成响应
            return {
                "result": final_result,
                "process_id": f"xxx_{id(processed_input)}",
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f'处理XXX请求异常: {e}')
            raise
    
    def _preprocess_input(self, content: str) -> str:
        """预处理输入内容"""
        return content.strip()
    
    async def _call_external_service(self, input_data: str) -> Dict[str, Any]:
        """调用外部服务"""
        headers = {
            'Authorization': f'Bearer {XXXConfig.xxx_api_key}',
            'Content-Type': 'application/json',
        }
        
        payload = {
            'content': input_data,
            'model': XXXConfig.xxx_model_name,
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                XXXConfig.xxx_endpoint,
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=XXXConfig.xxx_timeout)
            ) as response:
                result = await response.json()
                if 'error' in result:
                    raise Exception(f'外部服务调用失败: {result["error"].get("message", "未知错误")}')
                return result
    
    def _postprocess_result(self, external_result: Dict[str, Any]) -> str:
        """后处理结果"""
        return external_result.get("result", "")
```

创建API控制器：

```python
# modules/xxx/controller/xxx_controller.py
from fastapi import Request, Response

from ...utils.router import APIRouterPro
from ...utils.response_util import ResponseUtil
from ...modules.xxx.entity.vo.xxx_vo import XXXProcessRequest
from ...modules.xxx.service.xxx_service import XXXService
import logging

logger = logging.getLogger(__name__)

# 创建路由实例
xxx_controller = APIRouterPro(prefix='/api/xxx', tags=['XXX服务'])


@xxx_controller.post('/process', summary='处理XXX请求')
async def process_xxx(request: Request, process_request: XXXProcessRequest) -> Response:
    """处理XXX业务请求接口"""
    try:
        logger.info(f'处理XXX请求: {process_request.content[:50]}...')
        
        # 调用服务层处理业务逻辑
        result = await XXXService().process_content(process_request)
        
        logger.info(f'XXX请求处理完成')
        return ResponseUtil.success(data=result, msg='处理成功')
    
    except Exception as e:
        logger.exception(f'XXX请求处理异常: {e}')
        return ResponseUtil.failure(msg=f'处理失败: {str(e)}')


@xxx_controller.get('/health', summary='健康检查')
async def health_check(request: Request) -> Response:
    """微服务健康检查接口"""
    return ResponseUtil.success(data={'status': 'healthy'}, msg='服务正常')
```

创建模块注册文件：

```python
# modules/xxx/__init__.py
# 导出控制器
from .controller.xxx_controller import xxx_controller

# 导出服务
from .service.xxx_service import XXXService

# 导出数据模型
from .entity.vo.xxx_vo import XXXProcessRequest, XXXProcessResponse
```

#### 步骤6：实现服务注册与发现

创建Consul客户端组件：

```python
# extensions/consul_client.py
import consul
import logging
from typing import Dict, Any

from ..config.env import ConsulConfig, AppConfig

logger = logging.getLogger(__name__)


class ConsulClient:
    """Consul服务注册与发现客户端"""
    
    def __init__(self):
        """初始化Consul客户端"""
        self.consul_client = consul.Consul(
            host=ConsulConfig.consul_host,
            port=ConsulConfig.consul_port
        )
    
    async def register_service(self, app: Any) -> None:
        """注册服务到Consul"""
        if not ConsulConfig.consul_enabled:
            logger.info("Consul注册已禁用")
            return
        
        try:
            # 服务注册信息
            service = {
                'Name': AppConfig.service_name,
                'ID': AppConfig.service_id,
                'Address': AppConfig.service_host,
                'Port': AppConfig.service_port,
                'Tags': [ConsulConfig.consul_service_tag],
                'Check': {
                    'HTTP': f'http://{AppConfig.service_host}:{AppConfig.service_port}{ConsulConfig.consul_health_check_path}',
                    'Interval': '10s',
                    'Timeout': '5s',
                    'DeregisterCriticalServiceAfter': '60s'
                }
            }
            
            # 注册服务
            self.consul_client.agent.service.register(**service)
            logger.info(f'✅ 服务已注册到Consul: {AppConfig.service_name}')
        
        except Exception as e:
            logger.error(f'❌ Consul服务注册失败: {e}')
            raise
    
    async def deregister_service(self) -> None:
        """从Consul注销服务"""
        if not ConsulConfig.consul_enabled:
            logger.info("Consul注册已禁用")
            return
        
        try:
            self.consul_client.agent.service.deregister(AppConfig.service_id)
            logger.info(f'✅ 服务已从Consul注销: {AppConfig.service_name}')
        
        except Exception as e:
            logger.error(f'❌ Consul服务注销失败: {e}')
            raise
    
    def get_service(self, service_name: str) -> Dict[str, Any]:
        """根据服务名获取服务信息"""
        try:
            services = self.consul_client.catalog.service(service_name)[1]
            if services:
                return services[0]
            return None
        except Exception as e:
            logger.error(f'❌ 获取服务信息失败: {e}')
            raise


# 创建Consul客户端实例
consul_client = ConsulClient()
```

#### 步骤7：实现微服务应用入口

创建`app.py`作为微服务的应用入口：

```python
# app.py
from fastapi import FastAPI
from contextlib import asynccontextmanager
from typing import AsyncGenerator
import uvicorn
import logging

from config.env import AppConfig
from extensions.consul_client import consul_client
from modules.xxx import xxx_controller

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """应用生命周期管理"""
    logger.info(f'🚀 微服务启动中...')
    
    # 服务注册到Consul
    if AppConfig.debug:
        logger.info("开发模式下跳过Consul注册")
    else:
        await consul_client.register_service(app)
    
    yield
    
    # 服务从Consul注销
    if not AppConfig.debug:
        await consul_client.deregister_service()
    
    logger.info(f'👋 微服务已关闭')


# 创建FastAPI应用
app = FastAPI(
    title="XXX微服务",
    description="XXX微服务API文档",
    version="1.0.0",
    lifespan=lifespan
)

# 注册路由
app.include_router(xxx_controller)


if __name__ == "__main__":
    uvicorn.run(
        app="app:app",
        host=AppConfig.service_host,
        port=AppConfig.service_port,
        reload=AppConfig.debug
    )
```

#### 步骤8：配置容器化部署

创建Dockerfile：

```dockerfile
# Dockerfile
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 设置环境变量
ENV PYTHONUNBUFFERED=1

# 暴露端口
EXPOSE 9200

# 启动应用
CMD ["python", "app.py"]
```

创建Docker Compose配置（可选）：

```yaml
# docker-compose.yml
version: '3.8'

services:
  xxx-service:
    build: .
    ports:
      - "9200:9200"
    env_file:
      - .env.dev
    depends_on:
      - consul
    networks:
      - ruoyi-network

  consul:
    image: consul:1.15.0
    ports:
      - "8500:8500"
    networks:
      - ruoyi-network

networks:
  ruoyi-network:
    driver: bridge
```

#### 步骤9：测试与验证

启动微服务：

```bash
# 启动微服务
cd /home/zyzyz/RuoYi-Vue3-FastAPI/xxx-service
python app.py
```

测试API接口：

```bash
# 测试健康检查接口
curl http://localhost:9200/api/xxx/health

# 测试业务接口
curl -X POST http://localhost:9200/api/xxx/process \
  -H "Content-Type: application/json" \
  -d '{"content": "测试内容"}'
```

构建Docker镜像：

```bash
# 构建Docker镜像
docker build -t xxx-service:1.0.0 .

# 运行Docker容器
docker run -d -p 9200:9200 --env-file .env.dev xxx-service:1.0.0
```

### 5.4 微服务关键特性说明

| 特性 | 说明 | 实现方式 |
|------|------|----------|
| **独立性** | 独立部署、独立运行、独立扩展 | 独立目录结构、独立配置、独立应用入口 |
| **配置管理** | 环境变量隔离、配置热加载 | 使用Pydantic Settings和lru_cache实现配置管理 |
| **服务注册** | 自动注册到Consul服务发现中心 | 通过Consul客户端实现服务注册与注销 |
| **健康检查** | 提供健康检查接口 | 实现/health接口，Consul定期检查 |
| **容器化** | 支持Docker容器化部署 | 提供Dockerfile和Docker Compose配置 |
| **可扩展性** | 支持横向扩展和服务发现 | 通过Consul实现服务发现和负载均衡 |

## 六、AI模块详细说明

### 6.1 模块概述

AI模块是基于FastAPI开发的大模型对话服务，集成了外部AI模型（如通义千问），提供了完整的对话功能，包括：
- 普通对话接口
- 流式对话接口
- 批量对话接口
- 对话历史管理（获取、保存、删除）
- 支持的模型列表查询

### 6.2 核心功能

| 功能 | 说明 | 接口 |
|------|------|------|
| AI对话 | 调用AI模型进行单轮或多轮对话 | POST /ai/chat |
| 流式对话 | 实时获取AI响应，支持打字机效果 | POST /ai/stream/chat |
| 批量对话 | 批量处理多条消息，提高处理效率 | POST /ai/batch/chat |
| 对话历史获取 | 获取用户历史对话记录 | GET /ai/chat/history |
| 对话历史保存 | 手动保存对话历史记录 | POST /ai/chat/history |
| 对话历史删除 | 删除用户所有对话历史 | DELETE /ai/chat/history |
| 模型列表 | 获取支持的AI模型列表 | GET /ai/models |
| 模块信息 | 获取AI模块版本和描述 | GET /ai/info |

### 6.3 数据模型

#### 6.3.1 请求模型

```python
# 普通对话请求模型
class AIChatRequest(BaseModel):
    message: str = Field(..., description='用户输入的消息', min_length=1, max_length=10000)
    history: Optional[List[AIMessage]] = Field(default=None, description='对话历史')
    model_name: Optional[str] = Field(default=None, description='模型名称')
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0, description='温度参数')
    max_tokens: Optional[int] = Field(default=None, ge=1, le=8192, description='最大输出token数')

# 流式对话请求模型
class AIStreamChatRequest(BaseModel):
    message: str = Field(..., description='用户输入的消息', min_length=1, max_length=10000)
    history: Optional[List[AIMessage]] = Field(default=None, description='对话历史')
    model_name: Optional[str] = Field(default=None, description='模型名称')
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0, description='温度参数')

# 批量对话请求模型
class AIBatchChatRequest(BaseModel):
    messages: List[str] = Field(..., description='批量消息列表', min_items=1, max_items=10)
    model_name: Optional[str] = Field(default=None, description='模型名称')
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0, description='温度参数')

# 消息模型
class AIMessage(BaseModel):
    role: str = Field(..., description='角色：user或assistant')
    content: str = Field(..., description='消息内容')
```

#### 6.3.2 响应模型

```python
# 对话响应模型
class AIChatResponse(BaseModel):
    response: str = Field(..., description='AI生成的回复')
    model_name: str = Field(..., description='使用的模型名称')
    usage: Optional[dict] = Field(default=None, description='token使用情况')

# 历史记录响应模型
class AIHistoryResponse(BaseModel):
    history: List[AIMessage] = Field(..., description='对话历史记录')
    total: int = Field(..., description='历史记录总数')
```

### 6.4 API接口

#### 6.4.1 普通对话接口

```python
@ai_controller.post(
    '/chat',
    summary='AI对话接口',
    description='调用AI大模型进行对话',
    response_model=DynamicResponseModel,
)
async def chat_ai(request: Request, chat_request: AIChatRequest) -> Response:
    try:
        logger.info(f'收到AI对话请求: {chat_request.message[:50]}...')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            # 简化的用户对象格式
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.failure(msg='获取用户ID失败')
        
        result = await AIService.chat(
            message=chat_request.message,
            history=chat_request.history,
            model_name=chat_request.model_name,
            temperature=chat_request.temperature,
            max_tokens=chat_request.max_tokens,
            user_id=user_id,
            request=request
        )

        logger.info('AI对话响应生成完成')
        return ResponseUtil.success(data=result, msg='AI对话响应生成成功')
    except Exception as e:
        logger.exception(f'AI对话处理异常: {e}')
        return ResponseUtil.failure(msg=f'AI对话失败: {str(e)}')
```

#### 6.4.2 流式对话接口

```python
@ai_controller.post(
    '/stream/chat',
    summary='AI流式对话接口',
    description='调用AI大模型进行流式对话',
)
async def stream_chat_ai(request: Request, stream_request: AIStreamChatRequest) -> StreamingResponse:
    try:
        logger.info(f'收到AI流式对话请求: {stream_request.message[:50]}...')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            # 完整的CurrentUserModel格式
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            # 简化的用户对象格式
            user_id = user.user_id
        
        if not user_id:
            return StreamingResponse(iter([f'data: error: 获取用户ID失败\n\n']), media_type='text/event-stream')

        async def generate():
            async for chunk in AIService.stream_chat(
                message=stream_request.message,
                history=stream_request.history,
                model_name=stream_request.model_name,
                temperature=stream_request.temperature,
                user_id=user_id,
                request=request
            ):
                yield chunk

        return StreamingResponse(generate(), media_type='text/event-stream')
    except Exception as e:
        logger.exception(f'AI流式对话处理异常: {e}')
        return StreamingResponse(iter([f'data: error: {str(e)}\n\n']), media_type='text/event-stream')
```

#### 6.4.3 批量对话接口

```python
@ai_controller.post(
    '/batch/chat',
    summary='AI批量对话接口',
    description='批量调用AI大模型进行对话',
    response_model=DataResponseModel,
)
async def batch_chat_ai(request: Request, batch_request: AIBatchChatRequest) -> Response:
    try:
        logger.info(f'收到AI批量对话请求，共{len(batch_request.messages)}条消息')

        results = await AIService.batch_chat(
            messages=batch_request.messages,
            model_name=batch_request.model_name,
            temperature=batch_request.temperature,
        )

        logger.info('AI批量对话响应生成完成')
        return ResponseUtil.success(data={'results': results}, msg='AI批量对话响应生成成功')
    except Exception as e:
        logger.exception(f'AI批量对话处理异常: {e}')
        return ResponseUtil.failure(msg=f'AI批量对话失败: {str(e)}')
```

#### 6.4.4 对话历史管理接口

```python
# 获取对话历史
@ai_controller.get(
    '/chat/history',
    summary='获取对话历史接口',
    description='根据用户ID获取对话历史记录',
    response_model=DynamicResponseModel,
)
async def get_chat_history(request: Request) -> Response:
    try:
        logger.info(f'收到获取对话历史请求')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.failure(msg='获取用户ID失败')
        
        result = await AIService.get_chat_history(
            request=request,
            user_id=user_id,
        )

        logger.info(f'获取对话历史完成: {result.get("total")}条记录')
        return ResponseUtil.success(data=result, msg='获取对话历史成功')
    except Exception as e:
        logger.exception(f'获取对话历史异常: {e}')
        return ResponseUtil.failure(msg=f'获取对话历史失败: {str(e)}')

# 删除对话历史
@ai_controller.delete(
    '/chat/history',
    summary='删除对话历史接口',
    description='根据用户ID删除对话历史记录',
    response_model=DynamicResponseModel,
)
async def delete_chat_history(request: Request) -> Response:
    try:
        logger.info(f'收到删除对话历史请求')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.failure(msg='获取用户ID失败')
        
        result = await AIService.delete_chat_history(
            request=request,
            user_id=user_id,
        )

        if result:
            logger.info(f'删除对话历史成功')
            return ResponseUtil.success(msg='删除对话历史成功')
        else:
            logger.error(f'删除对话历史失败')
            return ResponseUtil.failure(msg='删除对话历史失败')
    except Exception as e:
        logger.exception(f'删除对话历史异常: {e}')
        return ResponseUtil.failure(msg=f'删除对话历史失败: {str(e)}')

# 保存对话历史
@ai_controller.post(
    '/chat/history',
    summary='保存对话历史接口',
    description='保存AI对话历史记录',
    response_model=DynamicResponseModel,
)
async def save_chat_history(request: Request, history_request: AISaveHistoryRequest) -> Response:
    try:
        logger.info(f'收到保存对话历史请求')

        # 尝试获取user_id（处理不同的用户对象格式）
        user = request.state.user
        user_id = None
        
        if hasattr(user, 'user') and user.user:
            user_id = getattr(user.user, 'user_id', None)
        elif hasattr(user, 'user_id'):
            user_id = user.user_id
        
        if not user_id:
            return ResponseUtil.failure(msg='获取用户ID失败')

        result = await AIService.save_chat_history(
            message=history_request.message,
            response=history_request.response,
            model_name=history_request.model_name,
            temperature=history_request.temperature,
            max_tokens=history_request.max_tokens,
            user_id=user_id,
            request=request,
        )

        if result:
            logger.info(f'保存对话历史成功')
            return ResponseUtil.success(msg='保存对话历史成功')
        else:
            logger.error(f'保存对话历史失败')
            return ResponseUtil.failure(msg='保存对话历史失败')
    except Exception as e:
        logger.exception(f'保存对话历史异常: {e}')
        return ResponseUtil.failure(msg=f'保存对话历史失败: {str(e)}')
```

#### 6.4.5 模型管理接口

```python
@ai_controller.get(
    '/models',
    summary='获取支持的模型列表',
    description='返回支持的AI模型列表',
)
async def get_models() -> Response:
    try:
        models = AIService.get_supported_models()
        return ResponseUtil.success(data=models, msg='模型列表获取成功')
    except Exception as e:
        logger.exception(f'获取模型列表异常: {e}')
        return ResponseUtil.failure(msg=f'获取模型列表失败: {str(e)}')

@ai_controller.get(
    '/info',
    summary='获取AI模块信息',
    description='返回AI模块的版本和描述信息',
)
async def get_info() -> Response:
    try:
        from ..module import get_ai_module
        module = get_ai_module()
        info = {
            'name': module.name,
            'version': module.version,
            'description': module.description,
            'status': 'healthy'
        }
        return ResponseUtil.success(data=info, msg='AI模块信息获取成功')
    except Exception as e:
        logger.exception(f'获取AI模块信息异常: {e}')
        return ResponseUtil.failure(msg=f'获取AI模块信息失败: {str(e)}')
```

### 6.5 服务层实现

AI服务层是AI模块的核心，提供了对话处理、历史记录管理等功能。

#### 6.5.1 AI配置管理

```python
class AIConfig:
    """AI模块配置类（单例模式）"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self._settings = AISettings()

    @property
    def ai_api_key(self) -> str:
        return self._settings.ai_api_key

    @property
    def ai_endpoint(self) -> str:
        return self._settings.ai_endpoint

    @property
    def ai_model_name(self) -> str:
        return self._settings.ai_model_name

    @property
    def ai_timeout(self) -> int:
        return self._settings.ai_timeout

    @property
    def ai_max_tokens(self) -> int:
        return self._settings.ai_max_tokens

    @property
    def ai_temperature(self) -> float:
        return self._settings.ai_temperature


_config = AIConfig()
```

#### 6.5.2 AI服务核心方法

```python
class AIService:
    SUPPORTED_MODELS = [
        {'id': 'qwen-turbo', 'name': '通义千问 Turbo', 'description': '高速响应场景'},
        {'id': 'qwen-plus', 'name': '通义千问 Plus', 'description': '通用场景'},
        {'id': 'qwen-max', 'name': '通义千问 Max', 'description': '复杂推理场景'},
    ]

    @classmethod
    async def chat(cls, message: str, user_id: int, request, history: Optional[list] = None, 
                  model_name: Optional[str] = None, temperature: Optional[float] = None,
                  max_tokens: Optional[int] = None) -> dict:
        """普通对话方法"""
        try:
            model = model_name or _config.ai_model_name
            temp = temperature if temperature is not None else _config.ai_temperature
            tokens = max_tokens if max_tokens else _config.ai_max_tokens

            # 构建对话消息列表
            messages = []
            if history:
                for item in history:
                    if isinstance(item, dict):
                        messages.append({'role': item.get('role', 'user'), 'content': item.get('content', '')})
                    else:
                        messages.append({'role': item.role, 'content': item.content})
            messages.append({'role': 'user', 'content': message})

            # 调用外部AI模型
            url = f'{_config.ai_endpoint}/chat/completions'
            payload = {
                'model': model,
                'messages': messages,
                'temperature': temp,
                'max_tokens': tokens,
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    headers=cls._get_headers(),
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=_config.ai_timeout),
                ) as response:
                    result = await response.json()
                    if 'choices' in result:
                        choice = result['choices'][0]
                        message_data = choice.get('message', {})
                        response_text = message_data.get('content', '')
                        usage = result.get('usage', {})
                        
                        # 保存对话历史
                        try:
                            await cls.save_chat_history(
                                message=message,
                                response=response_text,
                                model_name=model,
                                temperature=temp,
                                max_tokens=tokens,
                                user_id=user_id,
                                request=request
                            )
                        except Exception as save_error:
                            logger.error(f'存储对话历史失败: {save_error}')
                        
                        return {
                            'response': response_text,
                            'model_name': model,
                            'usage': usage
                        }
        except Exception as e:
            logger.exception(f'AI对话异常: {e}')
            raise

    @classmethod
    async def stream_chat(cls, message: str, user_id: int, request, history: Optional[list] = None, 
                         model_name: Optional[str] = None, temperature: Optional[float] = None) -> AsyncGenerator[str, None]:
        """流式对话方法"""
        try:
            model = model_name or _config.ai_model_name
            temp = temperature if temperature is not None else _config.ai_temperature
            tokens = _config.ai_max_tokens

            # 构建对话消息列表
            messages = []
            if history:
                for item in history:
                    if isinstance(item, dict):
                        messages.append({'role': item.get('role', 'user'), 'content': item.get('content', '')})
                    else:
                        messages.append({'role': item.role, 'content': item.content})
            messages.append({'role': 'user', 'content': message})

            # 调用外部AI模型的流式接口
            url = f'{_config.ai_endpoint}/chat/completions'
            payload = {
                'model': model,
                'messages': messages,
                'temperature': temp,
                'stream': True,
                'max_tokens': tokens
            }

            # 收集完整的AI响应
            complete_response = ""

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    url,
                    headers=cls._get_headers(),
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=_config.ai_timeout),
                ) as response:
                    # 使用aiter_bytes()按字节分块读取响应内容
                    buffer = b''
                    async for chunk in response.content.iter_chunked(1024):
                        buffer += chunk
                        
                        # 按换行符分割数据
                        lines = buffer.split(b'\n')
                        buffer = lines.pop()  # 保留最后不完整的行
                        
                        for line in lines:
                            line_str = line.decode('utf-8', errors='ignore').strip()
                            if not line_str:
                                continue
                            if line_str.startswith('data:'):
                                data_content = line_str[5:].strip()
                                if data_content == '[DONE]':
                                    # 流式结束，保存完整对话历史
                                    if complete_response:
                                        try:
                                            await cls.save_chat_history(
                                                message=message,
                                                response=complete_response,
                                                model_name=model,
                                                temperature=temp,
                                                max_tokens=tokens,
                                                user_id=user_id,
                                                request=request
                                            )
                                        except Exception as save_error:
                                            logger.error(f'存储流式对话历史失败: {save_error}')
                                    yield 'data: [DONE]\n\n'
                                    continue
                                try:
                                    chunk_data = json.loads(data_content)
                                    if 'choices' in chunk_data:
                                        choice = chunk_data['choices'][0]
                                        delta = choice.get('delta', {})
                                        content = delta.get('content', '')
                                        if content:
                                            complete_response += content
                                            # 立即返回新内容，确保流式效果
                                            yield f'data: {json.dumps({"choices": [{"delta": {"content": content}}]})}\n\n'
                                except json.JSONDecodeError:
                                    continue
        except Exception as e:
            logger.exception(f'AI流式对话异常: {e}')
            raise

    @classmethod
    async def batch_chat(cls, messages: list[str], model_name: Optional[str] = None, 
                        temperature: Optional[float] = None) -> list[dict]:
        """批量对话方法"""
        import asyncio
        tasks = [cls.chat(msg, model_name=model_name, temperature=temperature, user_id=1) for msg in messages]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        responses = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f'批量调用第{i+1}条消息失败: {result}')
                responses.append({'error': str(result), 'message': messages[i]})
            else:
                responses.append(result)
        return responses

    @classmethod
    async def get_chat_history(cls, user_id: int, request=None) -> dict:
        """获取对话历史"""
        try:
            # 构建API请求参数
            params = {'user_id': user_id}
            
            # 构建认证头
            headers = {}
            headers['X-User-Id'] = str(user_id)
            
            # 优先获取Authorization头
            if request and hasattr(request, 'headers') and 'Authorization' in request.headers:
                headers['Authorization'] = request.headers['Authorization']
            
            # 调用后端API获取对话历史
            backend_url = f'http://{BackendConfig.backend_host}:{BackendConfig.backend_port}/api/gateway/ruoyi-fastapi/ai/chat/history'
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    backend_url,
                    params=params,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    response_text = await response.text()
                    result = json.loads(response_text)
                    
                    if response.status == 200:
                        if isinstance(result, dict):
                            if result.get("code") == 200 or result.get("success"):
                                return result.get('data', {})
                            else:
                                error_msg = result.get("msg", "未知错误")
                                logger.error(f'获取对话历史失败: {error_msg}')
                                raise Exception(f'获取对话历史失败: {error_msg}')
        except Exception as e:
            logger.exception(f'获取对话历史异常: {e}')
            raise

    @classmethod
    async def delete_chat_history(cls, user_id: int, request=None) -> bool:
        """删除对话历史"""
        try:
            # 构建认证头
            headers = {
                'X-User-Id': str(user_id)  # 确保设置X-User-Id头
            }
            
            # 构建查询参数
            params = {'user_id': user_id}
            
            # 优先获取Authorization头
            if request and hasattr(request, 'headers') and 'Authorization' in request.headers:
                headers['Authorization'] = request.headers['Authorization']
            
            # 调用backend API删除对话历史
            backend_url = f'http://{BackendConfig.backend_host}:{BackendConfig.backend_port}/api/gateway/ruoyi-fastapi/ai/chat/history'
            async with aiohttp.ClientSession() as session:
                async with session.delete(
                    backend_url,
                    params=params,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    response_text = await response.text()
                    
                    if response.status == 200:
                        logger.info(f'删除对话历史成功，用户ID: {params["user_id"]}')
                        return True
                    else:
                        if isinstance(result, dict):
                            error_msg = result.get("msg", "未知错误")
                        else:
                            error_msg = result
                        logger.error(f'删除对话历史失败: {error_msg}')
                        return False
        except Exception as e:
            logger.exception(f'删除对话历史异常: {e}')
            return False

    @classmethod
    async def save_chat_history(cls, message: str, response: str, model_name: str, 
                               temperature: float, max_tokens: int, user_id: int, 
                               request=None) -> bool:
        """保存对话历史"""
        try:
            # 构建对话历史数据
            chat_history_data = {
                'user_id': user_id,
                'session_id': str(uuid.uuid4()),  # 生成唯一的会话ID
                'message': message,
                'response': response,
                'model_name': model_name,
                'temperature': temperature,
                'max_tokens': max_tokens,
                'usage': {},
                'remark': f'AI对话 - {model_name}'
            }
            
            # 构建认证头
            headers = {
                'X-User-Id': str(user_id)
            }
            
            if request and hasattr(request, 'headers') and 'Authorization' in request.headers:
                headers['Authorization'] = request.headers['Authorization']
            
            # 调用后端API存储对话历史
            backend_url = f'http://{BackendConfig.backend_host}:{BackendConfig.backend_port}/api/gateway/ruoyi-fastapi/ai/chat/history'
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    backend_url,
                    json=chat_history_data,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as response:
                    response_text = await response.text()
                    result = json.loads(response_text)
                    
                    if response.status == 200:
                        if isinstance(result, dict):
                            if result.get("code") == 200 or result.get("success"):
                                logger.info(f'存储对话历史成功，用户ID: {user_id}')
                                return True
                            else:
                                error_msg = result.get("msg", "未知错误")
                                logger.error(f'存储对话历史失败: {error_msg}')
                                return False
        except Exception as e:
            logger.exception(f'存储对话历史异常: {e}')
            return False

    @classmethod
    def _get_headers(cls) -> dict:
        """获取AI模型请求头"""
        return {
            'Authorization': f'Bearer {_config.ai_api_key}',
            'Content-Type': 'application/json',
        }

    @classmethod
    def get_supported_models(cls) -> list[dict]:
        """获取支持的模型列表"""
        return cls.SUPPORTED_MODELS
```

### 6.6 对话历史管理

AI模块的对话历史通过调用后端服务进行管理，包括获取、保存和删除操作。

#### 6.6.1 数据流程

1. **获取历史记录**：前端请求 → apps服务 → 后端服务 → 数据库 → 返回历史记录
2. **保存历史记录**：AI对话完成 → 调用后端服务 → 保存到数据库 → 返回保存结果
3. **删除历史记录**：前端清空对话 → apps服务 → 后端服务 → 删除数据库记录 → 返回删除结果

#### 6.6.2 接口调用

```python
# 调用后端API的通用模式
backend_url = f'http://{BackendConfig.backend_host}:{BackendConfig.backend_port}/api/gateway/ruoyi-fastapi/ai/chat/history'
async with aiohttp.ClientSession() as session:
    async with session.method(
        backend_url,
        params=params,
        headers=headers,
        json=payload,
        timeout=aiohttp.ClientTimeout(total=30),
    ) as response:
        # 处理响应
```

### 6.7 配置管理

AI模块的配置通过环境变量和配置类进行管理，支持不同环境的配置隔离。所有配置类都继承自Pydantic的BaseSettings，支持从环境变量自动加载配置值。

#### 6.7.1 配置类

AI模块的配置类定义在`shared/config/env.py`文件中：

```python
class AISettings(BaseSettings):
    """AI模块配置类"""
    ai_api_key: str = ''        # AI模型API密钥
    ai_endpoint: str = ''       # AI模型API地址
    ai_model_name: str = ''     # 默认AI模型名称
    ai_timeout: int = 60        # AI模型请求超时时间（秒）
    ai_max_tokens: int = 2000   # AI模型最大输出token数
    ai_temperature: float = 0.7 # AI模型温度参数（0-2，值越大创造力越强）


class BackendSettings(BaseSettings):
    """后端服务配置类"""
    backend_host: str = 'localhost' # 后端服务主机地址
    backend_port: int = 9099        # 后端服务端口


# 配置获取函数
@lru_cache()
def get_ai_settings() -> AISettings:
    return AISettings()


@lru_cache()
def get_backend_settings() -> BackendSettings:
    return BackendSettings()


# 配置实例
AIConfig = get_ai_settings()
BackendConfig = get_backend_settings()
```

#### 6.7.2 环境变量配置

配置值通过环境变量加载，支持不同环境的配置文件（如`.env.dev`、`.env.prod`）：

```bash
# AI模块配置
AI_API_KEY=your_api_key
AI_ENDPOINT=https://api.example.com/v1/chat/completions
AI_MODEL_NAME=qwen-turbo
AI_TIMEOUT=60
AI_MAX_TOKENS=2000
AI_TEMPERATURE=0.7

# 后端服务配置
BACKEND_HOST=localhost
BACKEND_PORT=9099
```

#### 6.7.3 配置加载机制

应用启动时会自动加载对应环境的配置文件：

```python
# 配置加载流程
def load_app_env(env_file: str = '.env.dev') -> None:
    load_dotenv(env_file, override=True)

# 根据命令行参数或环境变量确定运行环境
class GetConfig:
    def __init__(self) -> None:
        self.parse_cli_args()

    @staticmethod
    def parse_cli_args() -> None:
        if 'alembic' in sys.argv[0] or any('alembic' in arg for arg in sys.argv):
            ini_config = configparser.ConfigParser()
            ini_config.read('alembic.ini', encoding='utf-8')
            if 'settings' in ini_config:
                env_value = ini_config['settings'].get('env')
                os.environ['APP_ENV'] = env_value if env_value else 'dev'
        elif 'uvicorn' in sys.argv[0]:
            pass
        else:
            parser = argparse.ArgumentParser(description='命令行参数')
            parser.add_argument('--env', type=str, default='', help='运行环境')
            args = parser.parse_args()
            os.environ['APP_ENV'] = args.env if args.env else 'dev'

        run_env = os.environ.get('APP_ENV', '')
        env_file = '.env.dev'
        if run_env != '':
            env_file = f'.env.{run_env}'
        load_app_env(env_file)
```


### 6.8 错误处理

AI模块实现了完善的错误处理机制，包括：

1. **参数验证错误**：使用Pydantic的验证功能，确保输入参数符合要求
2. **AI模型调用错误**：捕获并记录AI模型调用过程中的错误
3. **后端服务调用错误**：处理与后端服务通信过程中的错误
4. **用户认证错误**：处理用户身份验证失败的情况
5. **日志记录**：详细记录所有错误信息，便于问题排查

```python
try:
    # 业务逻辑
    pass
except Exception as e:
    logger.exception(f'错误描述: {e}')
    return ResponseUtil.failure(msg=f'错误信息: {str(e)}')
```

### 7.1 与apps微服务的集成

新创建的微服务可以通过以下方式与现有的apps微服务集成：

1. **服务发现**：通过Consul发现对方服务
2. **API调用**：使用HTTP客户端调用对方API
3. **事件驱动**：通过消息队列实现事件通信（如Redis、RabbitMQ）
4. **共享存储**：通过共享数据库或文件系统共享数据

服务发现示例：

```python
# 在apps微服务中调用xxx-service
from extensions.consul_client import consul_client
import aiohttp

async def call_xxx_service(content: str):
    """调用XXX微服务"""
    # 1. 从Consul获取服务地址
    service_info = consul_client.get_service('xxx-service')
    if not service_info:
        raise Exception('XXX服务未找到')
    
    # 2. 构建请求URL
    service_url = f"http://{service_info['Address']}:{service_info['ServicePort']}/api/xxx/process"
    
    # 3. 调用服务
    async with aiohttp.ClientSession() as session:
        async with session.post(
            service_url,
            json={'content': content}
        ) as response:
            return await response.json()
```

### 5.6 微服务最佳实践

1. **单一职责**：每个微服务只负责一个业务领域
2. **服务隔离**：服务之间通过API通信，避免直接依赖
3. **数据隔离**：每个微服务有自己的数据库（如有必要）
4. **配置管理**：使用环境变量管理配置，避免硬编码
5. **健康检查**：实现健康检查接口，便于监控和自动恢复
6. **日志管理**：统一日志格式，便于问题排查
7. **版本管理**：使用语义化版本号管理微服务版本
8. **自动化部署**：实现CI/CD流水线，自动化构建和部署
curl -X POST http://localhost:9100/xxx/process \
  -H "Content-Type: application/json" \
  -d '{"content": "测试内容"}'

# 测试状态查询接口（使用实际返回的process_id）
curl http://localhost:9100/xxx/status/xxx_123456

# 测试获取支持的业务类型
curl http://localhost:9100/xxx/types
```

### 5.3 关键文件说明

| 文件路径 | 作用 | 关键配置/内容 |
|---------|------|--------------|
| `modules/xxx/module.py` | 模块注册与生命周期管理 | 模块名称、版本、启动/关闭钩子、健康检查 |
| `modules/xxx/entity/vo/xxx_vo.py` | 数据模型定义 | 请求/响应字段、验证规则、类型约束 |
| `modules/xxx/service/xxx_service.py` | 核心业务逻辑 | 参数预处理、外部服务调用、结果处理、配置管理 |
| `modules/xxx/controller/xxx_controller.py` | API接口定义 | 路由配置、参数验证、异常处理、响应封装 |
| `modules/xxx/__init__.py` | 模块初始化 | 导出控制器便于应用集成 |
| `app.py` | 应用入口 | 模块注册、路由挂载、Consul集成、生命周期管理 |
| `.env.dev` | 环境配置 | 服务名称、API密钥、连接参数、超时设置 |

## 六、开发规范

### 6.1 命名规范

- **模块命名**：使用小写字母和下划线，如 `ai_module`
- **类命名**：使用驼峰命名法，首字母大写，如 `AIModule`
- **函数命名**：使用小写字母和下划线，如 `create_ai_module`
- **文件命名**：使用小写字母和下划线，如 `ai_service.py`

### 6.2 编码规范

- 使用Python 3.8+语法
- 使用async/await异步编程
- 使用Pydantic进行数据验证
- 使用Type Hints类型注解

### 6.3 接口规范

- 使用RESTful API设计风格
- 统一响应格式
- 接口文档自动生成（基于FastAPI）

### 6.4 测试规范

- 编写单元测试和集成测试
- 测试覆盖率不低于80%
- 使用pytest进行测试

## 七、部署与监控

### 7.1 部署方式

- 独立部署：使用Docker容器化部署
- 集群部署：使用Kubernetes管理

### 7.2 服务注册

- 使用Consul进行服务注册和发现
- 配置健康检查，确保服务可用性

### 7.3 监控告警

- 集成Prometheus和Grafana进行监控
- 配置日志收集和分析

## 八、常见问题

### 8.1 模块注册失败

**问题**：模块无法注册到应用中

**解决方法**：
- 检查模块名称是否重复
- 检查module.py中的模块注册逻辑
- 检查app.py中是否正确导入和注册模块

### 8.2 接口调用失败

**问题**：API接口调用返回错误

**解决方法**：
- 检查请求参数格式是否正确
- 检查服务层业务逻辑
- 查看应用日志，定位错误原因

### 8.3 服务注册失败

**问题**：服务无法注册到Consul

**解决方法**：
- 检查Consul配置是否正确
- 检查网络连接是否正常
- 查看Consul日志，定位错误原因