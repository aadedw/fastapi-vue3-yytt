#!/usr/bin/env python3
"""
定期从Consul获取服务信息并更新APISIX路由配置的脚本
功能：
1. 从Consul获取健康的服务实例
2. 更新APISIX的路由配置，使用最新的服务实例
"""

import consul
import requests
import json
import time
import logging
import argparse

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/zyzyz/RuoYi-Vue3-FastAPI/apisix/update_apisix_routes.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ConsulToApisixSync:
    def __init__(self, consul_host, consul_port, apisix_admin_url, apisix_api_key, sync_interval):
        self.consul_client = consul.Consul(host=consul_host, port=consul_port)
        self.apisix_admin_url = apisix_admin_url
        self.apisix_api_key = apisix_api_key
        self.sync_interval = sync_interval
        
    def get_healthy_services(self, service_name):
        """从Consul获取健康的服务实例"""
        try:
            # 获取服务实例
            instances = self.consul_client.catalog.service(service_name)[1]
            healthy_instances = []
            
            for instance in instances:
                # 检查服务健康状态
                checks = self.consul_client.health.checks(service_name)[1]
                all_healthy = True
                
                for check in checks:
                    if check['Status'] != 'passing':
                        all_healthy = False
                        break
                        
                if all_healthy:
                    healthy_instances.append({
                        'id': instance['ServiceID'],
                        'name': instance['ServiceName'],
                        'address': instance['ServiceAddress'],
                        'port': instance['ServicePort']
                    })
                    
            return healthy_instances
            
        except Exception as e:
            logger.error(f"获取Consul服务实例失败: {e}")
            return None
            
    def update_apisix_route(self, service_name, route_id, uri, regex_uri, instances):
        """更新APISIX的路由配置"""
        if not instances:
            logger.warning(f"服务 {service_name} 没有健康实例，跳过更新路由 {route_id}")
            return False
            
        try:
            # 构建APISIX路由配置
            route_config = {
                "upstream": {
                    "type": "roundrobin",
                    "nodes": {}
                },
                "plugins": {
                    "proxy-rewrite": {
                        "regex_uri": regex_uri
                    }
                },
                "uri": uri
            }
            
            # 添加节点信息
            for instance in instances:
                node_key = f"{instance['address']}:{instance['port']}"
                route_config['upstream']['nodes'][node_key] = 1
            
            # 更新APISIX路由
            headers = {
                "X-API-KEY": self.apisix_api_key,
                "Content-Type": "application/json"
            }
            
            update_url = f"{self.apisix_admin_url}/apisix/admin/routes/{route_id}"
            response = requests.put(update_url, headers=headers, json=route_config)
            
            if response.status_code == 200:
                logger.info(f"成功更新APISIX路由配置，路由: {route_id}，服务: {service_name}，实例数: {len(instances)}")
                return True
            else:
                logger.error(f"更新APISIX路由配置失败: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"更新APISIX路由配置时发生错误: {e}")
            return False
            
    def run(self):
        """运行同步服务"""
        logger.info("启动Consul到APISIX的路由同步脚本")
        logger.info(f"同步间隔: {self.sync_interval}秒")
        
        # 定义需要同步的路由配置
        routes_to_sync = [
            {
                "route_id": "docker-api-apps-route",
                "service_name": "ruoyi-apps",
                "uri": "/docker-api/apps/*",
                "regex_uri": ["^/docker-api/apps/(.*)", "/$1"]
            },
            {
                "route_id": "docker-api-backend-route",
                "service_name": "ruoyi-fastapi",
                "uri": "/docker-api/backend/*",
                "regex_uri": ["^/docker-api/backend/(.*)", "/$1"]
            },
            {
                "route_id": "docker-api-system-route",
                "service_name": "ruoyi-fastapi",
                "uri": "/docker-api/system/*",
                "regex_uri": ["^/docker-api/system/(.*)", "/$1"]
            },
            {
                "route_id": "docker-api-auth-route",
                "service_name": "ruoyi-fastapi-auth",
                "uri": "/docker-api/auth/*",
                "regex_uri": ["^/docker-api/auth/(.*)", "/$1"]
            },
            {
                "route_id": "docker-api-monitor-route",
                "service_name": "monitor",
                "uri": "/docker-api/monitor/*",
                "regex_uri": ["^/docker-api/monitor/(.*)", "/$1"]
            }
        ]
        
        while True:
            try:
                # 遍历所有需要同步的路由
                for route in routes_to_sync:
                    # 获取服务的健康实例
                    instances = self.get_healthy_services(route["service_name"])
                    
                    if instances:
                        # 更新APISIX路由配置
                        self.update_apisix_route(
                            service_name=route["service_name"],
                            route_id=route["route_id"],
                            uri=route["uri"],
                            regex_uri=route["regex_uri"],
                            instances=instances
                        )
                    
            except Exception as e:
                logger.error(f"同步过程中发生错误: {e}")
                
            # 等待下一次同步
            time.sleep(self.sync_interval)
            
if __name__ == "__main__":
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='Consul到APISIX的路由同步脚本')
    parser.add_argument('--consul-host', default='localhost', help='Consul主机地址')
    parser.add_argument('--consul-port', type=int, default=8500, help='Consul端口')
    parser.add_argument('--apisix-admin-url', default='http://127.0.0.1:9180', help='APISIX Admin API地址')
    parser.add_argument('--apisix-api-key', default='admin_key', help='APISIX API密钥')
    parser.add_argument('--sync-interval', type=int, default=30, help='同步间隔（秒）')
    
    args = parser.parse_args()
    
    # 创建同步实例
    sync = ConsulToApisixSync(
        consul_host=args.consul_host,
        consul_port=args.consul_port,
        apisix_admin_url=args.apisix_admin_url,
        apisix_api_key=args.apisix_api_key,
        sync_interval=args.sync_interval
    )
    
    # 运行同步服务
    sync.run()
