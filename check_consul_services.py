import requests
import json

# 检查Consul中的服务注册情况
try:
    response = requests.get('http://consul:8500/v1/catalog/services')
    if response.status_code == 200:
        services = response.json()
        print('Consul中注册的服务:', json.dumps(services, indent=2))
    else:
        print(f'Failed to get services: {response.status_code}')
    
    # 检查apps服务的具体信息
    response = requests.get('http://consul:8500/v1/catalog/service/apps')
    if response.status_code == 200:
        apps_service = response.json()
        print('\nApps服务的注册信息:', json.dumps(apps_service, indent=2))
    else:
        print(f'Failed to get apps service: {response.status_code}')
        
    # 检查后端服务的具体信息
    response = requests.get('http://consul:8500/v1/catalog/service/ruoyi-fastapi')
    if response.status_code == 200:
        backend_service = response.json()
        print('\n后端服务的注册信息:', json.dumps(backend_service, indent=2))
    else:
        print(f'Failed to get backend service: {response.status_code}')
        
except Exception as e:
    print(f'Error: {e}')