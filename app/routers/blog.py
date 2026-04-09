from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Article

router = APIRouter(prefix="", tags=["blog"])


@router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    articles = db.query(Article).filter(Article.is_published == True).order_by(Article.created_at.desc()).limit(6).all()
    return request.app.state.jinja_env.get_template("index.html").render(
        request=request, articles=articles
    )


@router.get("/list", response_class=HTMLResponse)
async def list_page(request: Request, category: str = None, db: Session = Depends(get_db)):
    query = db.query(Article).filter(Article.is_published == True)
    if category:
        query = query.filter(Article.category == category)
    articles = query.order_by(Article.created_at.desc()).all()
    
    categories = db.query(Article.category).filter(Article.is_published == True).distinct().all()
    categories = [c[0] for c in categories]
    
    return request.app.state.jinja_env.get_template("list.html").render(
        request=request, articles=articles, categories=categories, selected_category=category
    )


@router.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return request.app.state.jinja_env.get_template("about.html").render(request=request)


@router.get("/article/{article_id}", response_class=HTMLResponse)
async def article_detail(article_id: int, request: Request, db: Session = Depends(get_db)):
    article = db.query(Article).filter(Article.id == article_id, Article.is_published == True).first()
    if not article:
        return request.app.state.jinja_env.get_template("404.html").render(request=request, message="文章不存在")
    return request.app.state.jinja_env.get_template("detail.html").render(request=request, article=article)
