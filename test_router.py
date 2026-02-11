import os
import sys
import importlib

# 获取项目根目录
project_root = os.path.abspath('/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend')
sys.path.insert(0, project_root)

# 测试查找controller目录下的文件
controller_files = []
for root, _dirs, files in os.walk(project_root):
    if os.path.basename(root) == 'controller':
        print(f'Found controller directory: {root}')
        for file in files:
            if file.endswith('.py') and not file.startswith('__'):
                file_path = os.path.join(root, file)
                controller_files.append(file_path)
                print(f'Found controller file: {file_path}')

print(f'Total controller files found: {len(controller_files)}')

# 测试导入健康检查控制器
health_controller_path = '/home/zyzyz/RuoYi-Vue3-FastAPI/ruoyi-fastapi-backend/module_admin/controller/health_controller.py'
relative_path = os.path.relpath(health_controller_path, project_root)
module_name = relative_path.replace(os.sep, '.')[:-3]
print(f'\nHealth controller module name: {module_name}')

try:
    module = importlib.import_module(module_name)
    print(f'Successfully imported module: {module_name}')
    
    # 检查模块中的路由实例
    for attr_name in dir(module):
        attr = getattr(module, attr_name)
        if hasattr(attr, '__class__'):
            print(f'Attribute: {attr_name}, Type: {attr.__class__.__name__}')
            if hasattr(attr, 'auto_register'):
                print(f'  auto_register: {attr.auto_register}')
            if hasattr(attr, 'prefix'):
                print(f'  prefix: {attr.prefix}')
except Exception as e:
    print(f'Error importing module: {e}')
    import traceback
    traceback.print_exc()