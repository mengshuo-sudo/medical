# 医院患者病历综合管理系统

基于需求文档完成了后端技术栈基础部署，当前版本包含以下内容：

- FastAPI 基础启动入口与 `/docs` 接口文档
- MySQL 8.0 的 `docker compose` 部署配置
- SQLAlchemy 2.0 数据模型，覆盖文档要求的 8 张业务表和 1 张操作日志表
- PyJWT 登录鉴权与默认管理员初始化
- CORS、统一响应结构、全局异常处理
- `openpyxl` 依赖预置，便于后续实现 Excel 导出接口

## 目录结构

```text
backend/
  app/
    api/
    core/
    models/
    schemas/
    main.py
  requirements.txt
  .env.example
docker-compose.yml
```

## 启动步骤

1. 启动 MySQL

```bash
docker compose up -d mysql
```

如果本机 3306 端口已被占用，可在项目根目录新建 `.env`，写入：

```text
MYSQL_EXPOSE_PORT=3307
```

2. 准备后端环境

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

3. 启动 FastAPI

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. 访问接口文档

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- 健康检查: [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)

## 默认管理员

- 用户名：`admin`
- 密码：`admin123`

首次启动后端时，如果数据库中不存在该用户，系统会自动初始化。

## 当前完成范围

当前阶段完成的是“技术栈部署 + 基础项目骨架”。完整业务接口、Service 分层实现、分页查询、日志自动写入、Excel 导出与统计接口还需要在此基础上继续开发。

## 可选：用容器启动后端

如果需要把后端也放进容器（会触发镜像构建与拉取），使用：

```bash
docker compose --profile backend up -d
```
