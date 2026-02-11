# APISIX路由配置分析报告

## 一、现有微服务框架概述

根据docker-compose.my.yml文件，当前系统包含以下微服务：

| 微服务名称 | 服务ID/容器名 | 功能说明 |
|------------|--------------|----------|
| backend | ruoyi-backend-my | 核心后端服务 |
| auth | ruoyi-fastapi-auth | 认证服务 |
| apps | ruoyi-fastapi-apps | AI功能服务 |
| monitor | ruoyi-fastapi-monitor | 监控服务 |

## 二、当前APISIX路由配置分析

### 2.1 配置文件位置
- 主要配置：`/home/zyzyz/RuoYi-Vue3-FastAPI/apisix/apisix-routes.yml`
- K8s配置：`/home/zyzyz/RuoYi-Vue3-FastAPI/k8s/apisix-ingress.yaml`
- 更新脚本：`/home/zyzyz/RuoYi-Vue3-FastAPI/apisix/update_apisix_routes.py`

### 2.2 主要路由配置

当前apisix-routes.yml中的路由配置：

| 路由URI | 服务名称 | 重写规则 | 问题 |
|---------|----------|----------|------|
| /apps/* | apps | ^/apps/(.*) -> /$1 | 未使用/docker-api前缀 |
| /core/* | core | ^/core/(.*) -> /$1 | 未使用/docker-api前缀，服务名与实际不符 |
| /system/* | core | ^/system/(.*) -> /$1 | 未使用/docker-api前缀，服务名与实际不符 |
| /docker-api/* | core | ^/docker-api/(.*) -> /$1 | 服务名与实际不符，使用统配符 |
| /docker-api/apps/* | apps | ^/docker-api/apps/(.*) -> /$1 | 正确 |
| /docker-api/system/* | core | ^/docker-api/system/(.*) -> /system/$1 | 重写错误，服务名与实际不符 |
| /docker-api/auth/* | ruoyi-fastapi-auth | ^/docker-api/auth/(.*) -> /$1 | 正确 |
| /docker-api/monitor/* | monitor | ^/docker-api/monitor/(.*) -> /$1 | 正确 |
| /monitor/* | monitor | ^/monitor/(.*) -> /$1 | 未使用/docker-api前缀 |

## 三、配置问题分析

根据提供的原则，当前配置存在以下问题：

### 3.1 统一前缀问题
- 部分路由没有使用`/docker-api`作为统一前缀，如`/apps/*`、`/core/*`、`/system/*`、`/monitor/*`
- 这违反了原则2："/docker-api作为目前的统一前缀，主要是映射所有外部服务到apisix网关"

### 3.2 服务名不一致
- 配置中使用的服务名（如`core`）与实际docker-compose中定义的服务名（如`ruoyi-backend-my`）不一致
- 这可能导致服务发现失败

### 3.3 重写规则错误
- `/docker-api/system/*`路由的重写规则为`^/docker-api/system/(.*) -> /system/$1`
- 这违反了原则2："转发到具体服务后，则不再有该路径"
- 正确的重写应该是`^/docker-api/system/(.*) -> /$1`

### 3.4 统配符使用问题
- `/docker-api/*`路由使用了统配符，违反了原则3："承接的服务路由前缀需要确定，不做统配"

### 3.5 更新脚本不完善
- `update_apisix_routes.py`脚本只处理了`/docker-api/*`路由
- 脚本硬编码了服务名为`core`，与实际服务名不符

## 四、优化建议

### 4.1 统一使用docker-api前缀
所有外部访问的路由都应该使用`/docker-api`作为统一前缀：

```yaml
# 移除这些旧路由
# - uri: /apps/*
# - uri: /core/*
# - uri: /system/*
# - uri: /monitor/*
```

### 4.2 修正服务名称
确保路由配置中的服务名与实际服务名一致：

| 配置中的服务名 | 实际服务名 |
|----------------|------------|
| core | ruoyi-backend-my (或backend) |
| apps | ruoyi-fastapi-apps (或apps) |
| ruoyi-fastapi-auth | ruoyi-fastapi-auth (或auth) |
| monitor | ruoyi-fastapi-monitor (或monitor) |

### 4.3 修正重写规则
确保转发到具体服务后不再包含docker-api前缀：

```yaml
- uri: /docker-api/system/*
  id: docker-api-system-route
  upstream:
    service_name: backend
    discovery_type: consul
    type: roundrobin
  plugins:
    proxy-rewrite:
      regex_uri: ["^/docker-api/system/(.*)", "/$1"]  # 修正这里
```

### 4.4 为backend服务设置明确前缀
为backend服务设置明确的路由前缀，避免使用统配符：

```yaml
# 移除统配符路由
# - uri: /docker-api/*

# 添加明确的backend路由前缀
- uri: /docker-api/backend/*
  id: docker-api-backend-route
  upstream:
    service_name: backend
    discovery_type: consul
    type: roundrobin
  plugins:
    proxy-rewrite:
      regex_uri: ["^/docker-api/backend/(.*)", "/$1"]
```

### 4.5 更新路由配置文件

优化后的apisix-routes.yml示例：

```yaml
routes:
  # apps服务路由
  - uri: /docker-api/apps/*
    id: docker-api-apps-route
    upstream:
      service_name: apps
      discovery_type: consul
      type: roundrobin
    plugins:
      proxy-rewrite:
        regex_uri: ["^/docker-api/apps/(.*)", "/$1"]

  # backend服务路由
  - uri: /docker-api/backend/*
    id: docker-api-backend-route
    upstream:
      service_name: backend
      discovery_type: consul
      type: roundrobin
    plugins:
      proxy-rewrite:
        regex_uri: ["^/docker-api/backend/(.*)", "/$1"]

  # system服务路由（由backend承接）
  - uri: /docker-api/system/*
    id: docker-api-system-route
    upstream:
      service_name: backend
      discovery_type: consul
      type: roundrobin
    plugins:
      proxy-rewrite:
        regex_uri: ["^/docker-api/system/(.*)", "/$1"]

  # auth服务路由
  - uri: /docker-api/auth/*
    id: docker-api-auth-route
    upstream:
      service_name: ruoyi-fastapi-auth
      discovery_type: consul
      type: roundrobin
    plugins:
      proxy-rewrite:
        regex_uri: ["^/docker-api/auth/(.*)", "/$1"]

  # monitor服务路由
  - uri: /docker-api/monitor/*
    id: docker-api-monitor-route
    upstream:
      service_name: monitor
      discovery_type: consul
      type: roundrobin
    plugins:
      proxy-rewrite:
        regex_uri: ["^/docker-api/monitor/(.*)", "/$1"]
```

### 4.6 更新路由同步脚本

修改`update_apisix_routes.py`脚本，使其：
1. 处理所有需要同步的路由
2. 使用正确的服务名称
3. 支持多路由配置

## 五、结论

当前APISIX路由配置存在统一前缀使用不一致、服务名称不匹配、重写规则错误和统配符使用不当等问题。通过优化路由配置，可以确保：

1. 每个微服务独立负责对应工作
2. 统一使用`/docker-api`前缀并在转发后移除
3. 为backend服务设置明确的路由前缀，避免统配符

这些优化将提高系统的可维护性和稳定性，符合微服务架构的设计原则。