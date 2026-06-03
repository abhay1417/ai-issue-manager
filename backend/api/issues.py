import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from database.session import get_db
from database.crud import issues as crud_issues
from backend.schemas.issues import IssueCreate, IssueResponse
from jira_integration.jira_client import create_jira_ticket
from notifications.email_service import send_email

router = APIRouter()

def process_integrations(issue_id: int, ticket_id: str, description: str, employee_email: str = None):
    # Create an independent DB session for background tasks
    from database.session import SessionLocal
    db = SessionLocal()
    try:
        # Jira
        jira_key = create_jira_ticket(summary=f"[{ticket_id}] New Website Issue", description=description)
        if jira_key:
            crud_issues.log_jira_sync(db, issue_id, jira_key, "Success")
        else:
            crud_issues.log_jira_sync(db, issue_id, "", "Failed")
            
        # Email
        if employee_email:
            subject = f"New Issue Assigned: {ticket_id}"
            body = f"You have been assigned a new issue.\n\nDescription:\n{description}"
            email_success = send_email(employee_email, subject, body)
            crud_issues.log_email_sent(db, issue_id, employee_email, subject, "Success" if email_success else "Failed")
    except Exception as e:
        print(f"Integration task failed: {e}")
    finally:
        db.close()

@router.post("/", response_model=IssueResponse, status_code=201)
def create_issue_endpoint(issue_in: IssueCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Submit a new issue. The system will use AI to classify it and assign it automatically.
    """
    try:
        issue = crud_issues.create_issue(
            db=db,
            source=issue_in.source,
            description=issue_in.description,
            website_id=issue_in.website_id
        )
        
        employee_email = None
        if issue.assignments:
            employee_email = issue.assignments[0].employee.email
            
        # Dispatch email and Jira ticket creation to the background
        background_tasks.add_task(process_integrations, issue.id, issue.ticket_id, issue.description, employee_email)
        
        return issue
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create issue: {str(e)}")
