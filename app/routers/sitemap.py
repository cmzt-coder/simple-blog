from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Article
import datetime

router = APIRouter(prefix="", tags=["sitemap"])


@router.get("/sitemap.xml", response_class=HTMLResponse)
async def sitemap(request: Request, db: Session = Depends(get_db)):
    """生成网站地图"""
    articles = db.query(Article).filter(Article.is_published == True).order_by(Article.created_at.desc()).all()
    
    base_url = str(request.base_url).rstrip('/')
    
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>{base_url}/</loc>
        <changefreq>weekly</changefreq>
        <priority>1.0</priority>
    </url>
    <url>
        <loc>{base_url}/list</loc>
        <changefreq>daily</changefreq>
        <priority>0.9</priority>
    </url>
    <url>
        <loc>{base_url}/about</loc>
        <changefreq>monthly</changefreq>
        <priority>0.5</priority>
    </url>'''
    
    for article in articles:
        xml += f'''
    <url>
        <loc>{base_url}/article/{article.id}</loc>
        <lastmod>{article.updated_at.strftime('%Y-%m-%d')}</lastmod>
        <changefreq>monthly</changefreq>
        <priority>0.7</priority>
    </url>'''
    
    xml += '''
</urlset>'''
    
    return HTMLResponse(content=xml, media_type="application/xml")
