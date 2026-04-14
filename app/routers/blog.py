import re
import json
from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.database import get_db
from app.models import Article, Project

router = APIRouter(prefix="", tags=["blog"])

PER_PAGE = 6


def calculate_read_time(content: str) -> int:
    """计算阅读时间（按中文字符每分钟400，英文每分钟200词）"""
    # 移除 HTML 标签
    text = re.sub(r'<[^>]+>', '', content)
    # 计算字符数
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    english_words = len(re.findall(r'[a-zA-Z]+', text))
    total_time = (chinese_chars / 400) + (english_words / 200)
    return max(1, int(total_time))


def extract_toc(html_content: str) -> list:
    """从 HTML 内容中提取目录结构"""
    toc = []
    # 匹配 h2 和 h3 标签
    headings = re.findall(r'<h([23])(?:[^>]*)>(.*?)</h[23]>', html_content, re.DOTALL)
    
    for level, text in headings:
        # 清理标签获取纯文本
        clean_text = re.sub(r'<[^>]+>', '', text).strip()
        if clean_text:
            # 生成锚点ID：只保留字母、数字、连字符
            anchor = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff-]', '', clean_text)
            anchor = re.sub(r'[\s_]+', '-', anchor).strip('-')
            anchor = anchor.lower()
            if anchor:
                toc.append({
                    'level': int(level),
                    'text': clean_text,
                    'anchor': anchor
                })
    
    return toc


@router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    # 获取最新文章
    articles = db.query(Article).filter(Article.is_published == True).order_by(Article.created_at.desc()).limit(PER_PAGE).all()
    total_articles = db.query(Article).filter(Article.is_published == True).count()
    
    # 获取所有分类
    categories = db.query(Article.category).filter(Article.is_published == True).distinct().all()
    categories = [c[0] for c in categories]
    
    # 获取热门文章
    popular_articles = db.query(Article).filter(
        Article.is_published == True
    ).order_by(Article.view_count.desc()).limit(5).all()
    
    # 获取最新项目
    projects = db.query(Project).filter(Project.is_published == True).order_by(Project.created_at.desc()).limit(PER_PAGE).all()
    total_projects = db.query(Project).filter(Project.is_published == True).count()
    
    # 获取热门项目
    popular_projects = db.query(Project).filter(
        Project.is_published == True
    ).order_by(Project.view_count.desc()).limit(5).all()
    
    return request.app.state.jinja_env.get_template("index.html").render(
        request=request, 
        articles=articles, 
        categories=categories, 
        has_more_articles=total_articles > PER_PAGE,
        popular_articles=popular_articles,
        projects=projects,
        has_more_projects=total_projects > PER_PAGE,
        popular_projects=popular_projects
    )


@router.get("/list", response_class=HTMLResponse)
async def list_page(
    request: Request, 
    category: str = None, 
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db)
):
    query = db.query(Article).filter(Article.is_published == True)
    if category:
        query = query.filter(Article.category == category)
    
    total = query.count()
    articles = query.order_by(Article.created_at.desc()).offset((page - 1) * PER_PAGE).limit(PER_PAGE).all()
    
    categories = db.query(Article.category).filter(Article.is_published == True).distinct().all()
    categories = [c[0] for c in categories]
    
    # 获取热门文章
    popular_articles = db.query(Article).filter(
        Article.is_published == True
    ).order_by(Article.view_count.desc()).limit(5).all()
    
    return request.app.state.jinja_env.get_template("list.html").render(
        request=request, 
        articles=articles, 
        categories=categories, 
        selected_category=category,
        current_page=page,
        total_pages=(total + PER_PAGE - 1) // PER_PAGE,
        has_more=(page * PER_PAGE) < total,
        popular_articles=popular_articles
    )


@router.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return request.app.state.jinja_env.get_template("about.html").render(request=request)


@router.get("/search", response_class=HTMLResponse)
async def search_page(q: str = Query(None), db: Session = Depends(get_db)):
    """搜索结果页面"""
    categories = db.query(Article.category).filter(Article.is_published == True).distinct().all()
    categories = [c[0] for c in categories]
    
    articles = []
    if q:
        articles = db.query(Article).filter(
            Article.is_published == True,
            (Article.title.contains(q) | Article.content.contains(q) | Article.summary.contains(q))
        ).order_by(Article.created_at.desc()).all()
    
    return request.app.state.jinja_env.get_template("search.html").render(
        request=request,
        articles=articles,
        categories=categories,
        query=q
    )


@router.get("/article/{article_id}", response_class=HTMLResponse)
async def article_detail(article_id: int, request: Request, db: Session = Depends(get_db)):
    article = db.query(Article).filter(Article.id == article_id, Article.is_published == True).first()
    if not article:
        return request.app.state.jinja_env.get_template("404.html").render(request=request, message="文章不存在")
    
    # 增加阅读量
    article.view_count += 1
    db.commit()
    
    # 计算阅读时间
    read_time = calculate_read_time(article.content)
    
    # 提取目录
    toc = extract_toc(article.content)
    
    # 为标题添加 ID 以支持目录跳转
    def add_heading_ids(html):
        def replacer(match):
            level = match.group(1)
            full_tag = match.group(2)
            text = match.group(3)
            clean_text = re.sub(r'<[^>]+>', '', text).strip()
            # 生成锚点ID：只保留字母、数字、连字符、下划线
            anchor = re.sub(r'[^a-zA-Z0-9\u4e00-\u9fff_-]', '', clean_text)
            anchor = re.sub(r'[\s]+', '-', anchor).strip('-')
            anchor = anchor.lower()
            if not anchor:
                return full_tag
            # 检查是否已经有 id 属性
            if 'id=' in full_tag:
                return full_tag
            # 在 > 前插入 id 属性
            return f'<h{level} id="{anchor}">{text}</h{level}>'
        return re.sub(r'<h([23])([^>]*>)(.*?)</h[23]>', replacer, html, flags=re.DOTALL)
    
    article_content = add_heading_ids(article.content)
    
    # 获取上一篇和下一篇
    prev_article = db.query(Article).filter(
        Article.id < article_id, 
        Article.is_published == True
    ).order_by(Article.id.desc()).first()
    
    next_article = db.query(Article).filter(
        Article.id > article_id, 
        Article.is_published == True
    ).order_by(Article.id.asc()).first()
    
    # 获取相关文章（同分类）
    related_articles = db.query(Article).filter(
        Article.category == article.category,
        Article.id != article_id,
        Article.is_published == True
    ).order_by(Article.created_at.desc()).limit(3).all()
    
    # 生成 JSON-LD 结构化数据
    base_url = str(request.base_url).rstrip('/')
    json_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.title,
        "description": article.summary or article.content[:200],
        "image": article.cover_image if article.cover_image else f"{base_url}/static/pwa/og-image.png",
        "datePublished": article.created_at.isoformat(),
        "dateModified": article.updated_at.isoformat(),
        "author": {
            "@type": "Person",
            "name": "Token"
        },
        "publisher": {
            "@type": "Organization",
            "name": "Token",
            "logo": {
                "@type": "ImageObject",
                "url": f"{base_url}/static/pwa/icon-192.png"
            }
        },
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": f"{base_url}/article/{article.id}"
        }
    }
    
    if article.tags:
        json_ld["keywords"] = ", ".join(article.tags)
    
    return request.app.state.jinja_env.get_template("detail.html").render(
        request=request, 
        article=article,
        article_content=article_content,
        read_time=read_time,
        toc=toc,
        prev_article=prev_article,
        next_article=next_article,
        related_articles=related_articles,
        json_ld=json.dumps(json_ld, ensure_ascii=False)
    )


@router.get("/api/search")
async def search_articles(q: str = Query(...), db: Session = Depends(get_db)):
    """搜索文章 API"""
    articles = db.query(Article).filter(
        Article.is_published == True,
        (Article.title.contains(q) | Article.content.contains(q) | Article.summary.contains(q))
    ).order_by(Article.created_at.desc()).limit(20).all()
    
    return [
        {
            "id": a.id,
            "title": a.title,
            "summary": a.summary,
            "content": a.content,
            "category": a.category,
            "tags": a.tags or [],
            "cover_image": a.cover_image,
            "view_count": a.view_count,
            "created_at": a.created_at.isoformat()
        }
        for a in articles
    ]


@router.get("/api/articles")
async def get_articles(
    page: int = Query(1, ge=1),
    category: str = None,
    db: Session = Depends(get_db)
):
    """分页获取文章 API"""
    query = db.query(Article).filter(Article.is_published == True)
    if category:
        query = query.filter(Article.category == category)
    
    total = query.count()
    articles = query.order_by(Article.created_at.desc()).offset((page - 1) * PER_PAGE).limit(PER_PAGE).all()
    
    return {
        "articles": [
            {
                "id": a.id,
                "title": a.title,
                "summary": a.summary,
                "category": a.category,
                "tags": a.tags or [],
                "cover_image": a.cover_image,
                "view_count": a.view_count,
                "created_at": a.created_at.isoformat()
            }
            for a in articles
        ],
        "total": total,
        "page": page,
        "total_pages": (total + PER_PAGE - 1) // PER_PAGE
    }
