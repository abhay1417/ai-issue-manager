import requests
import json
import os
from dotenv import load_dotenv
from .prompt_templates import CLASSIFICATION_SYSTEM_PROMPT, build_classification_prompt

load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
AI_MODEL = os.getenv("AI_MODEL", "qwen2.5:3b") # Defaulting to Qwen 2.5 3B

def classify_issue(issue_description: str) -> dict:
    url = f"{OLLAMA_HOST}/api/generate"
    
    user_prompt = build_classification_prompt(issue_description)
    
    payload = {
        "model": AI_MODEL,
        "prompt": user_prompt,
        "system": CLASSIFICATION_SYSTEM_PROMPT,
        "stream": False,
        "format": "json"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        response_text = result.get("response", "")
        
        # Parse the JSON response
        try:
            parsed_json = json.loads(response_text)
            return parsed_json
        except json.JSONDecodeError:
            print(f"Failed to parse JSON from AI response: {response_text}")
            # Fallback structure
            return {
                "category": "Other",
                "priority": "Medium",
                "department": "Development Team",
                "summary": "Failed to classify issue automatically."
            }
            
    except requests.exceptions.RequestException as e:
        print(f"Error communicating with Ollama: {e}")
        return {
            "category": "Other",
            "priority": "Medium",
            "department": "Development Team",
            "summary": "AI classification service unavailable."
        }
