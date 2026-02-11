#!/usr/bin/env python3
"""
提取所有微服务及前端的路由信息并生成文档
"""
import os
import re
import json
from typing import Dict, List, Tuple


def extract_backend_routes(project_root: str) -> List[Dict]:
    """
    提取所有后端微服务的路由信息
    :param project_root: 项目根路径
    :return: 路由信息列表
    """
    routes = []
    
    # 查找所有微服务
    services = ['apps', 'auth', 'backend', 'monitor']
    
    for service in services:
        service_path = os.path.join(project_root, f"ruoyi-fastapi-{service}")
        if not os.path.exists(service_path):
            continue
            
        # 查找该微服务下的所有controller文件
        controller_pattern = os.path.join(service_path, "**", "controller", "*.py")
        import glob
        controller_files = glob.glob(controller_pattern, recursive=True)
        
        for file_path in controller_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except Exception as e:
                continue
            
            # 提取APIRouterPro或APIRouter定义
            router_patterns = [
                # APIRouterPro with prefix parameter
                r'([\w_]+)\s*=\s*APIRouterPro\(.*?prefix\s*=\s*([\"\'])\s*([^\"\']+)\s*\2',
                # APIRouterPro with direct string parameter (first parameter)
                r'([\w_]+)\s*=\s*APIRouterPro\(\s*([\"\'])([^\"\']+)\s*\2',
                # APIRouter with prefix parameter
                r'([\w_]+)\s*=\s*APIRouter\(.*?prefix\s*=\s*([\"\'])\s*([^\"\']+)\s*\2',
            ]
            
            router_found = False
            for pattern in router_patterns:
                router_matches = re.finditer(pattern, content, re.DOTALL)
                for match in router_matches:
                    router_found = True
                    router_name = match.group(1)
                    
                    # 根据不同的正则表达式获取prefix
                    if len(match.groups()) >= 4:
                        prefix = match.group(3)
                    else:
                        prefix = match.group(2) if len(match.groups()) >= 3 else ''
                    
                    # 提取该路由组下的所有接口
                    route_pattern = fr'@{router_name}\.([a-z]+)\(\s*([\"\'])([^\"\']+)\2'
                    route_matches = re.finditer(route_pattern, content, re.DOTALL)
                    
                    for route_match in route_matches:
                        http_method = route_match.group(1)
                        path = route_match.group(3)
                        
                        # 提取summary
                        summary_pattern = fr'@{router_name}\.{http_method}\(.*?summary\s*=\s*([\"\'])([^\"\']+)\1'
                        summary_match = re.search(summary_pattern, content, re.DOTALL)
                        summary = summary_match.group(2) if summary_match else ''
                        
                        # 提取description
                        description_pattern = fr'@{router_name}\.{http_method}\(.*?description\s*=\s*([\"\'])([^\"\']+)\1'
                        description_match = re.search(description_pattern, content, re.DOTALL)
                        description = description_match.group(2) if description_match else ''
                        
                        # 清理路径中的引号和换行符
                        path = path.strip().replace('\'', '').replace('"', '')
                        
                        full_path = prefix.rstrip('/') + '/' + path.lstrip('/') if prefix else path
                        
                        routes.append({
                            'service': service,
                            'file': file_path.replace(project_root, ''),
                            'router': router_name,
                            'http_method': http_method.upper(),
                            'path': full_path,
                            'summary': summary,
                            'description': description
                        })
            
            # 如果没有找到APIRouter定义，尝试直接提取路由装饰器
            if not router_found:
                # 直接提取@app.xxx路由
                direct_route_pattern = r'@(?:app|router)\.([a-z]+)\(([^)]+)\)'
                direct_route_matches = re.finditer(direct_route_pattern, content, re.DOTALL)
                
                for route_match in direct_route_matches:
                    http_method = route_match.group(1)
                    route_params = route_match.group(2)
                    
                    # 提取path
                    path_pattern = r'([\"\'])\s*([^\"\']+)\s*\1'
                    path_match = re.search(path_pattern, route_params)
                    path = path_match.group(2) if path_match else ''
                    
                    routes.append({
                        'service': service,
                        'file': file_path.replace(project_root, ''),
                        'router': '',
                        'http_method': http_method.upper(),
                        'path': path,
                        'summary': '',
                        'description': ''
                    })
    
    return routes


def extract_frontend_routes(project_root: str) -> List[Dict]:
    """
    提取前端路由信息
    :param project_root: 项目根路径
    :return: 路由信息列表
    """
    routes = []
    
    # 前端路由文件路径
    frontend_path = os.path.join(project_root, "ruoyi-fastapi-frontend")
    router_file_path = os.path.join(frontend_path, "src", "router", "index.js")
    
    if not os.path.exists(router_file_path):
        return routes
    
    try:
        with open(router_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return routes
    
    # 简化提取逻辑，直接查找所有路由对象
    # 使用更简单的正则表达式，匹配路径定义
    route_patterns = [
        # 匹配 path: '/xxx' 的模式
        r'path\s*:\s*([\"\'])([^\"\']+)\1'
    ]
    
    # 同时查找路由类型
    array_names = ["constantRoutes", "dynamicRoutes"]
    current_array = ""
    
    # 逐行分析文件内容
    lines = content.split('\n')
    for i, line in enumerate(lines):
        # 更新当前路由数组类型
        for array_name in array_names:
            if array_name in line and "=" in line:
                current_array = array_name
                break
        
        # 检查是否是路由对象的开始
        if "path:" in line:
            # 提取path
            path_match = re.search(r'path\s*:\s*([\"\'])([^\"\']+)\1', line)
            if not path_match:
                continue
            
            path = path_match.group(2)
            
            # 提取其他路由信息
            name = ""
            component = ""
            title = ""
            icon = ""
            hidden = False
            
            # 查找后续行中的路由信息
            j = i
            while j < len(lines) and not lines[j].strip().startswith('}'):
                current_line = lines[j]
                
                # 提取name
                if not name and "name:" in current_line:
                    name_match = re.search(r'name\s*:\s*([\"\'])([^\"\']+)\1', current_line)
                    if name_match:
                        name = name_match.group(2)
                
                # 提取component
                if not component and "component:" in current_line:
                    component_match = re.search(r'component\s*:\s*([^,}]+)', current_line)
                    if component_match:
                        component = component_match.group(1).strip()
                
                # 提取meta
                if "meta:" in current_line:
                    # 查找meta对象的结束
                    meta_start = j
                    meta_end = j
                    bracket_count = 1
                    while meta_end < len(lines) and bracket_count > 0:
                        meta_end += 1
                        if meta_end < len(lines):
                            bracket_count += lines[meta_end].count('{') - lines[meta_end].count('}')
                    
                    # 提取meta内容
                    meta_content = '\n'.join(lines[meta_start:meta_end+1])
                    
                    # 提取title
                    title_match = re.search(r'title\s*:\s*([\"\'])([^\"\']+)\1', meta_content)
                    if title_match:
                        title = title_match.group(2)
                    
                    # 提取icon
                    icon_match = re.search(r'icon\s*:\s*([\"\'])([^\"\']+)\1', meta_content)
                    if icon_match:
                        icon = icon_match.group(2)
                    
                    # 提取hidden
                    hidden_match = re.search(r'hidden\s*:\s*(true|false)', meta_content)
                    if hidden_match:
                        hidden = hidden_match.group(1) == 'true'
                    
                    break
                
                j += 1
            
            routes.append({
                'type': current_array,
                'path': path,
                'name': name,
                'component': component,
                'meta': {
                    'title': title,
                    'icon': icon,
                    'hidden': hidden
                },
                'file': '/src/router/index.js'
            })
    
    return routes


def generate_markdown(backend_routes: List[Dict], frontend_routes: List[Dict], output_file: str):
    """
    生成Markdown格式的路由文档
    :param backend_routes: 后端路由列表
    :param frontend_routes: 前端路由列表
    :param output_file: 输出文件路径
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# 前后台路由URL文档\n\n")
        
        # 后端路由
        f.write("## 后端路由\n\n")
        f.write("| 微服务 | 模块 | HTTP方法 | 路径 | 描述 | 源文件 |\n")
        f.write("|--------|------|----------|------|------|--------|\n")
        
        # 按微服务和路径排序
        backend_routes.sort(key=lambda x: (x['service'], x['path']))
        
        for route in backend_routes:
            # 提取模块名
            module_match = re.match(r'/([^/]+)', route['path'])
            module = module_match.group(1) if module_match else '未知'
            
            f.write(f"| {route['service']} | {module} | {route['http_method']} | `{route['path']}` | {route['summary']} | {route['file']} |\n")
        
        # 前端路由
        f.write("\n## 前端路由\n\n")
        f.write("| 类型 | 路径 | 名称 | 组件 | 标题 | 图标 | 隐藏 | 源文件 |\n")
        f.write("|------|------|------|------|------|------|------|--------|\n")
        
        # 按路径排序
        frontend_routes.sort(key=lambda x: x['path'])
        
        for route in frontend_routes:
            title = route['meta'].get('title', '')
            icon = route['meta'].get('icon', '')
            hidden = route['meta'].get('hidden', False)
            hidden_str = '是' if hidden else '否'
            
            f.write(f"| {route['type']} | `{route['path']}` | {route['name']} | {route['component']} | {title} | {icon} | {hidden_str} | {route['file']} |\n")


if __name__ == "__main__":
    # 项目根路径
    project_root = os.path.dirname(os.path.abspath(__file__))
    
    # 提取后端路由
    backend_routes = extract_backend_routes(project_root)
    
    # 提取前端路由
    frontend_routes = extract_frontend_routes(project_root)
    
    # 生成文档
    output_file = os.path.join(project_root, "routes_documentation.md")
    generate_markdown(backend_routes, frontend_routes, output_file)
    
    print(f"路由文档已生成: {output_file}")
    print(f"后端路由数量: {len(backend_routes)}")
    print(f"前端路由数量: {len(frontend_routes)}")
