from fastapi import APIRouter, Request, Form, Depends, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Case, Craft, CompanyInfo, User
from app.auth import authenticate_user, create_access_token, get_password_hash, get_current_user
from fastapi.templating import Jinja2Templates
import shutil
import os
import uuid

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

UPLOAD_DIR = "app/static/uploads"

@router.get("/login", response_class=HTMLResponse)
async def admin_login(request: Request):
    return templates.TemplateResponse("admin/login.html", {"request": request})

@router.post("/login")
async def admin_login_post(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, username, password)
    if not user:
        return templates.TemplateResponse(
            "admin/login.html",
            {"request": request, "error": "用户名或密码错误"}
        )
    access_token = create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/admin", status_code=302)
    response.set_cookie(key="token", value=access_token, httponly=True)
    return response

@router.get("/logout")
async def admin_logout():
    response = RedirectResponse(url="/admin/login", status_code=302)
    response.delete_cookie("token")
    return response

@router.get("", response_class=HTMLResponse)
@router.get("/", response_class=HTMLResponse)
async def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("token")
    if not token:
        return RedirectResponse(url="/admin/login", status_code=302)
    try:
        from app.auth import get_current_user
        from fastapi.security import HTTPAuthorizationCredentials
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
        user = await get_current_user(credentials, db)
    except:
        return RedirectResponse(url="/admin/login", status_code=302)
    
    cases_count = db.query(Case).count()
    crafts_count = db.query(Craft).count()
    return templates.TemplateResponse(
        "admin/dashboard.html",
        {"request": request, "user": user, "cases_count": cases_count, "crafts_count": crafts_count}
    )

@router.get("/cases", response_class=HTMLResponse)
async def admin_cases(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("token")
    if not token:
        return RedirectResponse(url="/admin/login", status_code=302)
    cases = db.query(Case).order_by(Case.created_at.desc()).all()
    return templates.TemplateResponse("admin/cases.html", {"request": request, "cases": cases})

@router.post("/cases/add")
async def add_case(
    title: str = Form(...),
    description: str = Form(""),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    image_path = None
    if image and image.filename:
        file_ext = os.path.splitext(image.filename)[1]
        file_name = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, "cases", file_name)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        image_path = f"/static/uploads/cases/{file_name}"
    
    case = Case(title=title, description=description, image_path=image_path)
    db.add(case)
    db.commit()
    return RedirectResponse(url="/admin/cases", status_code=302)

@router.post("/cases/edit/{case_id}")
async def edit_case(
    case_id: int,
    title: str = Form(...),
    description: str = Form(""),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="案例不存在")
    
    case.title = title
    case.description = description
    
    if image and image.filename:
        if case.image_path:
            old_path = os.path.join("app", case.image_path.lstrip("/"))
            if os.path.exists(old_path):
                os.remove(old_path)
        file_ext = os.path.splitext(image.filename)[1]
        file_name = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, "cases", file_name)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        case.image_path = f"/static/uploads/cases/{file_name}"
    
    db.commit()
    return RedirectResponse(url="/admin/cases", status_code=302)

@router.post("/cases/delete/{case_id}")
async def delete_case(case_id: int, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="案例不存在")
    
    if case.image_path:
        old_path = os.path.join("app", case.image_path.lstrip("/"))
        if os.path.exists(old_path):
            os.remove(old_path)
    
    db.delete(case)
    db.commit()
    return RedirectResponse(url="/admin/cases", status_code=302)

@router.get("/crafts", response_class=HTMLResponse)
async def admin_crafts(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("token")
    if not token:
        return RedirectResponse(url="/admin/login", status_code=302)
    crafts = db.query(Craft).order_by(Craft.created_at.desc()).all()
    return templates.TemplateResponse("admin/crafts.html", {"request": request, "crafts": crafts})

@router.post("/crafts/add")
async def add_craft(
    name: str = Form(...),
    description: str = Form(""),
    price: str = Form(""),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    image_path = None
    if image and image.filename:
        file_ext = os.path.splitext(image.filename)[1]
        file_name = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, "crafts", file_name)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        image_path = f"/static/uploads/crafts/{file_name}"
    
    craft = Craft(name=name, description=description, price=price, image_path=image_path)
    db.add(craft)
    db.commit()
    return RedirectResponse(url="/admin/crafts", status_code=302)

@router.post("/crafts/edit/{craft_id}")
async def edit_craft(
    craft_id: int,
    name: str = Form(...),
    description: str = Form(""),
    price: str = Form(""),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    craft = db.query(Craft).filter(Craft.id == craft_id).first()
    if not craft:
        raise HTTPException(status_code=404, detail="工艺品不存在")
    
    craft.name = name
    craft.description = description
    craft.price = price
    
    if image and image.filename:
        if craft.image_path:
            old_path = os.path.join("app", craft.image_path.lstrip("/"))
            if os.path.exists(old_path):
                os.remove(old_path)
        file_ext = os.path.splitext(image.filename)[1]
        file_name = f"{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(UPLOAD_DIR, "crafts", file_name)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        craft.image_path = f"/static/uploads/crafts/{file_name}"
    
    db.commit()
    return RedirectResponse(url="/admin/crafts", status_code=302)

@router.post("/crafts/delete/{craft_id}")
async def delete_craft(craft_id: int, db: Session = Depends(get_db)):
    craft = db.query(Craft).filter(Craft.id == craft_id).first()
    if not craft:
        raise HTTPException(status_code=404, detail="工艺品不存在")
    
    if craft.image_path:
        old_path = os.path.join("app", craft.image_path.lstrip("/"))
        if os.path.exists(old_path):
            os.remove(old_path)
    
    db.delete(craft)
    db.commit()
    return RedirectResponse(url="/admin/crafts", status_code=302)

@router.get("/company", response_class=HTMLResponse)
async def admin_company(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("token")
    if not token:
        return RedirectResponse(url="/admin/login", status_code=302)
    company = db.query(CompanyInfo).first()
    if not company:
        company = CompanyInfo(name="万艺雕塑")
        db.add(company)
        db.commit()
        db.refresh(company)
    return templates.TemplateResponse("admin/company.html", {"request": request, "company": company})

@router.post("/company/edit")
async def edit_company(
    name: str = Form(...),
    description: str = Form(""),
    address: str = Form(""),
    phone: str = Form(""),
    email: str = Form(""),
    db: Session = Depends(get_db)
):
    company = db.query(CompanyInfo).first()
    if not company:
        company = CompanyInfo()
        db.add(company)
    
    company.name = name
    company.description = description
    company.address = address
    company.phone = phone
    company.email = email
    db.commit()
    return RedirectResponse(url="/admin/company", status_code=302)
