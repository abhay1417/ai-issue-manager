import sys
import os
import requests
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.session import SessionLocal
from database.models import Website
from monitoring.checker import check_website_availability, check_ssl_expiry

API_URL = "http://localhost:8000/api/v1/issues/"

def run_monitoring():
    db = SessionLocal()
    websites = db.query(Website).filter(Website.is_active == True).all()
    
    for site in websites:
        print(f"Monitoring: {site.url}")
        
        # 1. Check Availability
        avail_res = check_website_availability(site.url)
        if avail_res["status"] == "error":
            print(f"Issue found: {avail_res['message']}")
            requests.post(API_URL, json={
                "source": "Automated Monitoring",
                "description": f"Availability check failed for {site.url}: {avail_res['message']}",
                "website_id": site.id
            })
            continue # Skip SSL if site is down
            
        # 2. Check SSL if HTTPS
        if site.url.startswith("https"):
            ssl_res = check_ssl_expiry(site.url)
            if ssl_res["status"] == "error":
                print(f"Issue found: {ssl_res['message']}")
                requests.post(API_URL, json={
                    "source": "Automated Monitoring",
                    "description": f"SSL Certificate issue for {site.url}: {ssl_res['message']}",
                    "website_id": site.id
                })
                
    db.close()
    print("Monitoring cycle complete.")

if __name__ == "__main__":
    while True:
        run_monitoring()
        print("Sleeping for 1 hour...")
        time.sleep(3600)
