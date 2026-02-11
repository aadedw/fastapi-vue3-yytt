#!/usr/bin/env python3

import sys
import os
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 添加项目路径
sys.path.append('/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend')

from common.consul.consul_util import ConsulUtil
from config.env import ConsulConfig

def test_consul_discover():
    """测试Consul服务发现功能"""
    try:
        logger.info(f"Consul配置: {ConsulConfig}")
        logger.info(f"Consul启用状态: {ConsulConfig.consul_enabled}")
        
        if ConsulConfig.consul_enabled:
            # 测试获取所有服务
            logger.info("获取所有Consul服务...")
            services = ConsulUtil.get_services(
                host=ConsulConfig.consul_host,
                port=ConsulConfig.consul_port
            )
            logger.info(f"所有服务: {services}")
            
            # 测试获取monitor服务
            logger.info("发现monitor服务...")
            monitor_instances = ConsulUtil.discover_service(
                host=ConsulConfig.consul_host,
                port=ConsulConfig.consul_port,
                service_name="monitor"
            )
            logger.info(f"monitor服务实例: {monitor_instances}")
            
            if monitor_instances:
                logger.info("Consul服务发现成功!")
                return True
            else:
                logger.warning("未找到monitor服务实例")
                return False
        else:
            logger.warning("Consul未启用")
            return False
    except Exception as e:
        logger.error(f"测试Consul服务发现失败: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    success = test_consul_discover()
    sys.exit(0 if success else 1)
