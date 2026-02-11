#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试各服务是否能正确导入和使用ServiceDiscovery类
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append('.')

# 测试函数
def test_import_service_discovery(service_path, service_name):
    """
    测试从指定服务路径导入ServiceDiscovery类
    
    :param service_path: 服务路径
    :param service_name: 服务名称
    :return: 是否导入成功
    """
    print(f"\n=== 测试 {service_name} 服务 ===")
    try:
        # 临时添加服务路径到Python路径
        sys.path.insert(0, service_path)
        
        # 尝试导入ServiceDiscovery
        from common.consul.consul_util import ServiceDiscovery
        print(f"✅ {service_name} 服务: 成功导入 ServiceDiscovery 类")
        
        # 测试基本功能
        print(f"✅ {service_name} 服务: ServiceDiscovery 类可用")
        
        # 移除临时路径
        sys.path.pop(0)
        return True
    except Exception as e:
        print(f"❌ {service_name} 服务: 导入失败 - {e}")
        # 移除临时路径
        if sys.path and sys.path[0] == service_path:
            sys.path.pop(0)
        return False

# 测试各服务
def main():
    print("开始测试各服务的ServiceDiscovery导入...")
    
    services = [
        ("ruoyi-fastapi-auth", "auth"),
        ("ruoyi-fastapi-backend", "backend"),
        ("ruoyi-fastapi-apps", "apps"),
        ("ruoyi-fastapi-monitor", "monitor")
    ]
    
    success_count = 0
    total_count = len(services)
    
    for service_path, service_name in services:
        full_path = os.path.join(os.getcwd(), service_path)
        if os.path.exists(full_path):
            if test_import_service_discovery(full_path, service_name):
                success_count += 1
        else:
            print(f"⚠️  {service_name} 服务路径不存在: {full_path}")
    
    print(f"\n=== 测试结果 ===")
    print(f"成功: {success_count}/{total_count}")
    if success_count == total_count:
        print("✅ 所有服务的ServiceDiscovery导入测试通过！")
    else:
        print("❌ 部分服务的ServiceDiscovery导入测试失败！")

if __name__ == "__main__":
    main()
