# TestCase Platform - 测试用例管理平台

一个类似 Qase.io 的测试用例管理平台，支持项目管理、模块管理、用例管理、执行管理和报告分析。

## 项目结构

```
/Users/huangyang/code/tests/
├── backend/                 # Python Flask 后端
│   ├── app.py              # Flask 应用入口
│   ├── database.py          # SQLAlchemy 数据库配置
│   ├── models/              # 数据模型
│   │   └── __init__.py     # User, Project, Module, TestSuite, TestCase, TestExecution, SuiteExecution, TestReport
│   └── routes/             # API 路由
│       ├── auth.py         # 认证相关 (登录/注册)
│       ├── projects.py     # 项目管理
│       ├── modules.py      # 模块管理
│       ├── cases.py        # 用例管理
│       ├── suites.py       # 测试套件
│       ├── executions.py   # 执行记录
│       ├── reports.py      # 报告
│       └── import_export.py # Excel 导入导出
├── frontend/               # React + Vite 前端
│   ├── src/
│   │   ├── api/            # API 客户端
│   │   │   └── index.js   # axios 实例和 API 方法
│   │   ├── components/    # 公共组件
│   │   │   └── Layout.jsx # 页面布局 (左侧导航栏)
│   │   ├── context/       # React Context
│   │   │   └── AuthContext.jsx
│   │   ├── pages/         # 页面组件
│   │   │   ├── Dashboard.jsx    # 仪表盘
│   │   │   ├── Projects.jsx     # 项目列表
│   │   │   ├── Cases.jsx        # 用例列表
│   │   │   ├── CaseCreate.jsx   # 批量创建用例
│   │   │   ├── Executions.jsx   # 执行记录
│   │   │   ├── Reports.jsx       # 报告
│   │   │   ├── Login.jsx        # 登录
│   │   │   └── Register.jsx      # 注册
│   │   ├── App.jsx        # 路由配置
│   │   └── main.jsx       # 入口文件
│   └── package.json
└── requirement.md         # 需求文档
```

## 技术栈

### 后端
- **Flask** - Python Web 框架
- **SQLAlchemy** - ORM (原生，非 Flask-SQLAlchemy)
- **Flask-JWT-Extended** - JWT 认证
- **Flask-CORS** - 跨域支持
- **bcrypt** - 密码哈希
- **openpyxl** - Excel 导入导出
- **SQLite** - 数据库

### 前端
- **React 18** - UI 框架
- **Vite** - 构建工具
- **React Router v6** - 路由
- **Tailwind CSS** - 样式
- **Lucide React** - 图标库
- **Recharts** - 图表
- **Axios** - HTTP 客户端

## 快速启动

### 后端

```bash
cd /Users/huangyang/code/tests/backend

# 激活虚拟环境 (如果使用 venv)
source venv/bin/activate

# 安装依赖
pip install flask flask-cors flask-jwt-extended openpyxl bcrypt

# 启动服务
python3 app.py
# 服务运行在 http://localhost:5001
```

### 前端

```bash
cd /Users/huangyang/code/tests/frontend

# 安装依赖
npm install

# 开发模式
npm run dev
# 服务运行在 http://localhost:5174

# 生产构建
npm run build
```

## 数据库

- **数据库文件**: `backend/testcase.db` (SQLite)
- **表结构**: 使用 SQLAlchemy 自动创建
- **关键表**:
  - `tb_users` - 用户
  - `tb_projects` - 项目
  - `tb_project_members` - 项目成员
  - `tb_modules` - 模块 (支持树形结构)
  - `tb_test_suites` - 测试套件
  - `tb_test_cases` - 测试用例
  - `tb_test_executions` - 用例执行记录
  - `tb_suite_executions` - 套件执行记录
  - `tb_test_reports` - 测试报告

## API 接口

所有 API 均以 `/api/v1` 为前缀，需要 JWT Token 认证。

### 认证接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /auth/register | 用户注册 |
| POST | /auth/login | 用户登录 |
| POST | /auth/logout | 退出登录 |
| GET | /auth/me | 获取当前用户信息 |

### 项目接口

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /projects | 获取项目列表 |
| POST | /projects | 创建项目 |
| GET | /projects/:id | 获取项目详情 |
| PUT | /projects/:id | 更新项目 |
| DELETE | /projects/:id | 删除项目 |

### 模块接口

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /modules/tree | 获取模块树形结构 |
| POST | /modules | 创建模块 |
| PUT | /modules/:id | 更新模块 |
| DELETE | /modules/:id | 删除模块 |

### 用例接口

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /cases | 获取用例列表 |
| POST | /cases | 创建用例 |
| PUT | /cases/:id | 更新用例 |
| DELETE | /cases/:id | 删除用例 |
| POST | /cases/bulk_delete | 批量删除 |
| POST | /cases/:id/clone | 克隆用例 |

### Excel 导入导出

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /cases/export | 导出用例为 Excel |
| POST | /cases/import | 从 Excel 导入用例 |
| GET | /cases/template | 下载导入模板 |

## 数据模型

### User (用户)
```python
id, username, email, password_hash, phone, role, created_at
```

### Project (项目)
```python
id, name, key, description, status, owner_id, created_at
```
- `key`: 项目唯一标识，如 "TEST"
- `status`: active/inactive

### Module (模块)
```python
id, project_id, parent_id, name, type, sort_order, created_by_id
```
- 支持树形结构 (parent_id 自关联)

### TestSuite (测试套件)
```python
id, name, project_id, module_id, description, created_by_id
```

### TestCase (测试用例)
```python
id, case_no, title, project_id, module_id, suite_id
priority, status, preconditions, test_steps, test_data, tags
created_by_id, updated_by_id, created_at, updated_at
```
- `case_no`: 用例编号，格式 "TEST-001"
- `priority`: P0/P1/P2/P3
- `status`: draft/review/approved/published
- `test_steps`: JSON 格式存储步骤
- `tags`: JSON 数组存储标签

### TestExecution (用例执行)
```python
id, case_id, suite_execution_id, executor_id, status
environment, actual_result, failure_reason
started_at, completed_at, duration
```
- `status`: pending/passed/failed/blocked/skipped

### SuiteExecution (套件执行)
```python
id, name, project_id, suite_id, executor_id, environment
total_count, passed_count, failed_count, blocked_count, skipped_count
started_at, completed_at, duration
```

## 前端路由

| 路径 | 组件 | 描述 |
|------|------|------|
| /login | Login | 登录页 |
| /register | Register | 注册页 |
| /dashboard | Dashboard | 仪表盘 |
| /projects | Projects | 项目列表 |
| /cases | Cases | 用例列表 |
| /cases/new | CaseCreate | 批量创建用例 |
| /executions | Executions | 执行记录 |
| /reports | Reports | 报告 |

## 测试账号

- 用户名: `test`
- 密码: `test123`

## 开发注意事项

### 后端
1. 使用原生 SQLAlchemy 而非 Flask-SQLAlchemy (Flask 3.0 兼容性)
2. JWT subject 必须是字符串类型
3. 使用 scoped_session 保证线程安全
4. 路由通过 Blueprint 组织

### 前端
1. API 基础 URL 配置在 `vite.config.js` 的环境变量中
2. 使用 `useAuth` Hook 管理认证状态
3. 路由受 `ProtectedRoute` 保护
4. Tailwind CSS 用于所有样式
5. 表格支持横向滚动 (`overflow-x-auto`)
6. 组件采用 Flexbox 布局，避免绝对定位

## 常见问题

### Q: 后端启动失败，提示模块找不到
A: 确保已安装所有依赖 `pip install flask flask-cors flask-jwt-extended openpyxl bcrypt`

### Q: 前端构建报错
A: 确保在 frontend 目录下执行 `npm install`

### Q: 图表组件报错 "width(-1) and height(-1)"
A: 给 ResponsiveContainer 指定固定的 height 值

### Q: 如何修改 API 地址
A: 修改 `frontend/.env` 文件中的 `VITE_API_URL`
