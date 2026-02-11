#!/usr/bin/env python3
"""
将apisix-routes.yml中的路由配置上传到APISIX的脚本
"""

import yaml
import requests
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# APISIX配置
APISIX_ADMIN_URL = "http://localhost:9180"
APISIX_API_KEY = "admin_key"
ROUTES_FILE = "/home/zyzyz/RuoYi-Vue3-FastAPI/apisix/apisix-routes.yml"

def upload_routes():
    """上传路由配置到APISIX"""
    try:
        # 读取路由配置文件
        with open(ROUTES_FILE, 'r', encoding='utf-8') as f:
            routes_config = yaml.safe_load(f)
        
        if 'routes' not in routes_config:
            logger.error("路由配置文件格式错误，缺少 'routes' 字段")
            return False
        
        # 遍历并上传每个路由
        for route in routes_config['routes']:
            route_id = route.get('id')
            if not route_id:
                logger.error("路由缺少 'id' 字段，跳过")
                continue
            
            # 构建请求
            headers = {
                "X-API-KEY": APISIX_API_KEY,
                "Content-Type": "application/json"
            }
            
            # 移除id字段，因为它在URL中
            route_data = route.copy()
            route_data.pop('id', None)
            
            # 上传路由
            upload_url = f"{APISIX_ADMIN_URL}/apisix/admin/routes/{route_id}"
            response = requests.put(upload_url, headers=headers, json=route_data)
            
            if response.status_code == 200:
                logger.info(f"成功上传路由: {route_id}")
            else:
                logger.error(f"上传路由失败: {route_id} - {response.status_code} - {response.text}")
        
        logger.info("所有路由上传完成")
        return True
        
    except Exception as e:
        logger.error(f"上传路由配置时发生错误: {e}")
        return False

if __name__ == "__main__":
    upload_routes()
