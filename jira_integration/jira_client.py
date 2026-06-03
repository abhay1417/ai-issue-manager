from jira import JIRA
import os
from dotenv import load_dotenv

load_dotenv()

JIRA_URL = os.getenv("JIRA_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")

def get_jira_client():
    if not all([JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN]):
        return None
    try:
        return JIRA(server=JIRA_URL, basic_auth=(JIRA_EMAIL, JIRA_API_TOKEN))
    except Exception as e:
        print(f"Failed to connect to Jira: {e}")
        return None

def create_jira_ticket(summary: str, description: str, issue_type: str = "Task"):
    client = get_jira_client()
    if not client:
        print("Jira client not configured.")
        return None
        
    issue_dict = {
        'project': {'key': 'WEB'}, # Default project key
        'summary': summary,
        'description': description,
        'issuetype': {'name': issue_type},
    }
    
    try:
        new_issue = client.create_issue(fields=issue_dict)
        return new_issue.key
    except Exception as e:
        print(f"Failed to create Jira ticket: {e}")
        return None
