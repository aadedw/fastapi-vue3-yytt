#!/usr/bin/env node
// 提取前端路由信息的Node.js脚本
const fs = require('fs');
const path = require('path');

// 读取路由文件
const routerFilePath = path.join(__dirname, 'ruoyi-fastapi-frontend', 'src', 'router', 'index.js');
const content = fs.readFileSync(routerFilePath, 'utf-8');

// 提取路由数组定义
const constantRoutesMatch = content.match(/export const constantRoutes = \[(.*?)\]/s);
const dynamicRoutesMatch = content.match(/export const dynamicRoutes = \[(.*?)\]/s);

if (!constantRoutesMatch && !dynamicRoutesMatch) {
    console.error('未找到路由定义');
    process.exit(1);
}

// 解析路由数组
function parseRoutes(routeArrayStr, routeType) {
    // 替换特殊语法，使其可以被eval解析
    let processed = routeArrayStr
        .replace(/Layout/g, '"Layout"')
        .replace(/\(\) => import\('([^']+)'\)/g, '"() => import(\'$1\')"')
        .replace(/noRedirect/g, '"noRedirect"')
        .replace(/\/\*[\s\S]*?\*\//g, '') // 移除注释
        .replace(/\n\s*,\s*\n/g, '\n') // 移除多余的逗号
        .trim();
    
    try {
        // 构建完整的表达式
        const expr = `[${processed}]`;
        // 使用Function构造函数而不是eval，更安全
        const routes = new Function(`return ${expr}`)();
        
        // 扁平化路由结构
        const flattened = [];
        
        function flattenRoute(route, parentPath = '') {
            const fullPath = route.path.startsWith('/') ? route.path : parentPath + '/' + route.path;
            
            flattened.push({
                type: routeType,
                path: fullPath,
                name: route.name || '',
                component: route.component || '',
                title: route.meta?.title || '',
                icon: route.meta?.icon || '',
                file: '/src/router/index.js'
            });
            
            // 处理子路由
            if (route.children) {
                route.children.forEach(child => {
                    flattenRoute(child, fullPath);
                });
            }
        }
        
        routes.forEach(route => flattenRoute(route));
        return flattened;
    } catch (error) {
        console.error('解析路由失败:', error);
        return [];
    }
}

// 解析路由
const constantRoutes = constantRoutesMatch ? parseRoutes(constantRoutesMatch[1], 'constantRoutes') : [];
const dynamicRoutes = dynamicRoutesMatch ? parseRoutes(dynamicRoutesMatch[1], 'dynamicRoutes') : [];

// 合并路由
const allRoutes = [...constantRoutes, ...dynamicRoutes];

// 输出为JSON
console.log(JSON.stringify(allRoutes, null, 2));
