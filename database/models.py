from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .session import Base

class Department(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True)
    
    employees = relationship("Employee", back_populates="department")

class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))
    email = Column(String(255), unique=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"))

    department = relationship("Department", back_populates="employees")
    assignments = relationship("IssueAssignment", back_populates="employee")

class Website(Base):
    __tablename__ = "websites"
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(255))
    client_name = Column(String(255))
    is_active = Column(Boolean, default=True)

    issues = relationship("Issue", back_populates="website")

class Issue(Base):
    __tablename__ = "issues"
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String(50), unique=True, index=True)
    source = Column(String(100))
    description = Column(Text)
    category = Column(String(100))
    priority = Column(String(50))
    status = Column(String(50), default="Open")
    website_id = Column(Integer, ForeignKey("websites.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    website = relationship("Website", back_populates="issues")
    assignments = relationship("IssueAssignment", back_populates="issue")
    jira_mapping = relationship("JiraMapping", back_populates="issue", uselist=False)
    activity_logs = relationship("ActivityLog", back_populates="issue")
    email_logs = relationship("EmailLog", back_populates="issue")

class IssueAssignment(Base):
    __tablename__ = "issue_assignments"
    id = Column(Integer, primary_key=True, index=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    employee_id = Column(Integer, ForeignKey("employees.id"))
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())

    issue = relationship("Issue", back_populates="assignments")
    employee = relationship("Employee", back_populates="assignments")

class JiraMapping(Base):
    __tablename__ = "jira_mapping"
    id = Column(Integer, primary_key=True, index=True)
    local_issue_id = Column(Integer, ForeignKey("issues.id"))
    jira_ticket_id = Column(String(100))
    sync_status = Column(String(50))
    last_sync = Column(DateTime(timezone=True))

    issue = relationship("Issue", back_populates="jira_mapping")

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id = Column(Integer, primary_key=True, index=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    action = Column(String(255))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    issue = relationship("Issue", back_populates="activity_logs")

class EmailLog(Base):
    __tablename__ = "email_logs"
    id = Column(Integer, primary_key=True, index=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    recipient = Column(String(255))
    subject = Column(String(255))
    status = Column(String(50))
    sent_at = Column(DateTime(timezone=True), server_default=func.now())

    issue = relationship("Issue", back_populates="email_logs")
