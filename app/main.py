from datetime import date

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HRMS API", version="1.0.0")


@app.get("/")
def read_root():
    return {"message": "HRMS system is running"}


@app.post("/departments", response_model=schemas.DepartmentRead)
def create_department(payload: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Department).filter(models.Department.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Department already exists")

    department = models.Department(**payload.model_dump())
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


@app.get("/departments", response_model=list[schemas.DepartmentRead])
def list_departments(db: Session = Depends(get_db)):
    return db.query(models.Department).order_by(models.Department.name.asc()).all()


@app.post("/employees", response_model=schemas.EmployeeRead)
def create_employee(payload: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    department = db.query(models.Department).filter(models.Department.id == payload.department_id).first()
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")

    exists = db.query(models.Employee).filter(models.Employee.email == payload.email).first()
    if exists:
        raise HTTPException(status_code=400, detail="Employee with this email already exists")

    employee = models.Employee(**payload.model_dump())
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


@app.get("/employees", response_model=list[schemas.EmployeeRead])
def list_employees(db: Session = Depends(get_db)):
    return db.query(models.Employee).order_by(models.Employee.id.asc()).all()


@app.post("/attendance", response_model=schemas.AttendanceRead)
def create_attendance(payload: schemas.AttendanceCreate, db: Session = Depends(get_db)):
    employee = db.query(models.Employee).filter(models.Employee.id == payload.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    record = models.Attendance(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/attendance", response_model=list[schemas.AttendanceRead])
def list_attendance(db: Session = Depends(get_db)):
    return db.query(models.Attendance).order_by(models.Attendance.date.desc()).all()


@app.post("/leaves", response_model=schemas.LeaveRead)
def create_leave(payload: schemas.LeaveCreate, db: Session = Depends(get_db)):
    employee = db.query(models.Employee).filter(models.Employee.id == payload.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="end_date cannot be before start_date")

    leave = models.Leave(**payload.model_dump())
    db.add(leave)
    db.commit()
    db.refresh(leave)
    return leave


@app.patch("/leaves/{leave_id}/approve", response_model=schemas.LeaveRead)
def approve_leave(leave_id: int, db: Session = Depends(get_db)):
    leave = db.query(models.Leave).filter(models.Leave.id == leave_id).first()
    if not leave:
        raise HTTPException(status_code=404, detail="Leave not found")

    leave.approval_status = "approved"
    db.commit()
    db.refresh(leave)
    return leave


@app.get("/leaves", response_model=list[schemas.LeaveRead])
def list_leaves(db: Session = Depends(get_db)):
    return db.query(models.Leave).order_by(models.Leave.start_date.desc()).all()


@app.post("/payroll", response_model=schemas.PayrollRead)
def create_payroll(payload: schemas.PayrollCreate, db: Session = Depends(get_db)):
    employee = db.query(models.Employee).filter(models.Employee.id == payload.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    net = payload.gross_salary - payload.deductions + payload.bonus
    payroll = models.Payroll(**payload.model_dump(), net_salary=net)
    db.add(payroll)
    db.commit()
    db.refresh(payroll)
    return payroll


@app.get("/payroll", response_model=list[schemas.PayrollRead])
def list_payroll(db: Session = Depends(get_db)):
    return db.query(models.Payroll).order_by(models.Payroll.id.desc()).all()


@app.get("/dashboard", response_model=schemas.DashboardSummary)
def dashboard(db: Session = Depends(get_db)):
    current_month = date.today().strftime("%Y-%m")
    total_employees = db.query(func.count(models.Employee.id)).scalar() or 0
    active_employees = (
        db.query(func.count(models.Employee.id)).filter(models.Employee.status == "active").scalar() or 0
    )
    departments = db.query(func.count(models.Department.id)).scalar() or 0
    pending_leaves = (
        db.query(func.count(models.Leave.id)).filter(models.Leave.approval_status == "pending").scalar() or 0
    )
    payroll_this_month = (
        db.query(func.coalesce(func.sum(models.Payroll.net_salary), 0.0))
        .filter(models.Payroll.month == current_month)
        .scalar()
        or 0.0
    )

    return schemas.DashboardSummary(
        total_employees=total_employees,
        active_employees=active_employees,
        departments=departments,
        pending_leaves=pending_leaves,
        payroll_this_month=payroll_this_month,
    )
