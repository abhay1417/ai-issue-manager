import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def seed_data():
    from database.models import Base, Department, Employee, Website
    from database.session import engine, SessionLocal
    
    print("Creating tables in SQLite database...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Check if data already exists
    if db.query(Department).first():
        print("Sample data already exists. Skipping seed.")
        db.close()
        return
        
    print("Seeding departments and employees...")
    departments = [
        {"name": "Development Team", "emp": "Rahul", "email": "rahul@example.com"},
        {"name": "Database Team", "emp": "Priya", "email": "priya@example.com"},
        {"name": "SEO Team", "emp": "Sneha", "email": "sneha@example.com"},
        {"name": "Hosting Team", "emp": "Amit", "email": "amit@example.com"},
        {"name": "Content Team", "emp": "Karan", "email": "karan@example.com"},
        {"name": "Security Team", "emp": "Neha", "email": "neha@example.com"}
    ]
    
    for dept_data in departments:
        dept = Department(name=dept_data["name"])
        db.add(dept)
        db.commit()
        db.refresh(dept)
        
        emp = Employee(name=dept_data["emp"], email=dept_data["email"], department_id=dept.id)
        db.add(emp)
    
    print("Seeding sample websites...")
    websites = [
        Website(url="https://example.com", client_name="Example Corp"),
        Website(url="http://testsite.local", client_name="Local Test")
    ]
    db.add_all(websites)
    
    db.commit()
    db.close()
    print("Seeding complete! The SQLite database is ready.")

if __name__ == "__main__":
    seed_data()
