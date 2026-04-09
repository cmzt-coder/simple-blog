# Token - 个人想法与经验记录展示

一个基于 FastAPI + MySQL 的个人博客系统，支持亮暗主题切换。记录 AI 时代的思考碎片。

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
│   ├── models.py        # 数据模型
│   └── routers/         # 路由
│       ├── blog.py      # 前台路由
│       ├── admin.py     # 后台路由
│       ├── rss.py       # RSS 订阅
│       └── sitemap.py   # 网站地图
├── templates/           # HTML 模板
├── static/              # CSS/JS/图片上传
├── requirements.txt
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
cd ~/Desktop/simple_blog
pip install -r requirements.txt
```

### 2. 确保 MySQL 运行中

```bash
docker ps | grep mysql
```

### 3. 启动服务

```bash
cd ~/Desktop/simple_blog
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
- 详情页 - 文章目录、阅读量、相关文章
- 关于我 - 个人介绍
- 搜索 - 关键词搜索

### 后台
- 登录认证
- 发布/编辑/删除文章
- 富文本编辑 (Quill.js)

### 主题
- 手动切换亮/暗主题
- 自动记忆用户偏好

### SEO
- RSS / Atom 订阅
- 网站地图
- JSON-LD 结构化数据
- Open Graph 社交分享
- PWA 支持

## 特性

- 🌌 粒子背景动效
- 📱 响应式设计，移动端友好
- 🧭 右侧悬浮文章目录
- 🔥 热门文章排行
- ⏱ 阅读时间估算
- 📝 代码语法高亮
