import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager

from app.config import BASE_DIR, UPLOAD_DIR
from app.database import engine, Base
from app.models import Article, Project, Admin
from app.routers import blog, admin, sitemap, rss, project


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    
    # Create default admin if not exists
    from app.database import SessionLocal
    from app.routers.admin import hash_password
    db = SessionLocal()
    if not db.query(Admin).first():
        default_admin = Admin(
            username="admin",
            password_hash=hash_password("admin123")
        )
        db.add(default_admin)
        db.commit()
    db.close()
    
    yield


app = FastAPI(title="Token", lifespan=lifespan)

# Static files
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Jinja2 templates
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
app.state.jinja_env = templates.env
app.state.admin_sessions = {}

# Include routers
app.include_router(blog.router)
app.include_router(project.router)
app.include_router(admin.router)
app.include_router(sitemap.router)
app.include_router(rss.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
