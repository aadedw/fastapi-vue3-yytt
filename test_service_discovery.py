#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试ServiceDiscovery类的功能
"""

import asyncio
import time
import sys
sys.path.append('.')
# 直接导入文件
import importlib.util
spec = importlib.util.spec_from_file_location("consul_util", "ruoyi-fastapi-auth/common/consul/consul_util.py")
consul_util = importlib.util.module_from_spec(spec)
spec.loader.exec_module(consul_util)
ServiceDiscovery = consul_util.ServiceDiscovery

async def test_service_discovery_start_stop():
    """
    测试服务发现的启动和停止
    """
    print("\n=== 测试服务发现的启动和停止 ===")
    
    try:
        # 启动服务发现
        await ServiceDiscovery.start_service_discovery()
        print("✅ 服务发现启动成功")
        
        # 等待几秒钟，让定时任务执行一次
        await asyncio.sleep(2)
        
        # 停止服务发现
        await ServiceDiscovery.stop_service_discovery()
        print("✅ 服务发现停止成功")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

async def test_get_service_instances():
    """
    测试获取服务实例列表
    """
    print("\n=== 测试获取服务实例列表 ===")
    
    try:
        # 启动服务发现
        await ServiceDiscovery.start_service_discovery()
        
        # 等待几秒钟，让定时任务执行
        await asyncio.sleep(5)
        
        # 测试获取服务实例
        service_name = "auth"
        instances = ServiceDiscovery.get_service_instances(service_name)
        print(f"服务 {service_name} 的实例数量: {len(instances)}")
        print(f"实例列表: {instances}")
        
        if instances:
            print("✅ 成功获取服务实例列表")
        else:
            print("⚠️  未获取到服务实例，可能是服务未注册")
        
        # 停止服务发现
        await ServiceDiscovery.stop_service_discovery()
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

async def test_cache_mechanism():
    """
    测试本地缓存机制
    """
    print("\n=== 测试本地缓存机制 ===")
    
    try:
        # 启动服务发现
        await ServiceDiscovery.start_service_discovery()
        
        # 等待几秒钟，让定时任务执行
        await asyncio.sleep(5)
        
        service_name = "auth"
        
        # 第一次获取（应该从Consul获取并缓存）
        start_time = time.time()
        instances1 = ServiceDiscovery.get_service_instances(service_name)
        time1 = time.time() - start_time
        print(f"第一次获取服务实例耗时: {time1:.4f}秒")
        
        # 第二次获取（应该从缓存获取）
        start_time = time.time()
        instances2 = ServiceDiscovery.get_service_instances(service_name)
        time2 = time.time() - start_time
        print(f"第二次获取服务实例耗时: {time2:.4f}秒")
        
        # 验证两次获取的结果是否相同
        if instances1 == instances2:
            print("✅ 缓存机制工作正常，两次获取结果相同")
        else:
            print("❌ 缓存机制工作异常，两次获取结果不同")
        
        # 停止服务发现
        await ServiceDiscovery.stop_service_discovery()
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

async def test_get_service_instance():
    """
    测试获取单个服务实例
    """
    print("\n=== 测试获取单个服务实例 ===")
    
    try:
        # 启动服务发现
        await ServiceDiscovery.start_service_discovery()
        
        # 等待几秒钟，让定时任务执行
        await asyncio.sleep(5)
        
        service_name = "auth"
        instance = ServiceDiscovery.get_service_instance(service_name)
        
        if instance:
            print(f"✅ 成功获取单个服务实例: {instance}")
        else:
            print("⚠️  未获取到服务实例，可能是服务未注册")
        
        # 停止服务发现
        await ServiceDiscovery.stop_service_discovery()
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

async def test_get_service_url():
    """
    测试获取服务URL
    """
    print("\n=== 测试获取服务URL ===")
    
    try:
        # 启动服务发现
        await ServiceDiscovery.start_service_discovery()
        
        # 等待几秒钟，让定时任务执行
        await asyncio.sleep(5)
        
        service_name = "auth"
        path = "api/login"
        url = ServiceDiscovery.get_service_url(service_name, path)
        
        if url:
            print(f"✅ 成功获取服务URL: {url}")
        else:
            print("⚠️  未获取到服务URL，可能是服务未注册")
        
        # 停止服务发现
        await ServiceDiscovery.stop_service_discovery()
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

async def run_all_tests():
    """
    运行所有测试
    """
    print("开始测试ServiceDiscovery类的功能...")
    
    await test_service_discovery_start_stop()
    await test_get_service_instances()
    await test_cache_mechanism()
    await test_get_service_instance()
    await test_get_service_url()
    
    print("\n所有测试完成！")

if __name__ == "__main__":
    asyncio.run(run_all_tests())
