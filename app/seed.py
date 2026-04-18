from datetime import date

from .database import Base, SessionLocal, engine
from .models import Department, Employee


def run_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Department).count() > 0:
            return

        engineering = Department(name="Engineering", description="Builds and maintains product")
        hr = Department(name="Human Resources", description="Manages talent and policies")
        db.add_all([engineering, hr])
        db.flush()

        db.add_all(
            [
                Employee(
                    first_name="Ava",
                    last_name="Brown",
                    email="ava.brown@demohrms.com",
                    phone="+1-202-555-0110",
                    job_title="Software Engineer",
                    date_joined=date(2024, 6, 1),
                    base_salary=90000,
                    status="active",
                    department_id=engineering.id,
                ),
                Employee(
                    first_name="Mason",
                    last_name="Clark",
                    email="mason.clark@demohrms.com",
                    phone="+1-202-555-0111",
                    job_title="HR Specialist",
                    date_joined=date(2023, 8, 15),
                    base_salary=70000,
                    status="active",
                    department_id=hr.id,
                ),
            ]
        )
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
