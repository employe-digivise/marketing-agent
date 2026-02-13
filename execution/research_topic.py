import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")

def research_topic(query: str, context: str = "") -> str:
    """
    Uses Perplexity AI to research a topic or validate a claim.
    
    Args:
        query (str): The main topic or question.
        context (str): Optional context from transcription.
        
    Returns:
        str: A comprehensive research summary.
    """
    if not PERPLEXITY_API_KEY:
        print("WARNING: PERPLEXITY_API_KEY not found. Returning dummy data.")
        return "Research data unavailable (API Key missing)."

    url = "https://api.perplexity.ai/chat/completions"
    
    from datetime import datetime
    current_year = datetime.now().year
    current_month = datetime.now().strftime("%B")
    
    # Construct a robust prompt with STRICT DATE CONTEXT
    system_prompt = (
        f"You are a senior market researcher. Today is {current_month} {current_year}. "
        f"IMPORTANT: Users often complain about outdated data. You MUST PRIORITIZE data from late {current_year-1}, {current_year}, and predictions for {current_year+1}. "
        "Ignore data older than 2023 unless historical context is strictly required. "
        "Focus on Shopee, TikTok Shop, and E-commerce in Indonesia."
    )
    
    user_prompt = f"Topic: {query}\n"
    if context:
        user_prompt += f"Context from Video Transcript: {context[:2000]}...\n\n"
        user_prompt += "Task: Validate the context above and add 3-5 latest supporting statistics or data points from credible sources."
    else:
        user_prompt += "Task: Provide a deep-dive research summary with at least 3 key statistics/data points relevant to Indonesian market."

    payload = {
        "model": "sonar-reasoning-pro", 
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.1
    }
    
    headers = {
        "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"ERROR: Perplexity research failed: {e}")
        return f"Research failed: {str(e)}"

if __name__ == "__main__":
    t = input("Enter topic: ")
    print(research_topic(t))
