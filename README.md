# HRMS Complete Software (API-based)

This repository now contains a complete Human Resource Management System backend that supports:

- Department management
- Employee management
- Attendance tracking
- Leave management (including approval)
- Payroll processing
- Dashboard summary metrics

## Tech Stack

- FastAPI
- SQLAlchemy
- SQLite
- Pytest + FastAPI TestClient

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

Open API docs:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Core API Endpoints

- `POST /departments`, `GET /departments`
- `POST /employees`, `GET /employees`
- `POST /attendance`, `GET /attendance`
- `POST /leaves`, `PATCH /leaves/{leave_id}/approve`, `GET /leaves`
- `POST /payroll`, `GET /payroll`
- `GET /dashboard`

## Example API Flow

1. Create departments.
2. Add employees linked to departments.
3. Record attendance.
4. Submit leave requests and approve requests.
5. Create monthly payroll records.
6. Monitor totals with `/dashboard`.

## Run tests

```bash
pytest -q
```
