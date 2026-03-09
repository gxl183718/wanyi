from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.models.models import User, CompanyInfo
from app.auth import get_password_hash
from app.routes import admin_router, frontend_router

app = FastAPI(title="万艺雕塑官网")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")

app.include_router(frontend_router)
app.include_router(admin_router, prefix="/admin")

@app.on_event("startup")
async def startup_event():
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    admin_user = db.query(User).filter(User.username == "admin").first()
    if not admin_user:
        admin_user = User(
            username="admin",
            password_hash=get_password_hash("admin123")
        )
        db.add(admin_user)
        db.commit()
    
    company = db.query(CompanyInfo).first()
    if not company:
        company = CompanyInfo(
            name="万艺雕塑",
            description="万艺雕塑是一家专业从事雕塑设计、制作、安装的艺术公司。我们拥有经验丰富的设计团队和技术精湛的制作团队，致力于为客户提供高品质的雕塑艺术品。公司承接各类城市雕塑、园林雕塑、景观雕塑、人物雕塑、动物雕塑等工程，同时也提供各类工艺品的定制服务。",
            address="中国·某市某区某路某号",
            phone="400-XXX-XXXX",
            email="contact@wanyi-sculpture.com"
        )
        db.add(company)
        db.commit()
