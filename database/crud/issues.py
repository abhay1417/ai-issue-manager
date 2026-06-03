import string
import random
from datetime import datetime
from sqlalchemy.orm import Session
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from database.models import Issue, Department, Employee, IssueAssignment, JiraMapping, EmailLog
from ai_engine.ollama_client import classify_issue

def generate_ticket_id() -> str:
    date_str = datetime.now().strftime("%Y%m%d")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"TKT-{date_str}-{random_str}"

def get_employee_by_department(db: Session, department_name: str) -> Employee:
    dept = db.query(Department).filter(Department.name == department_name).first()
    if dept and dept.employees:
        # Simple random assignment for now
        return random.choice(dept.employees)
    return None

def create_issue(db: Session, source: str, description: str, website_id: int = None):
    # 1. Classify with AI
    ai_result = classify_issue(description)
    category = ai_result.get("category", "Other")
    priority = ai_result.get("priority", "Medium")
    department_name = ai_result.get("department", "Development Team")
    
    # 2. Create DB record
    new_issue = Issue(
        ticket_id=generate_ticket_id(),
        source=source,
        description=description,
        category=category,
        priority=priority,
        website_id=website_id,
        status="Open"
    )
    
    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    
    # 3. Assign Employee
    employee = get_employee_by_department(db, department_name)
    if employee:
        assignment = IssueAssignment(
            issue_id=new_issue.id,
            employee_id=employee.id
        )
        db.add(assignment)
        db.commit()
        
    return new_issue

def log_jira_sync(db: Session, local_issue_id: int, jira_ticket_id: str, status: str):
    mapping = JiraMapping(
        local_issue_id=local_issue_id,
        jira_ticket_id=jira_ticket_id,
        sync_status=status,
        last_sync=datetime.now()
    )
    db.add(mapping)
    db.commit()

def log_email_sent(db: Session, local_issue_id: int, recipient: str, subject: str, status: str):
    log = EmailLog(
        issue_id=local_issue_id,
        recipient=recipient,
        subject=subject,
        status=status,
        sent_at=datetime.now()
    )
    db.add(log)
    db.commit()
