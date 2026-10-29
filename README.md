# AI Infra Playground

一个用于学习 AI 基础设施与后端服务开发的实践项目。从简单的联系人管理服务出发，逐步学习 API 开发、数据库操作、自动化测试、Docker 容器化和数据持久化。

项目以小规模、可运行、便于迭代为设计目标，帮助理解基础服务从代码开发到容器部署的完整流程。

## 项目特点

- 使用 Python 和 FastAPI 构建 HTTP API。
- 使用 SQLite 存储联系人数据。
- 支持联系人查询、创建、更新和删除。
- 使用 pytest 编写自动化测试。
- 使用 Docker 构建镜像并运行服务。
- 使用数据库文件挂载实现容器重建后的数据持久化。

## 技术栈

| 技术 | 用途 |
| --- | --- |
| C | 联系人相关的底层逻辑与数据操作练习 |
| Python 3.11 | 服务端开发 |
| FastAPI | HTTP API 框架 |
| Uvicorn | ASGI 服务运行器 |
| SQLite | 关系型数据库 |
| pytest | 自动化测试 |
| Docker | 应用容器化与部署 |

## 项目架构

```text
客户端
  |
  | HTTP 请求
  v
FastAPI + Uvicorn
  |
  v
SQLite 数据库
  |
  v
联系人数据

Docker 负责打包和运行 Python 服务。
```

当前 Python 服务通过 SQLite 管理联系人数据。仓库中的 C 代码是独立的底层逻辑练习，目前不应将其描述为已经集成到 FastAPI 请求处理流程中。

## 项目目录

```text
ai-infra-playground/
├── contacts/                 # C 代码、CSV 数据等
├── examples/                 # 示例程序
├── serving/
│   ├── app/
│   │   ├── main.py            # FastAPI 路由与数据模型
│   │   └── db.py              # SQLite 数据访问逻辑
│   ├── requirements.txt       # 服务运行依赖
│   └── Dockerfile             # Docker 镜像构建配置
├── tests/
│   └── test_health.py         # API 自动化测试
├── data/                      # 本地持久化数据库目录
├── .dockerignore              # Docker 构建上下文排除规则
├── .gitignore                 # Git 忽略规则
├── requirements-dev.txt       # 开发与测试依赖
└── README.md
```

## 环境要求

- Python 3.11 或兼容版本
- Docker Desktop 或其他支持 Docker 的环境
- Git（用于获取和管理项目代码）

以下命令以 Linux、macOS 或 Ubuntu/WSL 环境为例。

## 本地开发

### 1. 创建虚拟环境

在项目根目录执行：

```bash
cd ~/projects/ai-infra
python3 -m venv .venv
source .venv/bin/activate
```

Windows 原生终端的虚拟环境激活命令为：

```powershell
.venv\Scripts\Activate.ps1
```

### 2. 安装依赖

安装运行和测试所需的依赖：

```bash
python -m pip install -r requirements-dev.txt
```

### 3. 启动服务

```bash
cd serving
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后，可以通过以下地址访问：

- 首页：<http://localhost:8000/>
- 健康检查：<http://localhost:8000/health>
- 联系人列表：<http://localhost:8000/contacts>
- API 交互文档：<http://localhost:8000/docs>

按 `Ctrl+C` 可以停止本地服务。

## API 接口

### 接口概览

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| GET | `/` | 首页欢迎信息 |
| GET | `/health` | 健康检查 |
| GET | `/contacts` | 查询联系人列表 |
| GET | `/contacts/{contact_id}` | 查询指定联系人 |
| POST | `/contacts` | 创建联系人 |
| PUT | `/contacts/{contact_id}` | 更新指定联系人 |
| DELETE | `/contacts/{contact_id}` | 删除指定联系人 |

### 查询联系人

```bash
curl "http://localhost:8000/contacts?limit=5"
```

支持以下查询参数：

- `limit`：返回数量，默认 100，范围为 1–1000。
- `offset`：分页偏移量，默认 0。
- `q`：按姓名或邮箱进行子串匹配。
- `name`：按姓名进行子串匹配。

例如：

```bash
curl "http://localhost:8000/contacts?name=Alice"
```

### 创建联系人

```bash
curl -i -X POST "http://localhost:8000/contacts" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "TestUser",
    "phone": "12345678901",
    "email": "testuser@example.com",
    "address": "Ningbo",
    "note": "API test"
  }'
```

成功时返回 `201 Created` 和新建联系人的 JSON 数据。

`name`、`phone` 和 `email` 不能为空或仅包含空白字符。

### 查询指定联系人

```bash
curl -i "http://localhost:8000/contacts/1"
```

成功时返回 `200 OK`。如果联系人不存在，返回 `404 Not Found`。

### 更新联系人

```bash
curl -i -X PUT "http://localhost:8000/contacts/1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Updated",
    "phone": "13800138000",
    "email": "alice@example.com",
    "address": "Hangzhou",
    "note": "Updated record"
  }'
```

更新接口使用完整的联系人请求数据，而不是只提交需要修改的字段。

### 删除联系人

```bash
curl -i -X DELETE "http://localhost:8000/contacts/1"
```

成功时返回 `204 No Content`。如果联系人不存在，返回 `404 Not Found`。

注意：以上示例中的 ID 仅作演示。请勿在重要数据上直接执行修改或删除操作。

## 自动化测试

在项目根目录执行：

```bash
source .venv/bin/activate
PYTHONPATH=serving python -m pytest -v
```

当前测试覆盖：

- 健康检查接口。
- 联系人列表接口。
- 创建联系人。
- 空白姓名的参数校验。
- 创建联系人后查询该联系人。

测试使用独立的临时 SQLite 数据库，避免将测试数据写入日常使用的数据库。

## Docker 部署

### 1. 构建镜像

在项目根目录执行：

```bash
docker build -f serving/Dockerfile -t ai-infra-playground .
```

这里使用项目根目录作为构建上下文，因此 Docker 可以访问 `serving/` 和 `contacts/` 目录。

### 2. 创建持久化数据库文件

首次运行前，创建数据库目录和空数据库文件：

```bash
mkdir -p data
touch data/contacts.db
```

应用启动时会初始化数据库表，并根据当前项目的数据初始化逻辑导入数据或填充初始记录。

如果已有数据库，请先备份并使用现有数据库文件，不要用空文件覆盖它。

### 3. 启动容器

```bash
docker run -d \
  --name ai-infra-api \
  -p 8000:8000 \
  --mount type=bind,source="$(pwd)/data/contacts.db",target=/app/serving/app/contacts.db \
  ai-infra-playground
```

说明：

- `-d`：在后台运行容器。
- `--name`：为容器指定名称。
- `-p 8000:8000`：将主机的 8000 端口映射到容器的 8000 端口。
- `--mount`：将主机数据库文件挂载到容器内应用使用的数据库路径。

挂载文件前，必须确保主机上的源文件已经存在。

### 4. 验证服务

查看容器状态：

```bash
docker ps
```

检查健康状态：

```bash
curl http://localhost:8000/health
```

预期响应：

```json
{"status": "ok"}
```

查询联系人：

```bash
curl "http://localhost:8000/contacts?limit=5"
```

查看运行日志：

```bash
docker logs ai-infra-api
```

### 5. 停止和重新启动容器

停止容器：

```bash
docker stop ai-infra-api
```

重新启动已有容器：

```bash
docker start ai-infra-api
```

停止容器并不等于删除容器。

如果容器已存在，不要直接重复执行相同的 `docker run --name` 命令。应先检查现有容器状态，避免名称冲突。

## 数据持久化

Docker 容器的可写层属于容器自身。删除容器时，其中没有独立保存的数据可能会丢失。

本项目通过 bind mount 将主机上的数据库文件挂载到容器内部：

```text
主机
└── data/
    └── contacts.db
          |
          | bind mount
          v
容器
└── /app/serving/app/contacts.db
```

这样，即使删除并重新创建容器，数据库文件仍保留在主机上。只要新容器挂载同一份数据库文件，就可以继续访问已有数据。

重建容器前应确认数据库文件存在，并且没有其他进程正在以不安全的方式同时写入该数据库。

## 当前项目的学习目标

通过这个项目逐步掌握：

- HTTP 请求、响应和状态码。
- FastAPI 路由、请求模型和依赖注入。
- SQLite 连接管理与 CRUD 操作。
- 自动化测试和测试数据库隔离。
- Docker 镜像、容器、端口映射和 bind mount。
- 应用生命周期与数据持久化之间的区别。

## 后续计划

- 增加更多 API 自动化测试。
- 进一步完善配置管理和错误处理。
- 学习 Docker Compose。
- 使用 GitHub Actions 自动运行测试。
- 探索日志、监控和服务部署。
- 研究 C 组件与 Python 服务之间的集成方式。

## 总结

AI Infra Playground 是一个持续迭代的学习项目，当前重点是构建一个可以运行、测试和容器化部署的基础 API 服务。

通过从小项目开始实践，逐步建立对后端服务、数据库、容器运行环境和基础设施工程的理解。
