from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Case, Craft, CompanyInfo
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def index(request: Request, db: Session = Depends(get_db)):
    company = db.query(CompanyInfo).first()
    cases = db.query(Case).order_by(Case.created_at.desc()).limit(6).all()
    crafts = db.query(Craft).order_by(Craft.created_at.desc()).limit(8).all()
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "company": company, "cases": cases, "crafts": crafts}
    )

@router.get("/cases", response_class=HTMLResponse)
async def cases_list(request: Request, db: Session = Depends(get_db)):
    company = db.query(CompanyInfo).first()
    cases = db.query(Case).order_by(Case.created_at.desc()).all()
    return templates.TemplateResponse(
        "cases.html",
        {"request": request, "company": company, "cases": cases}
    )

@router.get("/cases/{case_id}", response_class=HTMLResponse)
async def case_detail(request: Request, case_id: int, db: Session = Depends(get_db)):
    company = db.query(CompanyInfo).first()
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        return templates.TemplateResponse("404.html", {"request": request, "company": company}, status_code=404)
    return templates.TemplateResponse(
        "case_detail.html",
        {"request": request, "company": company, "case": case}
    )

@router.get("/crafts", response_class=HTMLResponse)
async def crafts_list(request: Request, db: Session = Depends(get_db)):
    company = db.query(CompanyInfo).first()
    crafts = db.query(Craft).order_by(Craft.created_at.desc()).all()
    return templates.TemplateResponse(
        "crafts.html",
        {"request": request, "company": company, "crafts": crafts}
    )

@router.get("/crafts/{craft_id}", response_class=HTMLResponse)
async def craft_detail(request: Request, craft_id: int, db: Session = Depends(get_db)):
    company = db.query(CompanyInfo).first()
    craft = db.query(Craft).filter(Craft.id == craft_id).first()
    if not craft:
        return templates.TemplateResponse("404.html", {"request": request, "company": company}, status_code=404)
    return templates.TemplateResponse(
        "craft_detail.html",
        {"request": request, "company": company, "craft": craft}
    )

@router.get("/about", response_class=HTMLResponse)
async def about(request: Request, db: Session = Depends(get_db)):
    company = db.query(CompanyInfo).first()
    return templates.TemplateResponse(
        "about.html",
        {"request": request, "company": company}
    )
