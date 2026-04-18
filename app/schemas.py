from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field


class DepartmentBase(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentRead(DepartmentBase):
    id: int

    class Config:
        from_attributes = True


class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str | None = None
    job_title: str
    date_joined: date
    base_salary: float = Field(gt=0)
    status: str = "active"
    department_id: int


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeRead(EmployeeBase):
    id: int

    class Config:
        from_attributes = True


class AttendanceBase(BaseModel):
    employee_id: int
    date: date
    status: str
    check_in: datetime | None = None
    check_out: datetime | None = None


class AttendanceCreate(AttendanceBase):
    pass


class AttendanceRead(AttendanceBase):
    id: int

    class Config:
        from_attributes = True


class LeaveBase(BaseModel):
    employee_id: int
    start_date: date
    end_date: date
    leave_type: str
    reason: str | None = None
    approval_status: str = "pending"


class LeaveCreate(LeaveBase):
    pass


class LeaveRead(LeaveBase):
    id: int

    class Config:
        from_attributes = True


class PayrollBase(BaseModel):
    employee_id: int
    month: str
    gross_salary: float
    deductions: float = 0.0
    bonus: float = 0.0


class PayrollCreate(PayrollBase):
    pass


class PayrollRead(PayrollBase):
    id: int
    net_salary: float

    class Config:
        from_attributes = True


class DashboardSummary(BaseModel):
    total_employees: int
    active_employees: int
    departments: int
    pending_leaves: int
    payroll_this_month: float
