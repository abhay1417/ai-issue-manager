import sys
import os

# Add the root directory to path to allow imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_engine.ollama_client import classify_issue
import json

def test():
    issue = "Admission form is not submitting on website."
    print(f"Testing Issue: '{issue}'")
    
    print("Calling local Ollama instance...")
    result = classify_issue(issue)
    
    print("Classification Result:")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    test()
