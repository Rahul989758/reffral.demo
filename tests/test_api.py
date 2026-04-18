from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_department_employee_leave_payroll_flow():
    dept_resp = client.post(
        "/departments",
        json={"name": "Finance", "description": "Handles money"},
    )
    assert dept_resp.status_code in (200, 400)

    depts = client.get("/departments")
    assert depts.status_code == 200
    dept_id = next(x["id"] for x in depts.json() if x["name"] == "Finance")

    emp_resp = client.post(
        "/employees",
        json={
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@company.com",
            "phone": "+1-111-111-1111",
            "job_title": "Accountant",
            "date_joined": "2025-01-10",
            "base_salary": 85000,
            "status": "active",
            "department_id": dept_id,
        },
    )
    assert emp_resp.status_code in (200, 400)

    employees = client.get("/employees")
    assert employees.status_code == 200
    employee = next(x for x in employees.json() if x["email"] == "john.doe@company.com")

    leave_resp = client.post(
        "/leaves",
        json={
            "employee_id": employee["id"],
            "start_date": "2026-02-01",
            "end_date": "2026-02-05",
            "leave_type": "annual",
            "reason": "Vacation",
            "approval_status": "pending",
        },
    )
    assert leave_resp.status_code == 200

    leave_id = leave_resp.json()["id"]
    approve_resp = client.patch(f"/leaves/{leave_id}/approve")
    assert approve_resp.status_code == 200
    assert approve_resp.json()["approval_status"] == "approved"

    payroll_resp = client.post(
        "/payroll",
        json={
            "employee_id": employee["id"],
            "month": "2026-02",
            "gross_salary": 7000,
            "deductions": 500,
            "bonus": 300,
        },
    )
    assert payroll_resp.status_code == 200
    assert payroll_resp.json()["net_salary"] == 6800

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert dashboard.json()["total_employees"] >= 1
