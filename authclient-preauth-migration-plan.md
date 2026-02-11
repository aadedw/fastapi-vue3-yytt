# AuthClient 和 PreAuth 迁移到独立认证服务计划

## 一、迁移背景

当前认证逻辑分布在多个服务中，导致用户登录信息难以同步，且不符合微服务架构的高内聚低耦合原则。本计划旨在将 `authclient` 和 `pre_auth` 功能提取到独立的 `auth` 服务中，形成统一的认证中心。

## 二、当前架构分析

### 1. 后端服务中的认证组件

- **`auth_client.py`** (`/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/common/auth_client.py`)
  - 用于调用认证服务获取用户信息
  - 提供从请求头获取用户信息的功能
  - 支持服务发现（Consul）

- **`pre_auth.py`** (`/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/common/aspect/pre_auth.py`)
  - 登录认证前置校验依赖类
  - 支持路由排除配置
  - 处理token验证和用户信息获取

### 2. 独立认证服务

- **`auth` 服务** (`/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-auth/`)
  - 已有简单的 `pre_auth.py`，提供 `CurrentUserDependency`
  - 提供 `/verifyToken` 接口用于验证token
  - 提供 `/checkPermission` 接口用于权限检查

## 三、迁移目标

1. 将 `pre_auth.py` 中的完整功能迁移到 `auth` 服务
2. 确保 `auth_client.py` 能正确调用独立的 `auth` 服务
3. 实现统一的认证中心，解决用户登录信息同步问题
4. 保持API兼容性，减少对现有代码的影响

## 四、迁移步骤

### 1. 准备工作

- [ ] 备份当前代码
- [ ] 确保 `auth` 服务正常运行
- [ ] 确保 `Consul` 服务发现正常工作

### 2. 迁移 `pre_auth.py` 到 `auth` 服务

- [ ] 在 `auth` 服务中创建 `pre_auth` 模块
- [ ] 复制 `ruoyi-fastapi-backend/common/aspect/pre_auth.py` 到 `auth` 服务
- [ ] 更新依赖导入
- [ ] 实现 `verifyToken` 接口的完整功能

### 3. 更新 `auth_client.py`

- [ ] 更新 `auth_client.py` 中的服务调用地址
- [ ] 确保 `get_current_user` 方法能正确调用 `auth` 服务的 `/verifyToken` 接口
- [ ] 确保 `check_permission` 方法能正确调用 `auth` 服务的 `/checkPermission` 接口

### 4. 更新所有依赖的地方

- [ ] 更新所有使用 `PreAuthDependency` 的地方
- [ ] 更新所有使用 `CurrentUserDependency` 的地方
- [ ] 更新所有使用 `auth_client` 的地方

### 5. 测试和验证

- [ ] 测试用户登录功能
- [ ] 测试获取用户信息功能
- [ ] 测试权限检查功能
- [ ] 测试路由排除功能

### 6. 上线和监控

- [ ] 逐步上线新的认证服务
- [ ] 监控服务运行情况
- [ ] 处理可能的问题

## 五、具体实现

### 1. 在 `auth` 服务中创建 `pre_auth` 模块

```bash
mkdir -p /home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-auth/common/aspect/
```

### 2. 复制并修改 `pre_auth.py`

复制 `ruoyi-fastapi-backend/common/aspect/pre_auth.py` 到 `ruoyi-fastapi-auth/common/aspect/pre_auth.py`，并更新以下内容：

```python
# 导入修改
from module_auth.service.login_service import LoginService, oauth2_scheme

# 移除对 auth_client 的依赖
# 直接使用 LoginService 获取用户信息
```

### 3. 更新 `verifyToken` 接口

在 `login_controller.py` 中实现完整的 `verifyToken` 接口：

```python
@login_controller.post(
    '/verifyToken',
    summary='验证Token接口',
    description='验证Token并返回用户信息',
)
async def verify_token(
    request: Request,
    token: str = Body(..., description='JWT Token'),
    query_db: Annotated[AsyncSession, Depends(DBSessionDependency)],
) -> Response:
    try:
        # 验证Token并获取用户信息
        user_info = await LoginService.verify_token(request, query_db, token)
        return ResponseUtil.success(data=user_info)
    except Exception as e:
        logger.error(f'Token验证失败: {e!s}')
        return ResponseUtil.error(msg=str(e))
```

### 4. 更新 `auth_client.py`

确保 `auth_client.py` 能正确调用独立的 `auth` 服务：

```python
# 更新认证服务地址获取逻辑
def _discover_auth_service(self) -> tuple[str, int]:
    """
    从Consul发现认证服务地址
    
    :return: 服务地址和端口
    """
    try:
        logger.info(f"Consul配置: enabled={ConsulConfig.consul_enabled}, host={ConsulConfig.consul_host}, port={ConsulConfig.consul_port}")
        
        if not ConsulConfig.consul_enabled:
            logger.warning("Consul服务发现未启用，使用默认认证服务地址")
            return self._default_auth_host, self._default_auth_port
        
        # 从Consul获取健康的认证服务实例
        instances = ConsulUtil.discover_service(
            host=ConsulConfig.consul_host,
            port=ConsulConfig.consul_port,
            service_name=self._auth_service_name
        )
        
        logger.info(f"从Consul获取的认证服务实例: {instances}")
        
        if instances:
            # 简单选择第一个健康实例
            instance = instances[0]
            auth_host = instance["ip"]
            auth_port = instance["port"]
            logger.info(f"从Consul发现认证服务地址: {auth_host}:{auth_port}")
            return auth_host, auth_port
        else:
            logger.warning(f"未从Consul发现健康的认证服务实例，使用默认地址: {self._default_auth_host}:{self._default_auth_port}")
            return self._default_auth_host, self._default_auth_port
    except Exception as e:
        logger.error(f"从Consul发现认证服务失败: {e}", exc_info=True)
        logger.warning(f"使用默认认证服务地址: {self._default_auth_host}:{self._default_auth_port}")
        return self._default_auth_host, self._default_auth_port
```

### 5. 更新所有依赖的地方

- 更新所有使用 `PreAuthDependency` 的控制器
- 更新所有使用 `CurrentUserDependency` 的接口
- 确保所有服务都能正确调用新的认证服务

## 六、API兼容性

为确保迁移过程中不影响现有功能，我们将保持API接口的兼容性：

1. **`verifyToken` 接口**：保持相同的请求和响应格式
2. **`checkPermission` 接口**：保持相同的请求和响应格式
3. **`PreAuthDependency`**：保持相同的参数和返回值
4. **`CurrentUserDependency`**：保持相同的参数和返回值

## 七、测试计划

### 1. 单元测试

- [ ] 测试 `pre_auth.py` 中的路由排除功能
- [ ] 测试 `auth_client.py` 中的服务发现功能
- [ ] 测试 `verifyToken` 接口的token验证功能

### 2. 集成测试

- [ ] 测试用户登录后获取用户信息的完整流程
- [ ] 测试权限检查功能
- [ ] 测试路由排除功能

### 3. 端到端测试

- [ ] 测试从前端登录到后端获取用户信息的完整流程
- [ ] 测试不同角色的权限访问

## 八、上线计划

### 1. 灰度上线

- [ ] 部署新的认证服务
- [ ] 逐步将流量切换到新的认证服务
- [ ] 监控服务运行情况

### 2. 回滚计划

如果上线过程中出现问题，我们将执行以下回滚步骤：

- [ ] 停止新的认证服务
- [ ] 将流量切换回旧的认证逻辑
- [ ] 分析问题并修复

## 九、预期收益

1. **统一的认证中心**：所有服务使用统一的认证服务，解决用户登录信息同步问题
2. **高内聚低耦合**：认证逻辑集中在一个服务中，符合微服务架构原则
3. **易于维护**：认证逻辑的修改只需在一个地方进行
4. **更好的扩展性**：可以独立扩展认证服务的能力

## 十、风险评估

### 1. 技术风险

- **服务发现问题**：Consul服务发现可能出现故障
- **API兼容性问题**：迁移过程中可能破坏现有API

### 2. 应对策略

- **服务发现**：实现服务发现的降级策略，使用默认地址
- **API兼容性**：保持API接口的兼容性，逐步迁移

## 十一、实施时间线

| 阶段 | 时间 | 内容 |
|------|------|------|
| 准备阶段 | 1天 | 备份代码，确保环境正常 |
| 迁移实现 | 2-3天 | 实现代码迁移和修改 |
| 测试阶段 | 2天 | 进行单元测试、集成测试和端到端测试 |
| 上线阶段 | 1天 | 灰度上线并监控 |
| 优化阶段 | 持续 | 根据运行情况进行优化 |

## 十二、结论

将 `authclient` 和 `pre_auth` 提取到独立的 `auth` 服务中，是符合微服务架构原则的重要举措。这将解决用户登录信息同步问题，提高系统的可维护性和扩展性。通过精心的迁移计划和测试，我们可以确保迁移过程的顺利进行。