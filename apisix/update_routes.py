#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将apisix-routes.yml文件中的路由配置上传到APISIX
"""

import yaml
import json
import subprocess
import os

# 读取apisix-routes.yml文件
yaml_file_path = '/home/zyzyz/RuoYi-Vue3-FastAPI/apisix/apisix-routes.yml'
with open(yaml_file_path, 'r', encoding='utf-8') as f:
    yaml_data = yaml.safe_load(f)

# 提取路由配置
routes = yaml_data.get('routes', [])

# 遍历路由配置，使用APISIX Admin API上传
total_routes = len(routes)
print(f"开始更新APISIX路由配置，共 {total_routes} 条路由")

for i, route in enumerate(routes):
    route_id = route.get('id')
    if not route_id:
        print(f"第 {i+1} 条路由缺少id字段，跳过")
        continue
    
    # 构建API URL
    api_url = f"http://localhost:9180/apisix/admin/routes/{route_id}"
    
    # 构建curl命令
    curl_command = [
        'curl',
        '-X', 'PUT',
        api_url,
        '-H', 'X-API-KEY: admin_key',
        '-H', 'Content-Type: application/json',
        '-d', json.dumps(route, ensure_ascii=False)
    ]
    
    print(f"正在更新路由 {i+1}/{total_routes}: {route_id}")
    print(f"路由配置: {json.dumps(route, ensure_ascii=False)}")
    
    # 执行curl命令
    result = subprocess.run(curl_command, capture_output=True, text=True)
    
    # 检查命令执行结果
    if result.returncode == 0:
        print(f"路由 {route_id} 更新成功: {result.stdout.strip()}")
    else:
        print(f"路由 {route_id} 更新失败: {result.stderr.strip()}")

print("所有路由配置更新完成！")
