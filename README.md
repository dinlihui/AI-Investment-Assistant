# AI Investment Assistant

一个面向投资咨询场景的 AI 对话应用，前后端分离：前端负责豆包风格对话界面，后端基于 FastAPI 提供认证、会话与 DeepSeek 大模型接入能力。

> ⚠️ 本项目输出的所有内容仅供学习与参考，不构成任何投资建议。

## 功能特性

- 账号密码登录（JWT 鉴权，密码 bcrypt 加密存储）
- 类豆包风格的登录页与聊天界面（TDesign + TDesign Chat）
- 接入 DeepSeek 大模型，支持**非流式**与 **SSE 流式**两种回复方式
- 多轮对话上下文（当前为进程内临时记忆，重启后清空）
- 统一响应格式与全局异常处理
- 启动时自动创建数据库、数据表与默认管理员账号
- 自动生成 OpenAPI 文档（Swagger UI）

## 技术栈

### 前端

| 分类 | 技术 |
| --- | --- |
| 框架 | React 18 + TypeScript |
| 构建 | Vite 5 |
| UI 组件 | TDesign React |
| AI 对话组件 | @tdesign-react/chat |
| 状态管理 | Zustand |
| 路由 | React Router 6 |
| 请求 | Axios |

### 后端

| 分类 | 技术 |
| --- | --- |
| Web 框架 | FastAPI |
| ASGI 服务器 | Uvicorn |
| ORM | SQLAlchemy 2.0 |
| 数据库 | MySQL 8 + PyMySQL |
| 数据校验 | Pydantic v2 + pydantic-settings |
| 认证 | JWT（python-jose）+ bcrypt |
| HTTP 客户端 | httpx |
| 大模型 | DeepSeek API |

## 目录结构

```
.
├── backend/                        # FastAPI 后端
│   ├── app/
│   │   ├── main.py                 # 应用入口（CORS、异常、路由、启动初始化）
│   │   ├── config.py               # 配置（从 .env 加载）
│   │   ├── api/v1/                 # 路由层
│   │   │   ├── auth.py             # 登录 / 注册占位 / 当前用户
│   │   │   └── chat.py             # 非流式对话 / SSE 流式对话
│   │   ├── schemas/                # Pydantic 请求响应模型
│   │   ├── models/                 # SQLAlchemy ORM 模型
│   │   ├── services/               # 业务逻辑（认证、Agent）
│   │   └── core/                   # 数据库、JWT、异常、统一响应
│   ├── requirements.txt
│   └── .env.example                # 环境变量模板
│
└── frontend/                       # React 前端
    ├── src/
    │   ├── pages/Login/            # 登录页
    │   ├── pages/Chat/             # 聊天页（SSE 接入）
    │   ├── api/                    # Axios 封装与接口定义
    │   ├── router/                 # 路由与登录守卫
    │   ├── store/                  # Zustand 用户状态
    │   └── index.css               # 全局样式与聊天组件样式覆盖
    ├── vite.config.ts              # /api 代理到后端 8000
    └── package.json
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- MySQL 8.x（本地已启动）

### 1. 启动后端

```bash
cd backend
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
copy .env.example .env            # Windows，然后按下方说明填写
python -m uvicorn app.main:app --reload --port 8000
```

`.env` 关键配置：

```ini
# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=你的数据库密码
MYSQL_DATABASE=investment_agent

# DeepSeek
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_TIMEOUT=120
```

首次启动会自动完成：

1. 创建数据库 `investment_agent`（不存在时）
2. 创建 `t_user`、`t_session`、`t_message` 表
3. 写入默认管理员账号 **admin / admin123**

后端地址：<http://localhost:8000>，接口文档：<http://localhost:8000/docs>

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 <http://localhost:5173>，使用 `admin / admin123` 登录。

开发环境下 Vite 已将 `/api` 代理到 `http://localhost:8000`，无需额外配置跨域。

## 接口说明

统一响应格式：

```json
{ "code": 0, "message": "success", "data": {} }
```

| 方法 | 路径 | 说明 | 鉴权 |
| --- | --- | --- | --- |
| GET | `/health` | 健康检查 | 否 |
| POST | `/api/v1/auth/login` | 账号密码登录，返回 JWT | 否 |
| POST | `/api/v1/auth/register` | 注册（占位，待实现） | 否 |
| GET | `/api/v1/auth/me` | 获取当前用户信息 | 是 |
| POST | `/api/v1/chat` | 非流式对话，返回完整回复 | 否 |
| POST | `/api/v1/chat/stream` | SSE 流式对话 | 否 |
| GET | `/api/v1/chat/history` | 聊天历史（占位） | 否 |

### 对话请求示例

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d "{\"prompt\":\"什么是市盈率\",\"session_id\":\"demo-1\"}"
```

流式接口每次推送一段增量文本：

```
data: {"content": "市盈率"}

data: {"content": "是股价"}
```

携带相同 `session_id` 即可获得多轮上下文；也可以通过 `history` 字段显式传入历史消息。

## 前端接入说明

聊天页通过 `@tdesign-react/chat` 的 `ChatBot` 组件接入 SSE：

- `endpoint`: `/api/v1/chat/stream`
- `transport`: `sse`
- `onRequest`: 补充 `session_id` 与请求体
- `onMessage`: 取出后端推送的 `content` 增量并拼接

## 已知限制 / Roadmap

- [ ] 会话与消息落库（`t_session` / `t_message` 已预留），支持多会话侧边栏
- [ ] 完善注册、用户管理与权限校验
- [ ] 对话接口接入登录鉴权
- [ ] 引入 Alembic 管理数据库迁移
- [ ] 补充 pytest 接口测试
- [ ] 增加 Dockerfile / docker-compose 一键部署
- [ ] 接入工具调用与 RAG，增强投研分析能力

## 安全说明

- `.env` 已被 `.gitignore` 忽略，请勿将真实密钥与数据库密码提交到仓库
- 生产环境务必修改 `SECRET_KEY`、默认管理员密码，并限制 CORS 来源
