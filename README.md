# 简易博客项目

一个基于 FastAPI + MySQL 的简洁博客系统，支持亮暗主题切换。

## 技术栈

- **后端**: FastAPI
- **数据库**: MySQL
- **前端**: HTML + CSS + JavaScript (Jinja2 模板)
- **富文本编辑**: Quill.js

## 项目结构

```
simple_blog/
├── app/
│   ├── main.py          # 应用入口
│   ├── config.py        # 配置
│   ├── database.py      # 数据库连接
│   ├── models.py        # 数据模型
│   ├── schemas.py       # Pydantic 模型
│   └── routers/
│       ├── blog.py      # 前台路由
│       └── admin.py     # 后台路由
├── templates/           # HTML 模板
├── static/              # 静态文件
├── requirements.txt
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
cd /Users/luzhentian/Desktop/simple_blog
pip install -r requirements.txt
```

### 2. 确保 MySQL 运行中

```bash
docker ps | grep mysql
```

### 3. 启动服务

```bash
cd /Users/luzhentian/Desktop/simple_blog
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 访问

- 前台: http://localhost:8000
- 后台: http://localhost:8000/admin/login

默认账号: `admin` / `admin123`

## 功能

### 前台
- 首页 - 最新文章展示
- 列表页 - 分类筛选
- 关于我 - 个人介绍

### 后台
- 登录认证
- 发布文章（标题/正文/分类/封面图）
- 编辑/删除文章
- 富文本编辑 (Quill.js)

### 主题
- 手动切换亮/暗主题
- 自动记忆用户偏好
