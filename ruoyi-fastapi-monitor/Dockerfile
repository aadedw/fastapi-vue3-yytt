# 基于Python 3.10的官方镜像
FROM python:3.10.19

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE 1

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc-dev \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# 安装Python依赖
COPY requirements.txt /app/
RUN pip install --no-cache-dir -i https://mirrors.aliyun.com/pypi/simple/ -r requirements.txt

# 复制应用代码
COPY . /app/

# 暴露端口
EXPOSE 9200

# 创建日志目录
RUN mkdir -p /app/logs

# 设置启动命令
CMD ["python", "app.py"]
