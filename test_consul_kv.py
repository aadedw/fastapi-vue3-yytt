import sys
import os

# 添加项目根目录到Python路径
sys.path.append('/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend')

from common.consul.consul_util import ConsulUtil

# 测试从Consul KV获取配置
try:
    env_value = ConsulUtil.get_kv('127.0.0.1', 8500, 'app/env')
    print(f"从Consul KV获取app/env的值: {env_value}")
    
    # 测试设置Consul KV配置
    ConsulUtil.set_kv('127.0.0.1', 8500, 'test/key', 'test_value')
    print("成功设置test/key的值为test_value")
    
    # 测试获取刚设置的配置
    test_value = ConsulUtil.get_kv('127.0.0.1', 8500, 'test/key')
    print(f"从Consul KV获取test/key的值: {test_value}")
    
    print("✅ Consul KV功能测试成功!")
except Exception as e:
    print(f"❌ Consul KV功能测试失败: {e}")
    import traceback
    traceback.print_exc()