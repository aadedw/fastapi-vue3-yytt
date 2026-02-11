#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接使用consul库测试服务发现功能
"""

import consul
import sys

def test_consul_discovery():
    """
    直接使用consul库测试服务发现功能
    """
    print("开始测试Consul服务发现功能...")
    
    try:
        # 创建Consul客户端
        c = consul.Consul(host='consul', port=8500)
        
        # 列出所有服务
        services = c.agent.services()
        print(f"所有服务: {services}")
        
        # 查找monitor服务
        monitor_service = None
        for service_name, service_data in services.items():
            if service_data['Service'] == 'monitor':
                monitor_service = service_data
                break
        
        if monitor_service:
            print(f"找到monitor服务: {monitor_service}")
            
            # 获取服务的地址和端口
            ip = monitor_service['Address']
            port = monitor_service['Port']
            
            print(f"monitor服务地址: {ip}:{port}")
            print("✅ 成功从Consul发现monitor服务")
        else:
            print("❌ 未从Consul发现monitor服务")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_consul_discovery()
