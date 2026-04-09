import os
import json
import hashlib
import secrets
from fastapi import APIRouter, Depends, Request, HTTPException, Form, File, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Article, Admin
from app.schemas import ArticleCreate
from app.config import UPLOAD_DIR

router = APIRouter(prefix="/admin", tags=["admin"])

ADMIN_SESSION_KEY = "admin_user"


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    return hashlib.sha256(password.encode()).hexdigest() == hashed


def create_session_token():
    return secrets.token_hex(16)


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return request.app.state.jinja_env.get_template("admin/login.html").render(request=request)


@router.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.username == username).first()
    if not admin or not verify_password(password, admin.password_hash):
        return request.app.state.jinja_env.get_template("admin/login.html").render(
            request=request, error="用户名或密码错误"
        )
    
    token = create_session_token()
    response = RedirectResponse(url="/admin/dashboard", status_code=302)
    response.set_cookie(key=ADMIN_SESSION_KEY, value=token, httponly=True, samesite="lax")
    request.app.state.admin_sessions[token] = admin.id
    return response


@router.get("/logout")
async def logout(request: Request):
    token = request.cookies.get(ADMIN_SESSION_KEY)
    if token and hasattr(request.app.state, "admin_sessions"):
        request.app.state.admin_sessions.pop(token, None)
    response = RedirectResponse(url="/admin/login", status_code=302)
    response.delete_cookie(ADMIN_SESSION_KEY)
    return response


def get_current_admin(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get(ADMIN_SESSION_KEY)
    if not token or not hasattr(request.app.state, "admin_sessions") or token not in request.app.state.admin_sessions:
        raise HTTPException(status_code=302, headers={"Location": "/admin/login"})
    return db.query(Admin).filter(Admin.id == request.app.state.admin_sessions[token]).first()


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    try:
        admin = get_current_admin(request, db)
    except HTTPException as e:
        return RedirectResponse(url="/admin/login", status_code=302)
    
    articles = db.query(Article).order_by(Article.created_at.desc()).all()
    return request.app.state.jinja_env.get_template("admin/dashboard.html").render(
        request=request, articles=articles, admin=admin
    )


@router.get("/publish", response_class=HTMLResponse)
async def publish_page(request: Request, db: Session = Depends(get_db)):
    try:
        admin = get_current_admin(request, db)
    except HTTPException as e:
        return RedirectResponse(url="/admin/login", status_code=302)
    
    return request.app.state.jinja_env.get_template("admin/edit.html").render(
        request=request, article=None, admin=admin
    )


@router.post("/publish")
async def publish(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    summary: str = Form(""),
    category: str = Form(...),
    tags: str = Form(""),
    cover_image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    try:
        admin = get_current_admin(request, db)
    except HTTPException as e:
        return RedirectResponse(url="/admin/login", status_code=302)
    
    # 处理标签
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    
    cover_path = None
    if cover_image and cover_image.filename:
        filename = f"{secrets.token_hex(8)}_{cover_image.filename}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(cover_image.file.read())
        cover_path = f"/static/uploads/{filename}"
    
    article = Article(
        title=title,
        content=content,
        summary=summary or None,
        category=category,
        tags=tag_list if tag_list else None,
        cover_image=cover_path
    )
    db.add(article)
    db.commit()
    
    return RedirectResponse(url="/admin/dashboard", status_code=302)


@router.get("/edit/{article_id}", response_class=HTMLResponse)
async def edit_page(article_id: int, request: Request, db: Session = Depends(get_db)):
    try:
        admin = get_current_admin(request, db)
    except HTTPException as e:
        return RedirectResponse(url="/admin/login", status_code=302)
    
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    return request.app.state.jinja_env.get_template("admin/edit.html").render(
        request=request, article=article, admin=admin
    )


@router.post("/edit/{article_id}")
async def edit(
    article_id: int,
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    summary: str = Form(""),
    category: str = Form(...),
    tags: str = Form(""),
    cover_image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    try:
        admin = get_current_admin(request, db)
    except HTTPException as e:
        return RedirectResponse(url="/admin/login", status_code=302)
    
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    # 处理标签
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    
    article.title = title
    article.content = content
    article.summary = summary or None
    article.category = category
    article.tags = tag_list if tag_list else None
    
    if cover_image and cover_image.filename:
        filename = f"{secrets.token_hex(8)}_{cover_image.filename}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        with open(filepath, "wb") as f:
            f.write(cover_image.file.read())
        article.cover_image = f"/static/uploads/{filename}"
    
    db.commit()
    return RedirectResponse(url="/admin/dashboard", status_code=302)


@router.get("/delete/{article_id}")
async def delete(article_id: int, request: Request, db: Session = Depends(get_db)):
    try:
        admin = get_current_admin(request, db)
    except HTTPException as e:
        return RedirectResponse(url="/admin/login", status_code=302)
    
    article = db.query(Article).filter(Article.id == article_id).first()
    if article:
        db.delete(article)
        db.commit()
    
    return RedirectResponse(url="/admin/dashboard", status_code=302)
