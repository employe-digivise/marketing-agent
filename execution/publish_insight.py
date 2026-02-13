import os
import requests
import json
import time
from dotenv import load_dotenv

load_dotenv()

WEBHOOK_URL = os.getenv("SUPABASE_WEBHOOK_URL", "https://ilomdxeesytybhkicnrl.supabase.co/functions/v1/insights-webhook")

def publish_insight(payload: dict) -> dict:
    """
    Sends the article payload to the Supabase webhook.
    """
    if not payload.get("slug"):
        # Auto-generate unique slug if missing
        import time
        ts = int(time.time())
        base = payload.get("title", "untitled").lower().replace(" ", "-")
        payload["slug"] = f"{base}-{ts}"
        
    headers = {
        "Content-Type": "application/json"
        # Add Authorization header if your Supabase function requires it (Bearer ANON_KEY)
        # "Authorization": f"Bearer {os.getenv('SUPABASE_ANON_KEY')}" 
    }
    
    print(f"DEBUG: Sending to webhook {WEBHOOK_URL}...")
    
    try:
        response = requests.post(WEBHOOK_URL, json=payload, headers=headers)
        response.raise_for_status()
        
        return {
            "success": True,
            "status": response.status_code,
            "response": response.json() if response.content else {}
        }
        
    except Exception as e:
        print(f"ERROR: Webhook publish failed: {e}")
        return {
            "success": False,
            "error": str(e)
        }

if __name__ == "__main__":
    # Test
    dummy = {
        "title": "Test Webhook",
        "content": "Test content",
        "slug": f"test-{int(time.time())}"
    }
    print(publish_insight(dummy))
