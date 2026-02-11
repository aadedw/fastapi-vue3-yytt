#!/usr/bin/env python3
"""
Consul到Redis的服务同步脚本
功能：定期从Consul获取服务信息，同步到Redis中
"""

import consul
import redis
import json
import time
import logging
import argparse
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/zyzyz/RuoYi-Vue3-FastAPI/apisix/consul_redis_sync.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ConsulToRedisSync:
    def __init__(self, consul_host, consul_port, redis_host, redis_port, redis_db, sync_interval):
        # 禁用代理，确保能直接连接到Consul
        import os
        os.environ['no_proxy'] = '*'
        
        self.consul_client = consul.Consul(host=consul_host, port=consul_port)
        self.redis_client = redis.Redis(host=redis_host, port=redis_port, db=redis_db)
        self.sync_interval = sync_interval
        self.last_services = {}
        
    def get_consul_services(self):
        """从Consul获取所有服务信息"""
        try:
            services = self.consul_client.catalog.services()[1]
            all_services = {}
            
            for service_name in services.keys():
                if service_name == 'consul':
                    continue
                    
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
                            'port': instance['ServicePort'],
                            'tags': instance['ServiceTags'] or []
                        })
                        
                if healthy_instances:
                    all_services[service_name] = healthy_instances
                    
            return all_services
            
        except Exception as e:
            logger.error(f"获取Consul服务信息失败: {e}")
            return None
            
    def sync_to_redis(self, services):
        """将服务信息同步到Redis"""
        if not services:
            logger.warning("没有获取到有效服务信息，跳过同步")
            return
            
        try:
            # 使用Redis事务确保原子性
            pipe = self.redis_client.pipeline()
            
            # 删除旧的服务信息
            pipe.delete('apisix:services')
            
            # 存储新的服务信息
            for service_name, instances in services.items():
                service_key = f'apisix:service:{service_name}'
                pipe.set(service_key, json.dumps(instances))
                logger.info(f"同步服务 {service_name} 到Redis: {len(instances)}个实例")
                
            # 存储服务列表
            pipe.set('apisix:services', json.dumps(list(services.keys())))
            
            # 执行事务
            pipe.execute()
            
            logger.info(f"服务同步完成，共同步 {len(services)} 个服务")
            
        except Exception as e:
            logger.error(f"同步服务到Redis失败: {e}")
            
    def has_service_changed(self, current_services):
        """检查服务是否发生变化"""
        if not self.last_services:
            return True
            
        if set(current_services.keys()) != set(self.last_services.keys()):
            return True
            
        for service_name, instances in current_services.items():
            if service_name not in self.last_services:
                return True
                
            last_instances = self.last_services[service_name]
            if len(instances) != len(last_instances):
                return True
                
            # 检查实例是否相同
            current_ids = {instance['id'] for instance in instances}
            last_ids = {instance['id'] for instance in last_instances}
            
            if current_ids != last_ids:
                return True
                
        return False
        
    def run(self):
        """运行同步服务"""
        logger.info("启动Consul到Redis的服务同步脚本")
        logger.info(f"同步间隔: {self.sync_interval}秒")
        
        while True:
            try:
                # 获取当前服务
                current_services = self.get_consul_services()
                
                if current_services:
                    # 检查服务是否发生变化
                    if self.has_service_changed(current_services):
                        # 同步到Redis
                        self.sync_to_redis(current_services)
                        # 更新最后服务状态
                        self.last_services = current_services
                        
            except Exception as e:
                logger.error(f"同步过程中发生错误: {e}")
                
            # 等待下一次同步
            time.sleep(self.sync_interval)
            
if __name__ == "__main__":
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='Consul到Redis的服务同步脚本')
    parser.add_argument('--consul-host', default='localhost', help='Consul主机地址')
    parser.add_argument('--consul-port', type=int, default=8500, help='Consul端口')
    parser.add_argument('--redis-host', default='localhost', help='Redis主机地址')
    parser.add_argument('--redis-port', type=int, default=16379, help='Redis端口')
    parser.add_argument('--redis-db', type=int, default=0, help='Redis数据库')
    parser.add_argument('--sync-interval', type=int, default=5, help='同步间隔（秒）')
    
    args = parser.parse_args()
    
    # 创建同步实例
    sync = ConsulToRedisSync(
        consul_host=args.consul_host,
        consul_port=args.consul_port,
        redis_host=args.redis_host,
        redis_port=args.redis_port,
        redis_db=args.redis_db,
        sync_interval=args.sync_interval
    )
    
    # 运行同步服务
    sync.run()
