# WealthFlow

WealthFlow 是一个用于个人财务管理与分析的高效 FastAPI 后端 API 服务。

## 如何运行

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境变量
将 `.env.example` 复制并重命名为 `.env`，然后根据本地环境修改配置。

### 3. 启动服务
```bash
uvicorn app.finance_api:app --reload --host 0.0.0.0 --port 8000
```
