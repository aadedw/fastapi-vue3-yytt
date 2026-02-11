#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试auth_client.py中的get_current_user方法
"""

import asyncio
import sys
import os

# 添加项目根目录到Python路径
sys.path.append('/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend')

from common.auth_client import get_auth_client

async def test_get_current_user():
    """测试获取当前用户信息"""
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXkiOiJiMDFjNjZkYzJjNThkYzZhMGFhYmZlMjE0NDI1NmJlMzYyMjZkZTM3OGJmODdmNzJjMGM3OTVkZGE2N2Y0ZDU1IiwidXNlciI6ImFkbWluIiwic3ViIjoiMSIsInVzZXJfaWQiOiIxIiwidXNlcl9uYW1lIjoiYWRtaW4iLCJkZXB0X25hbWUiOiJcdTc4MTRcdTUzZDFcdTkwZThcdTk1ZTgiLCJzZXNzaW9uX2lkIjoiMzE2ODg3Y2QtMjIxYS00MGJhLWJhMjAtNzBjODMxMWFlN2RlIiwibG9naW5faW5mbyI6bnVsbCwiZXhwIjoxNzY4OTAzODI4fQ.aR9bsxoepWKCuQJmr48UlQqrMd10cv5Ydtwc8l0ay4s"
    
    print("开始测试auth_client.get_current_user方法...")
    
    try:
        # 创建认证客户端 - 直接指定认证服务地址为localhost:19098
        auth_client = get_auth_client(auth_host='localhost', auth_port=19098)
        
        # 调用获取用户信息方法
        user_info = await auth_client.get_current_user(token)
        
        print(f"\n获取到的用户信息: {user_info}")
        print(f"\n用户信息类型: {type(user_info)}")
        print(f"\n用户信息键: {user_info.keys()}")
        
        # 检查是否包含必要的字段
        required_fields = ['permissions', 'roles', 'user']
        for field in required_fields:
            print(f"\n{field} 字段存在: {field in user_info}")
            if field in user_info:
                print(f"{field} 字段值: {user_info[field]}")
                print(f"{field} 字段类型: {type(user_info[field])}")
        
    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await auth_client.close()

if __name__ == "__main__":
    asyncio.run(test_get_current_user())
