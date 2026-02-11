#!/bin/bash

# 清理之前的日志，避免重复输出
> /usr/local/apisix/logs/error.log 2>/dev/null || true
> /usr/local/apisix/logs/access.log 2>/dev/null || true

# 确保配置文件目录和日志目录存在并且有正确的权限
mkdir -p /usr/local/apisix/conf
mkdir -p /usr/local/apisix/logs
chmod 755 /usr/local/apisix/logs

# 强制停止所有Nginx和OpenResty进程
killall -9 nginx openresty 2>/dev/null || true
# 等待进程完全退出
sleep 2

# 直接生成简化的config.yaml文件
cat > /usr/local/apisix/conf/config.yaml <<EOF
apisix:
  admin:
    allow_admin: "0.0.0.0/0"
    admin_key:
      - name: "admin"
        key: "admin_key"
        role: admin
    api_prefix: /apisix/admin
  node_listen: 9080
  enable_ipv6: false
  log_level: "info"
  error_log: "/usr/local/apisix/logs/error.log"
  access_log: "/usr/local/apisix/logs/access.log"
  enable_admin_cors: true

etcd:
  host:
    - "http://172.18.0.3:2379"  # 使用etcd容器的实际IP地址
  prefix: /apisix
  timeout: 30

discovery:
  consul:
    servers:
      - "http://consul:8500"
    prefix: /apisix

plugins:
  - proxy-rewrite
  - cors
  - limit-count
  - prometheus
EOF

# 重新生成完整的配置文件，确保格式正确
cat > /usr/local/apisix/conf/config.yaml <<'EOF'
apisix:
  admin:
    allow_admin: "0.0.0.0/0"
    admin_key:
      - name: "admin"
        key: "admin_key"
        role: admin
    api_prefix: /apisix/admin
  node_listen: 9080
  enable_ipv6: false
  log_level: "info"
  error_log: "/usr/local/apisix/logs/error.log"
  access_log: "/usr/local/apisix/logs/access.log"
  enable_admin_cors: true

etcd:
  host:
    - "http://172.18.0.3:2379"  # 使用etcd容器的实际IP地址
  prefix: /apisix
  timeout: 30

discovery:
  consul:
    servers:
      - "http://consul:8500"
    prefix: /apisix

plugins:
  - proxy-rewrite
  - cors
  - limit-count
  - prometheus
EOF

# 确保配置文件权限正确
chmod 644 /usr/local/apisix/conf/config.yaml

# 检查etcd配置是否正确
echo "=== 当前etcd配置 ==="
grep -A 10 "etcd:" /usr/local/apisix/conf/config.yaml

# 确保日志文件存在并设置正确的权限
if [ ! -e /usr/local/apisix/logs/access.log ]; then
  ln -sf /dev/stdout /usr/local/apisix/logs/access.log
fi
if [ ! -e /usr/local/apisix/logs/error.log ]; then
  ln -sf /dev/stderr /usr/local/apisix/logs/error.log
fi

# 生成必要的nginx.conf文件
cat > /usr/local/apisix/conf/nginx.conf <<'EOF'
worker_processes auto;
error_log logs/error.log info;

events {
    worker_connections 1024;
}

http {
    include       mime.types;
    default_type  application/octet-stream;

    log_format  main  '$remote_addr - $remote_user [$time_local] "$request" '
                      '$status $body_bytes_sent "$http_referer" '
                      '"$http_user_agent" "$http_x_forwarded_for"';

    access_log  logs/access.log  main;

    sendfile        on;
    keepalive_timeout  65;

    # APISIX配置
    include /usr/local/apisix/conf/nginx_http.conf;
    include /usr/local/apisix/conf/nginx_stream.conf;
    include /usr/local/apisix/conf/nginx/conf.d/*.conf;
}
EOF

# 确保目录结构存在
mkdir -p /usr/local/apisix/conf/nginx/conf.d

# 尝试使用killall停止进程，如果失败则使用pkill
killall -9 nginx openresty 2>/dev/null || pkill -9 nginx openresty 2>/dev/null || true
# 等待进程完全退出
sleep 2

# 跳过apisix init命令，直接启动服务
# apisix init

# 重启APISIX服务
apisix restart

# 直接使用OpenResty启动，并确保日志正确输出，指定APISIX的nginx.conf配置文件
/usr/local/openresty/bin/openresty -p /usr/local/apisix -c /usr/local/apisix/conf/nginx.conf -g "daemon off;" 2>&1
