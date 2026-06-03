import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.session import engine

st.set_page_config(page_title="AI Issue Manager Dashboard", layout="wide")

st.title("🛡️ AI Issue Management Dashboard")

def load_data():
    query = """
    SELECT 
        i.ticket_id, 
        i.source, 
        i.category, 
        i.priority, 
        i.status, 
        i.created_at,
        w.url as website,
        d.name as department
    FROM issues i
    LEFT JOIN websites w ON i.website_id = w.id
    LEFT JOIN issue_assignments ia ON i.id = ia.issue_id
    LEFT JOIN employees e ON ia.employee_id = e.id
    LEFT JOIN departments d ON e.department_id = d.id
    """
    df = pd.read_sql(query, con=engine)
    return df

try:
    df = load_data()
    
    if df.empty:
        st.info("No issues found in the database.")
    else:
        # KPIs
        total_tickets = len(df)
        open_tickets = len(df[df['status'] == 'Open'])
        resolved_tickets = len(df[df['status'] == 'Resolved'])
        critical_tickets = len(df[df['priority'] == 'Critical'])
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Tickets", total_tickets)
        col2.metric("Open Tickets", open_tickets)
        col3.metric("Resolved Tickets", resolved_tickets)
        col4.metric("Critical Tickets", critical_tickets)
        
        st.divider()
        
        # Charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("Issues by Department")
            dept_counts = df['department'].value_counts()
            st.bar_chart(dept_counts)
            
        with col_chart2:
            st.subheader("Issues by Priority")
            priority_counts = df['priority'].value_counts()
            st.bar_chart(priority_counts)
            
        st.divider()
        
        # Data Table
        st.subheader("Recent Issues")
        st.dataframe(
            df.sort_values(by='created_at', ascending=False).head(50), 
            use_container_width=True
        )

except Exception as e:
    st.error(f"Failed to connect to database or load data: {e}")
