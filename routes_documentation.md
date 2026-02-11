# 前后台路由URL文档

## 后端路由

| 微服务 | 模块 | HTTP方法 | 路径 | 描述 | 源文件 |
|--------|------|----------|------|------|--------|
| apps | 未知 | POST | `'/batch/chat` | AI对话接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| apps | 未知 | POST | `'/chat` | AI对话接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| apps | 未知 | GET | `'/chat/history` | 获取对话历史接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| apps | 未知 | DELETE | `'/chat/history` | 删除对话历史接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| apps | 未知 | POST | `'/chat/history` | AI对话接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| apps | 未知 | GET | `'/info` | 获取对话历史接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| apps | 未知 | GET | `'/models` | 获取对话历史接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| apps | 未知 | POST | `'/stream/chat` | AI对话接口 | /ruoyi-fastapi-apps/modules/ai/controller/ai_controller.py |
| backend | 未知 | GET | `'/` | 获取部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | PUT | `'/authRole` | 编辑用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | GET | `'/authRole/{user_id}` | 获取部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | GET | `'/authUser/allocatedList` | 获取自定义数据权限时可见的部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | PUT | `'/authUser/cancel` | 编辑角色接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | PUT | `'/authUser/cancelAll` | 编辑角色接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | PUT | `'/authUser/selectAll` | 编辑角色接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/authUser/unallocatedList` | 获取自定义数据权限时可见的部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/batchGenCode` | 获取代码生成表分页列表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | PUT | `'/changeStatus` | 编辑用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | PUT | `'/changeStatus` | 编辑角色接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/configKey/{config_key}` | 获取参数分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/config_controller.py |
| backend | 未知 | POST | `'/createTable` | 导入数据库表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | POST | `'/data` | 新增字典类型接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | PUT | `'/data` | 编辑字典类型接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | POST | `'/data/export` | 新增字典类型接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | GET | `'/data/list` | 获取字典类型分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | GET | `'/data/type/{dict_type}` | 获取字典类型分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | DELETE | `'/data/{dict_codes}` | 刷新字典缓存接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | GET | `'/data/{dict_code}` | 获取字典类型分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | PUT | `'/dataScope` | 编辑角色接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/db/list` | 获取代码生成表分页列表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | GET | `'/deptTree` | 获取部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | GET | `'/deptTree/{role_id}` | 获取自定义数据权限时可见的部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/download` | 通用文件下载接口 | /ruoyi-fastapi-backend/module_admin/controller/common_controller.py |
| backend | 未知 | GET | `'/download/resource` | 通用文件下载接口 | /ruoyi-fastapi-backend/module_admin/controller/common_controller.py |
| backend | 未知 | POST | `'/export` | 新增用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | POST | `'/export` | 新增岗位接口 | /ruoyi-fastapi-backend/module_admin/controller/post_controller.py |
| backend | 未知 | POST | `'/export` | 新增参数接口 | /ruoyi-fastapi-backend/module_admin/controller/config_controller.py |
| backend | 未知 | POST | `'/export` | 新增角色接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/genCode/{table_name}` | 获取代码生成表分页列表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | POST | `'/importData` | 新增用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | POST | `'/importTable` | 导入数据库表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | POST | `'/importTemplate` | 新增用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | GET | `'/list` | 获取部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | GET | `'/list` | 获取岗位分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/post_controller.py |
| backend | 未知 | GET | `'/list` | 获取参数分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/config_controller.py |
| backend | 未知 | GET | `'/list` | 获取通知公告分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/notice_controller.py |
| backend | 未知 | GET | `'/list` | 获取编辑部门的下拉树接口 | /ruoyi-fastapi-backend/module_admin/controller/dept_controller.py |
| backend | 未知 | GET | `'/list` | 获取菜单树接口 | /ruoyi-fastapi-backend/module_admin/controller/menu_controller.py |
| backend | 未知 | GET | `'/list` | 获取自定义数据权限时可见的部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/list` | 获取代码生成表分页列表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | GET | `'/list/exclude/{dept_id}` | 获取编辑部门的下拉树接口 | /ruoyi-fastapi-backend/module_admin/controller/dept_controller.py |
| backend | 未知 | GET | `'/preview/{table_id}` | 获取代码生成表分页列表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | GET | `'/profile` | 获取部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | PUT | `'/profile` | 编辑用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | POST | `'/profile/avatar` | 新增用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | PUT | `'/profile/updatePwd` | 编辑用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | DELETE | `'/refreshCache` | 刷新参数缓存接口 | /ruoyi-fastapi-backend/module_admin/controller/config_controller.py |
| backend | 未知 | PUT | `'/resetPwd` | 编辑用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | GET | `'/roleMenuTreeselect/{role_id}` | 获取菜单树接口 | /ruoyi-fastapi-backend/module_admin/controller/menu_controller.py |
| backend | 未知 | GET | `'/synchDb/{table_name}` | 获取代码生成表分页列表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | GET | `'/treeselect` | 获取菜单树接口 | /ruoyi-fastapi-backend/module_admin/controller/menu_controller.py |
| backend | 未知 | POST | `'/type` | 新增字典类型接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | PUT | `'/type` | 编辑字典类型接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | POST | `'/type/export` | 新增字典类型接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | GET | `'/type/list` | 获取字典类型分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | GET | `'/type/optionselect` | 获取字典类型分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | DELETE | `'/type/refreshCache` | 刷新字典缓存接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | DELETE | `'/type/{dict_ids}` | 刷新字典缓存接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | GET | `'/type/{dict_id}` | 获取字典类型分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/dict_controller.py |
| backend | 未知 | POST | `'/upload` | 通用文件上传接口 | /ruoyi-fastapi-backend/module_admin/controller/common_controller.py |
| backend | 未知 | DELETE | `'/{config_ids}` | 刷新参数缓存接口 | /ruoyi-fastapi-backend/module_admin/controller/config_controller.py |
| backend | 未知 | GET | `'/{config_id}` | 获取参数分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/config_controller.py |
| backend | 未知 | DELETE | `'/{dept_ids}` | 删除部门接口 | /ruoyi-fastapi-backend/module_admin/controller/dept_controller.py |
| backend | 未知 | GET | `'/{dept_id}` | 获取编辑部门的下拉树接口 | /ruoyi-fastapi-backend/module_admin/controller/dept_controller.py |
| backend | 未知 | DELETE | `'/{menu_ids}` | 删除菜单接口 | /ruoyi-fastapi-backend/module_admin/controller/menu_controller.py |
| backend | 未知 | GET | `'/{menu_id}` | 获取菜单树接口 | /ruoyi-fastapi-backend/module_admin/controller/menu_controller.py |
| backend | 未知 | DELETE | `'/{notice_ids}` | 删除通知公告接口 | /ruoyi-fastapi-backend/module_admin/controller/notice_controller.py |
| backend | 未知 | GET | `'/{notice_id}` | 获取通知公告分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/notice_controller.py |
| backend | 未知 | DELETE | `'/{post_ids}` | 删除岗位接口 | /ruoyi-fastapi-backend/module_admin/controller/post_controller.py |
| backend | 未知 | GET | `'/{post_id}` | 获取岗位分页列表接口 | /ruoyi-fastapi-backend/module_admin/controller/post_controller.py |
| backend | 未知 | DELETE | `'/{role_ids}` | 删除角色接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | GET | `'/{role_id}` | 获取自定义数据权限时可见的部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/role_controller.py |
| backend | 未知 | DELETE | `'/{table_ids}` | 删除代码生成表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | GET | `'/{table_id}` | 获取代码生成表分页列表接口 | /ruoyi-fastapi-backend/module_generator/controller/gen_controller.py |
| backend | 未知 | DELETE | `'/{user_ids}` | 删除用户接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | 未知 | GET | `'/{user_id}` | 获取部门树接口 | /ruoyi-fastapi-backend/module_admin/controller/user_controller.py |
| backend | health | GET | `/health` |  | /ruoyi-fastapi-backend/module_admin/controller/health_controller.py |
| monitor | 未知 | GET | `"/` | 获取服务器监控信息 | /ruoyi-fastapi-monitor/module_monitor/controller/server_controller.py |
| monitor | 未知 | DELETE | `"/clearCacheKey/{cache_key}` | 清除缓存名称 | /ruoyi-fastapi-monitor/module_monitor/controller/cache_controller.py |
| monitor | 未知 | DELETE | `"/clearCacheName/{cache_name}` | 清除缓存名称 | /ruoyi-fastapi-monitor/module_monitor/controller/cache_controller.py |
| monitor | 未知 | POST | `"/export` | 搜索日志 | /ruoyi-fastapi-monitor/module_monitor/controller/log_controller.py |
| monitor | 未知 | GET | `"/getKeys/{cache_name}` | 获取缓存监控信息 | /ruoyi-fastapi-monitor/module_monitor/controller/cache_controller.py |
| monitor | 未知 | GET | `"/getNames` | 获取缓存监控信息 | /ruoyi-fastapi-monitor/module_monitor/controller/cache_controller.py |
| monitor | 未知 | GET | `"/getValue/{cache_name}/{cache_key}` | 获取缓存监控信息 | /ruoyi-fastapi-monitor/module_monitor/controller/cache_controller.py |
| monitor | 未知 | GET | `"/indices` | 获取日志统计信息 | /ruoyi-fastapi-monitor/module_monitor/controller/log_controller.py |
| monitor | 未知 | GET | `"/level-stats` | 获取日志统计信息 | /ruoyi-fastapi-monitor/module_monitor/controller/log_controller.py |
| monitor | 未知 | GET | `"/list` | 获取定时任务列表 | /ruoyi-fastapi-monitor/module_monitor/controller/job_controller.py |
| monitor | 未知 | GET | `"/list` | 获取在线用户列表 | /ruoyi-fastapi-monitor/module_monitor/controller/online_controller.py |
| monitor | 未知 | DELETE | `"/log/clean` | 清空定时任务日志 | /ruoyi-fastapi-monitor/module_monitor/controller/job_controller.py |
| monitor | 未知 | GET | `"/log/list` | 获取定时任务列表 | /ruoyi-fastapi-monitor/module_monitor/controller/job_controller.py |
| monitor | 未知 | DELETE | `"/log/{job_log_ids}` | 清空定时任务日志 | /ruoyi-fastapi-monitor/module_monitor/controller/job_controller.py |
| monitor | 未知 | GET | `"/process` | 获取服务器监控信息 | /ruoyi-fastapi-monitor/module_monitor/controller/server_controller.py |
| monitor | 未知 | POST | `"/search` | 搜索日志 | /ruoyi-fastapi-monitor/module_monitor/controller/log_controller.py |
| monitor | 未知 | GET | `"/service` | 获取服务器监控信息 | /ruoyi-fastapi-monitor/module_monitor/controller/server_controller.py |
| monitor | 未知 | GET | `"/stats` | 获取日志统计信息 | /ruoyi-fastapi-monitor/module_monitor/controller/log_controller.py |
| monitor | 未知 | DELETE | `"/{token_ids}` | 强退在线用户 | /ruoyi-fastapi-monitor/module_monitor/controller/online_controller.py |
| monitor | alert | POST | `/alert/check` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |
| monitor | alert | GET | `/alert/records` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |
| monitor | alert | POST | `/alert/records/{record_id}/resolve` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |
| monitor | alert | POST | `/alert/rules` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |
| monitor | alert | GET | `/alert/rules` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |
| monitor | alert | PUT | `/alert/rules/{rule_id}` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |
| monitor | alert | DELETE | `/alert/rules/{rule_id}` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |
| monitor | alert | GET | `/alert/rules/{rule_id}` |  | /ruoyi-fastapi-monitor/module_monitor/controller/alert_controller.py |

## 前端路由

| 类型 | 路径 | 名称 | 组件 | 标题 | 图标 | 隐藏 | 源文件 |
|------|------|------|------|------|------|------|--------|
| constantRoutes | `/401` |  | () => import('@/views/error/401') |  |  | 否 | /src/router/index.js |
| constantRoutes | `/:pathMatch(.*)*` |  | () => import('@/views/error/404') |  |  | 否 | /src/router/index.js |
| dynamicRoutes | `/apps` | AIChat | Layout | AI对话 | bot | 否 | /src/router/index.js |
| constantRoutes | `/index` | Index | () => import('@/views/dashboard/index') | 首页 | dashboard | 否 | /src/router/index.js |
| constantRoutes | `/login` |  | () => import('@/views/login') |  |  | 否 | /src/router/index.js |
| dynamicRoutes | `/monitor/job-log` | JobLog | Layout | 调度日志 |  | 否 | /src/router/index.js |
| dynamicRoutes | `/monitor/log` | LogMonitor | Layout | 系统日志 | log | 否 | /src/router/index.js |
| constantRoutes | `/redirect` |  | Layout |  |  | 否 | /src/router/index.js |
| constantRoutes | `/redirect/:path(.*)` |  | () => import('@/views/redirect/index.vue') |  |  | 否 | /src/router/index.js |
| constantRoutes | `/register` |  | () => import('@/views/register') |  |  | 否 | /src/router/index.js |
| dynamicRoutes | `/system/dict-data` | Data | Layout | 字典数据 |  | 否 | /src/router/index.js |
| dynamicRoutes | `/system/role-auth` | AuthUser | Layout | 分配用户 |  | 否 | /src/router/index.js |
| dynamicRoutes | `/system/user-auth` | AuthRole | Layout | 分配角色 |  | 否 | /src/router/index.js |
| dynamicRoutes | `/tool/gen-edit` | GenEdit | Layout | 修改生成配置 |  | 否 | /src/router/index.js |
| constantRoutes | `/user` | Profile | Layout | 个人中心 | user | 否 | /src/router/index.js |
| dynamicRoutes | `ai` | AIChat | () => import('@/views/apps/ai/index') | AI对话 | bot | 否 | /src/router/index.js |
| dynamicRoutes | `index` | LogMonitor | () => import('@/views/monitor/log/index') | 系统日志 | log | 否 | /src/router/index.js |
| dynamicRoutes | `index/:dictId(\\d+)` | Data | () => import('@/views/system/dict/data') | 字典数据 |  | 否 | /src/router/index.js |
| dynamicRoutes | `index/:jobId(\\d+)` | JobLog | () => import('@/views/monitor/job/log') | 调度日志 |  | 否 | /src/router/index.js |
| dynamicRoutes | `index/:tableId(\\d+)` | GenEdit | () => import('@/views/tool/gen/editTable') | 修改生成配置 |  | 否 | /src/router/index.js |
| constantRoutes | `profile/:activeTab?` | Profile | () => import('@/views/system/user/profile/index') | 个人中心 | user | 否 | /src/router/index.js |
| dynamicRoutes | `role/:userId(\\d+)` | AuthRole | () => import('@/views/system/user/authRole') | 分配角色 |  | 否 | /src/router/index.js |
| dynamicRoutes | `user/:roleId(\\d+)` | AuthUser | () => import('@/views/system/role/authUser') | 分配用户 |  | 否 | /src/router/index.js |
