#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试认证服务响应数据到CurrentUserModel的转换
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append('/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend')

from module_admin.entity.vo.user_vo import CurrentUserModel

def test_data_conversion():
    """测试认证服务响应数据到CurrentUserModel的转换"""
    # 从curl命令获取的认证服务响应数据
    auth_response = {
        "code": 200,
        "msg": "操作成功",
        "permissions": ["*:*:*"],
        "roles": ["admin"],
        "user": {
            "userId": 1,
            "deptId": 103,
            "userName": "admin",
            "nickName": "超级管理员",
            "userType": "00",
            "email": "niangao@163.com",
            "phonenumber": "15888888888",
            "sex": "1",
            "avatar": "",
            "password": "a2.OqgVpMkIW3hF64xMtMnu",
            "status": "0",
            "delFlag": "0",
            "loginIp": "127.0.0.1",
            "loginDate": "2026-01-15T04:22:47",
            "pwdUpdateDate": "2026-01-14T10:19:39",
            "createBy": "admin",
            "createTime": "2026-01-14T10:19:39",
            "updateBy": "",
            "updateTime": None,
            "remark": "管理员",
            "admin": True,
            "postIds": "1",
            "roleIds": "1",
            "dept": {
                "deptId": 103,
                "parentId": 101,
                "ancestors": "0,100,101",
                "deptName": "研发部门",
                "orderNum": 1,
                "leader": "年糕",
                "phone": "15888888888",
                "email": "niangao@qq.com",
                "status": "0",
                "delFlag": "0",
                "createBy": "admin",
                "createTime": "2026-01-14T10:19:39",
                "updateBy": "",
                "updateTime": None
            },
            "role": [
                {
                    "roleId": 1,
                    "roleName": "超级管理员",
                    "roleKey": "admin",
                    "roleSort": 1,
                    "dataScope": "1",
                    "menuCheckStrictly": None,
                    "deptCheckStrictly": None,
                    "status": "0",
                    "delFlag": "0",
                    "createBy": "admin",
                    "createTime": "2026-01-14T10:19:39",
                    "updateBy": "",
                    "updateTime": None,
                    "remark": "超级管理员",
                    "admin": False
                }
            ]
        },
        "isDefaultModifyPwd": False,
        "isPasswordExpired": False,
        "success": True,
        "time": "2026-01-19T10:17:19.908429"
    }
    
    print("开始测试认证服务响应数据到CurrentUserModel的转换...")
    
    try:
        # 尝试将响应数据转换为CurrentUserModel
        current_user = CurrentUserModel(**auth_response)
        
        print("\n转换成功！")
        print(f"\nCurrentUserModel实例: {current_user}")
        print(f"\n权限信息: {current_user.permissions}")
        print(f"角色信息: {current_user.roles}")
        print(f"用户信息: {current_user.user}")
        print(f"是否初始密码修改提醒: {current_user.is_default_modify_pwd}")
        print(f"密码是否过期提醒: {current_user.is_password_expired}")
        
    except Exception as e:
        print(f"\n转换失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_data_conversion()
