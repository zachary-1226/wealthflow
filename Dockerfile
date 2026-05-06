# 使用官方轻量级 Python 3.11-slim 镜像作为基础镜像（已切换为国内稳定加速镜像源）
FROM docker.m.daocloud.io/library/python:3.11-slim


# 设置容器内的环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 全局设定工作目录为 /app
WORKDIR /app

# 安装必要的系统级依赖（如编译工具和 SSL 支持，以便后续安装某些 Python C-extensions）
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libssl-dev \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# 先单独拷贝依赖文件，利用 Docker 镜像层缓存优化构建速度
COPY requirements.txt .

# 安装应用依赖并清理 pip 缓存以减小镜像体积
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 将当前目录下的所有文件拷贝到容器的 /app 目录下（包含测试环境依赖的 .git 文件夹）
COPY . .

# 暴露 FastAPI 默认运行的端口 8000
EXPOSE 8000

# 默认启动命令，确保服务绑定到 0.0.0.0 而非 127.0.0.1
CMD ["uvicorn", "app.finance_api:app", "--host", "0.0.0.0", "--port", "8000"]
