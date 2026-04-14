import requests
from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Project

router = APIRouter(prefix="", tags=["project"])

PER_PAGE = 6


def fetch_github_stars(repo_url: str) -> int:
    """从 GitHub API 获取 star 数"""
    if not repo_url or "github.com" not in repo_url:
        return 0
    
    try:
        # 从 URL 提取 owner/repo
        parts = repo_url.rstrip('/').split('/')
        if len(parts) >= 2:
            owner, repo = parts[-2], parts[-1]
            # 移除 .git 后缀
            repo = repo.replace('.git', '')
            api_url = f"https://api.github.com/repos/{owner}/{repo}"
            response = requests.get(api_url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get('stargazers_count', 0)
    except Exception:
        pass
    return 0


@router.get("/projects", response_class=HTMLResponse)
async def projects_page(
    request: Request,
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db)
):
    """项目列表页"""
    total = db.query(Project).filter(Project.is_published == True).count()
    projects = db.query(Project).filter(
        Project.is_published == True
    ).order_by(Project.created_at.desc()).offset((page - 1) * PER_PAGE).limit(PER_PAGE).all()
    
    return request.app.state.jinja_env.get_template("projects.html").render(
        request=request,
        projects=projects,
        current_page=page,
        total_pages=(total + PER_PAGE - 1) // PER_PAGE if total > 0 else 1,
        has_more=(page * PER_PAGE) < total
    )


@router.get("/project/{project_id}", response_class=HTMLResponse)
async def project_detail(project_id: int, request: Request, db: Session = Depends(get_db)):
    """项目详情页"""
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.is_published == True
    ).first()
    
    if not project:
        return request.app.state.jinja_env.get_template("404.html").render(
            request=request, message="项目不存在"
        )
    
    # 增加阅读量
    project.view_count += 1
    db.commit()
    
    # 获取热门项目
    popular_projects = db.query(Project).filter(
        Project.is_published == True
    ).order_by(Project.view_count.desc()).limit(5).all()
    
    return request.app.state.jinja_env.get_template("project_detail.html").render(
        request=request,
        project=project,
        popular_projects=popular_projects
    )


@router.get("/api/projects")
async def get_projects(
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db)
):
    """分页获取项目 API"""
    total = db.query(Project).filter(Project.is_published == True).count()
    projects = db.query(Project).filter(
        Project.is_published == True
    ).order_by(Project.created_at.desc()).offset((page - 1) * PER_PAGE).limit(PER_PAGE).all()
    
    return {
        "projects": [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "github_url": p.github_url,
                "live_url": p.live_url,
                "github_stars": p.github_stars,
                "tech_stack": p.tech_stack or [],
                "cover_image": p.cover_image,
                "view_count": p.view_count,
                "created_at": p.created_at.isoformat()
            }
            for p in projects
        ],
        "total": total,
        "page": page,
        "total_pages": (total + PER_PAGE - 1) // PER_PAGE if total > 0 else 1
    }


@router.get("/api/projects/popular")
async def get_popular_projects(db: Session = Depends(get_db)):
    """获取热门项目 API"""
    projects = db.query(Project).filter(
        Project.is_published == True
    ).order_by(Project.view_count.desc()).limit(5).all()
    
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "github_stars": p.github_stars,
            "tech_stack": p.tech_stack or [],
            "cover_image": p.cover_image,
            "view_count": p.view_count
        }
        for p in projects
    ]
