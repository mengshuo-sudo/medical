# 医院患者病历综合管理系统

一个基于 `FastAPI + MySQL + Vue 3 + TypeScript + Vite` 的前后端分离项目，用于完成医院场景下的患者、病历、检查检验、费用账单、用户权限与系统日志等综合管理。

本项目提供：

- 后端 REST API 与 Swagger 接口文档
- 前端管理界面与登录鉴权
- MySQL 数据库存储
- 管理员 / 医生 两类角色权限控制
- 一键启动脚本，适合课程作业演示与本地开发

## 项目功能

系统目前包含以下主要模块：

- 登录认证
- 首页统计看板
- 患者管理
- 医生管理
- 医生排班查看
- 病历管理
- 检查检验管理
- 费用账单管理
- 用户管理
- 系统日志
- 个人中心

## 技术栈

### 后端

- `FastAPI`
- `SQLAlchemy 2.x`
- `MySQL 8.0`
- `PyJWT`
- `Uvicorn`

### 前端

- `Vue 3`
- `TypeScript`
- `Vite`
- `Pinia`
- `Vue Router`
- `Element Plus`
- `ECharts`

## 目录结构

```text
.
├─ backend/                  # 后端项目
│  ├─ app/
│  │  ├─ api/                # 路由
│  │  ├─ core/               # 配置、数据库、异常、鉴权
│  │  ├─ models/             # 数据模型
│  │  ├─ schemas/            # 请求/响应模型
│  │  ├─ services/           # 业务逻辑
│  │  └─ main.py             # 后端入口
│  ├─ .env.example
│  └─ requirements.txt
├─ frontend/                 # 前端项目
│  ├─ src/
│  │  ├─ api/                # 接口封装
│  │  ├─ components/         # 公共组件
│  │  ├─ layout/             # 布局
│  │  ├─ router/             # 路由
│  │  ├─ store/              # 状态管理
│  │  ├─ utils/              # 工具函数
│  │  └─ views/              # 页面
│  ├─ package.json
│  └─ vite.config.ts
├─ tools/                    # 辅助工具
├─ docker-compose.yml        # MySQL / 可选后端容器配置
├─ start-dev.bat             # 一键启动脚本
└─ README.md
```

## 运行环境

本项目默认在 Windows 本地开发环境下运行，建议提前安装：

- `Python 3.11+`
- `Node.js 18+`
- `npm`
- `Docker Desktop`

## 快速启动

推荐直接使用项目根目录下的一键启动脚本：

```bat
start-dev.bat
```

脚本会自动完成以下操作：

1. 检查 `Python`、`npm`、`Docker` 是否可用
2. 自动创建后端虚拟环境（若不存在）
3. 自动安装后端依赖
4. 自动安装前端依赖（若 `node_modules` 不存在）
5. 自动启动 `MySQL` 容器
6. 自动启动后端服务 `FastAPI`
7. 自动启动前端服务 `Vite`
8. 自动打开登录页面

启动完成后可访问：

- 前端登录页：`http://127.0.0.1:5173/login`
- 前端首页：`http://127.0.0.1:5173/`
- 后端接口文档：`http://127.0.0.1:8000/docs`
- 后端健康检查：`http://127.0.0.1:8000/api/health`

## 手动启动方式

如果不使用一键脚本，也可以分别启动数据库、后端和前端。

### 1. 启动 MySQL

在项目根目录执行：

```bash
docker compose up -d mysql
```

如果本机 `3306` 端口已被占用，可以在项目根目录新建 `.env` 文件并写入：

```env
MYSQL_EXPOSE_PORT=3307
```

### 2. 启动后端

进入后端目录并准备环境：

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

启动后端服务：

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

说明：

- 后端启动时会自动检查数据库是否存在
- 会自动创建所需数据表
- 如果数据库中不存在管理员账号，会自动初始化默认管理员

### 3. 启动前端

进入前端目录执行：

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

## 默认账号

系统首次启动后，如数据库中不存在管理员用户，会自动创建默认管理员：

- 用户名：`admin`
- 密码：`admin123`

对应配置来源于：

- `backend/.env`
- `backend/.env.example`
- `docker-compose.yml`

如需修改默认管理员信息，可修改以下配置项：

- `INIT_ADMIN_USERNAME`
- `INIT_ADMIN_PASSWORD`
- `INIT_ADMIN_REAL_NAME`
- `INIT_ADMIN_PHONE`

## 系统使用流程

### 启动流程

1. 运行 `start-dev.bat`
2. 等待数据库、后端、前端启动完成
3. 浏览器进入登录页
4. 使用默认管理员账号或已有账号登录系统

### 业务使用流程

系统的典型业务使用顺序如下：

1. 登录系统
2. 进入首页查看统计信息
3. 在患者管理中新增或查询患者
4. 在病历管理中为患者创建、编辑或查看病历
5. 在检查检验模块中登记相关检查项目与结果
6. 在费用账单模块中生成、查询或导出账单
7. 根据需要在系统日志中查看操作记录
8. 在个人中心维护当前账号信息

### 不同角色的使用重点

#### 管理员

管理员登录后可以使用：

- 首页统计
- 用户管理
- 医生管理
- 患者管理
- 病历管理
- 检查检验管理
- 费用账单管理
- 系统日志
- 个人中心

#### 医生

医生登录后主要使用：

- 个人中心
- 我的排班
- 患者管理
- 病历管理
- 检查检验管理
- 费用账单管理

## 接口文档

后端启动后可直接访问 Swagger：

- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

如需查看接口是否正常运行，可访问：

- [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)

## 停止项目

### 停止前后端

如果使用 `start-dev.bat` 启动：

- 直接关闭脚本新打开的前后端命令窗口即可

### 停止数据库

在项目根目录执行：

```bash
docker compose stop mysql
```

如需彻底移除容器：

```bash
docker compose down
```

## 常见问题

### 1. `Python`、`npm` 或 `Docker` 未找到

说明对应工具没有安装，或没有加入系统环境变量 `PATH`。

### 2. `3306` 端口被占用

可在项目根目录创建 `.env` 文件并配置：

```env
MYSQL_EXPOSE_PORT=3307
```

### 3. `8000` 或 `5173` 端口被占用

说明本机已有其他程序占用了后端或前端默认端口，需要先关闭冲突进程，或自行修改启动端口。

### 4. 登录失败

请先确认：

- MySQL 已正常启动
- 后端服务已正常启动
- 默认管理员账号是否已初始化
- `backend/.env` 中数据库配置是否正确

## 说明

本项目适合作为课程设计、毕业设计或本地演示项目使用。当前项目已经具备完整的基础运行能力与主要业务模块页面，后续仍可继续扩展：

- 更细粒度的权限控制
- 更完整的统计分析
- Excel 导出与报表功能增强
- 更完善的日志审计
- 部署到服务器的生产环境配置
