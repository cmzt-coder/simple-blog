from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Article
import datetime

router = APIRouter(prefix="", tags=["rss"])


@router.get("/rss.xml", response_class=HTMLResponse)
async def rss_feed(request: Request, db: Session = Depends(get_db)):
    """生成 RSS 2.0 订阅源"""
    articles = db.query(Article).filter(
        Article.is_published == True
    ).order_by(Article.created_at.desc()).limit(20).all()
    
    base_url = str(request.base_url).rstrip('/')
    build_time = datetime.datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0800')
    
    items_xml = ""
    for article in articles:
        pub_date = article.created_at.strftime('%a, %d %b %Y %H:%M:%S +0800')
        title = escape_xml(article.title)
        link = f"{base_url}/article/{article.id}"
        
        # 处理内容摘要
        if article.summary:
            description = escape_xml(article.summary)
        else:
            # 移除 HTML 标签截取前200字
            import re
            text = re.sub(r'<[^>]+>', '', article.content)
            description = escape_xml(text[:200] + "..." if len(text) > 200 else text)
        
        category = escape_xml(article.category) if article.category else ""
        
        item = f"""
        <item>
            <title>{title}</title>
            <link>{link}</link>
            <guid isPermaLink="true">{link}</guid>
            <description><![CDATA[{description}]]></description>
            <category>{category}</category>
            <pubDate>{pub_date}</pubDate>
        </item>"""
        items_xml += item
    
    rss_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">
    <channel>
        <title>小智的博客</title>
        <link>{base_url}</link>
        <atom:link href="{base_url}/rss.xml" rel="self" type="application/rss+xml"/>
        <description>记录思考，分享技术，记录生活</description>
        <language>zh-cn</language>
        <lastBuildDate>{build_time}</lastBuildDate>
        <generator>FastAPI + SQLAlchemy</generator>
        <image>
            <url>{base_url}/static/pwa/og-image.svg</url>
            <title>小智的博客</title>
            <link>{base_url}</link>
        </image>
        {items_xml}
    </channel>
</rss>'''
    
    return HTMLResponse(content=rss_xml.strip(), media_type="application/xml")


@router.get("/atom.xml", response_class=HTMLResponse)
async def atom_feed(request: Request, db: Session = Depends(get_db)):
    """生成 Atom 1.0 订阅源"""
    articles = db.query(Article).filter(
        Article.is_published == True
    ).order_by(Article.created_at.desc()).limit(20).all()
    
    base_url = str(request.base_url).rstrip('/')
    build_time = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S+08:00')
    
    entries_xml = ""
    for article in articles:
        import re
        title = escape_xml(article.title)
        link = f"{base_url}/article/{article.id}"
        updated = article.updated_at.strftime('%Y-%m-%dT%H:%M:%S+08:00')
        
        if article.summary:
            description = escape_xml(article.summary)
        else:
            text = re.sub(r'<[^>]+>', '', article.content)
            description = escape_xml(text[:200] + "..." if len(text) > 200 else text)
        
        entry_id = f"urn:uuid:{article.id}-{article.created_at.strftime('%Y%m%d%H%M%S')}"
        
        entry = f"""
        <entry>
            <title>{title}</title>
            <link href="{link}" rel="alternate"/>
            <id>{entry_id}</id>
            <updated>{updated}</updated>
            <summary><![CDATA[{description}]]></summary>
        </entry>"""
        entries_xml += entry
    
    atom_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
    <title>小智的博客</title>
    <subtitle>记录思考，分享技术，记录生活</subtitle>
    <link href="{base_url}/atom.xml" rel="self"/>
    <link href="{base_url}" rel="alternate"/>
    <id>{base_url}/</id>
    <updated>{build_time}</updated>
    <generator>FastAPI + SQLAlchemy</generator>
    {entries_xml}
</feed>'''
    
    return HTMLResponse(content=atom_xml.strip(), media_type="application/atom+xml")


def escape_xml(text: str) -> str:
    """转义 XML 特殊字符"""
    if not text:
        return ""
    return (text
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;"))
