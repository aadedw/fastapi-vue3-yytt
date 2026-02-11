# 构建阶段
FROM library/node:20.19-slim AS builder
WORKDIR /app

# 设置npm镜像源
RUN npm config set registry https://registry.npmmirror.com \
    && npm config set cache /tmp/npm-cache

# 复制package.json和package-lock.json
COPY package*.json ./

# 安装依赖（添加重试机制）
RUN npm install --no-cache || npm install --no-cache || npm install --no-cache

# 复制源代码
COPY . .

# 执行docker构建命令
RUN npm run build:docker

# 清理临时文件
RUN rm -rf /tmp/npm-cache

# 运行阶段
FROM nginx:latest
WORKDIR /usr/share/nginx/html

# 复制构建产物
COPY --from=builder /app/dist .

# 暴露端口
EXPOSE 80

# 启动nginx
CMD ["nginx", "-g", "daemon off;"]