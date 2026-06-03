import requests
import socket
import ssl
from datetime import datetime

def check_website_availability(url: str) -> dict:
    try:
        response = requests.get(url, timeout=10)
        if response.status_code >= 400:
            return {"status": "error", "message": f"Website returned HTTP {response.status_code}"}
        return {"status": "ok"}
    except requests.exceptions.RequestException as e:
        return {"status": "error", "message": f"Website is unreachable: {str(e)}"}

def check_ssl_expiry(url: str) -> dict:
    hostname = url.replace("https://", "").replace("http://", "").split("/")[0]
    
    context = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                
                expire_date = datetime.strptime(cert['notAfter'], "%b %d %H:%M:%S %Y %Z")
                days_left = (expire_date - datetime.utcnow()).days
                
                if days_left < 7:
                    return {"status": "error", "message": f"SSL certificate expires in {days_left} days"}
                return {"status": "ok", "days_left": days_left}
    except Exception as e:
        return {"status": "error", "message": f"Failed to check SSL: {str(e)}"}
