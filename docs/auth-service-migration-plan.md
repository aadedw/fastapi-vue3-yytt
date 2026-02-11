# 独立认证服务迁移方案

## 一、独立认证服务文件结构

```
ruoyi-fastapi-apps/auth-service/
├── app/
│   ├── main.py                 # 服务入口
│   ├── api/                   # API路由
│   │   └── v1/
│   │       ├── auth.py        # 认证相关API
│   │       └── router.py      # 路由注册
│   └── middleware/            # 中间件
│       └── auth_middleware.py # 认证中间件
├── modules/
│   └── auth/                  # 认证核心模块
│       ├── service/
│       │   └── login_service.py  # 登录服务
│       ├── dao/
│       │   └── auth_dao.py    # 数据访问
│       └── entity/
│           ├── do/            # 数据对象
│           └── vo/            # 视图对象
├── extensions/
│   ├── config/                # 配置扩展
│   │   └── env.py            # 环境配置
│   ├── redis/                # Redis扩展
│   │   └── redis_client.py    # Redis客户端
│   └── consul/               # Consul扩展
│       └── consul_client.py   # Consul客户端
├── shared/                   # 共享组件
│   ├── constants/            # 常量定义
│   │   └── auth_constants.py # 认证常量
│   ├── exceptions/           # 异常定义
│   │   └── auth_exceptions.py # 认证异常
│   └── utils/                # 工具类
│       └── jwt_util.py       # JWT工具
├── requirements.txt          # 依赖配置
└── README.md                 # 服务说明
```

## 二、文件迁移计划

### 1. 从 `ruoyi-fastapi-backend` 迁移的文件

| 原文件路径 | 目标文件路径 | 备注 |
|---------|----------|-----|
| `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/module_admin/service/login_service.py` | `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/auth-service/modules/auth/service/login_service.py` | 核心登录服务逻辑 |
| `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/module_admin/entity/vo/login_vo.py` | `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/auth-service/modules/auth/entity/vo/login_vo.py` | 登录相关VO对象 |
| `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/module_admin/entity/vo/user_vo.py` | `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/auth-service/modules/auth/entity/vo/user_vo.py` | 用户相关VO对象 |
| `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/config/env.py` | `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/auth-service/extensions/config/env.py` | 环境配置 |
| `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/common/auth_client.py` | `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/auth-service/extensions/auth/auth_client.py` | 认证客户端 |

### 2. 从 `ruoyi-fastapi-apps` 迁移的文件

| 原文件路径 | 目标文件路径 | 备注 |
|---------|----------|-----|
| `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/extensions/auth/redis_auth.py` | `/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-apps/auth-service/extensions/redis/redis_auth.py` | Redis认证客户端 |

## 三、代码修改内容

### 1. 核心认证服务修改

#### `login_service.py` 修改
- 移除对 `module_admin` 的依赖
- 重构数据库访问层，使用独立的数据访问对象
- 调整配置获取方式，使用服务内部配置

#### `env.py` 修改
- 保留JWT相关配置
- 保留Redis相关配置
- 移除与认证服务无关的配置

### 2. API接口设计

#### 认证API接口 (`/api/v1/auth`)

| 接口路径 | 方法 | 功能描述 | 请求体 | 响应体 |
|---------|-----|---------|-------|-------|
| `/login` | POST | 用户登录 | `{"userName": "admin", "password": "123456", "code": "1234", "uuid": "xxx"}` | `{"accessToken": "xxx", "tokenType": "Bearer", "expiresIn": 1800}` |
| `/logout` | POST | 用户登出 | `{"token": "xxx"}` | `{"code": 200, "message": "登出成功"}` |
| `/refresh` | POST | 刷新Token | `{"token": "xxx"}` | `{"accessToken": "xxx", "tokenType": "Bearer", "expiresIn": 1800}` |
| `/verify` | POST | 验证Token | `{"token": "xxx"}` | `{"valid": true, "userInfo": {...}}` |
| `/user/info` | GET | 获取用户信息 | - | `{"userId": 1, "userName": "admin", "roles": ["admin"], "permissions": ["*:*:*"]}` |

### 3. 客户端修改

#### `auth_client.py` 修改
- 更新API调用地址，指向独立认证服务
- 调整接口调用方式，适配新的API接口

#### 微服务端修改
- 更新 `redis_auth.py` 配置，指向独立认证服务的Redis配置
- 确保JWT密钥与认证服务一致

## 四、服务注册与发现

- 认证服务将使用Consul进行服务注册
- 其他服务通过Consul发现认证服务
- 服务地址：`auth-service.service.consul`
- 服务端口：默认8000

## 五、数据访问与依赖

### 1. 数据库依赖
- 认证服务需要访问用户表(`sys_user`)、部门表(`sys_dept`)等核心表
- 建议使用数据库连接池，确保性能

### 2. Redis依赖
- 使用Redis存储Token信息
- 使用Redis进行限流、黑名单等功能

### 3. 配置依赖
- 环境变量：JWT_SECRET, REDIS_HOST, REDIS_PORT, DB_HOST, DB_PORT等
- 配置中心：建议使用Nacos或Consul进行配置管理

## 六、迁移步骤

1. **创建独立认证服务目录结构**
2. **迁移核心认证逻辑文件**
3. **修改配置文件，适配独立服务**
4. **实现API接口**
5. **配置服务注册与发现**
6. **修改原后端服务，移除认证逻辑**
7. **更新各微服务的认证客户端配置**
8. **测试认证服务功能**
9. **部署认证服务**
10. **验证所有服务正常运行**

## 七、注意事项

1. **JWT密钥一致性**：确保所有服务使用相同的JWT密钥
2. **Redis数据一致性**：确保Token存储的Redis实例与原服务相同
3. **API兼容性**：尽量保持API接口的兼容性，减少对其他服务的影响
4. **性能监控**：添加监控指标，确保认证服务的性能和可用性
5. **安全防护**：加强认证服务的安全防护，防止恶意攻击