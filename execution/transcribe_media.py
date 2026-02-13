import os
import re
import logging
from apify_client import ApifyClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

APIFY_TOKEN = os.getenv("APIFY_API_TOKEN")

def get_video_id(url):
    """Simple helper to extract video ID or normalize URL if needed."""
    # This can be expanded for robust ID extraction
    return url

def transcribe_media(url: str) -> dict:
    """
    Transcribes media from a given URL using Apify actors.
    
    Args:
        url (str): The URL of the TikTok, Instagram, or YouTube video.
        
    Returns:
        dict: {
            "full_text": str,
            "author": str,
            "title": str,
            "original_url": str,
            "platform": str
        }
    """
    if not APIFY_TOKEN:
        raise ValueError("APIFY_API_TOKEN is not set in .env")

    client = ApifyClient(APIFY_TOKEN)
    
    if "youtube.com" in url or "youtu.be" in url:
        platform = "youtube"
    elif "tiktok.com" in url:
        platform = "tiktok"
    elif "instagram.com" in url:
        platform = "instagram"
    else:
        platform = "article"
        
    print(f"DEBUG: Detected platform {platform} for URL: {url}")
    
    transcript_text = ""
    author = "Unknown"
    title = "Unknown"

    try:
        if platform == "youtube":
            # ... (existing YouTube logic) ...
            is_shorts = "/shorts/" in url
            
            if is_shorts:
                logger.info(f"📍 Routing to Short Video Scraper (Shorts detected): {url}")
                run_input = {"url": url, "language": "id"}
                actor_id = "tictechid/anoxvanzi-Transcriber"
                run = client.actor(actor_id).call(run_input=run_input)
                for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                    transcript_text = item.get("text", "") or item.get("transcript", "")
                    title = item.get("title", "")
                    author = item.get("author", "")
                    break

            else:
                logger.info(f"📍 Routing to Long Video Scraper: {url}")
                run_input = {"videoUrl": url, "language": "id"}
                actor_id = "pintostudio/youtube-transcript-scraper"
                run = client.actor(actor_id).call(run_input=run_input)
                
                for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                    if "text" in item: transcript_text += item["text"] + " "
                    elif "captions" in item: transcript_text = " ".join([c['text'] for c in item['captions']])
                    elif "transcript" in item: transcript_text += item["transcript"] + " "
                    elif "data" in item:
                        data_content = item["data"]
                        if isinstance(data_content, str): transcript_text += data_content
                        elif isinstance(data_content, list): transcript_text += " ".join([s.get('text', '') for s in data_content if isinstance(s, dict)])
                        elif isinstance(data_content, dict): transcript_text += data_content.get('text', '') or data_content.get('transcript', '')

                    title = item.get("title", "")
                    author = item.get("channel", "") or item.get("author", "")
                    break
            
            # FALLBACK LOGIC
            if not transcript_text:
                logger.warning("⚠️ Pintostudio returned empty transcript. Trying fallback: tictechid/anoxvanzi-Transcriber...")
                run_input = {"url": url, "start_urls": url, "language": "id"}
                actor_id = "tictechid/anoxvanzi-Transcriber"
                run = client.actor(actor_id).call(run_input=run_input)
                for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                    transcript_text = item.get("text", "") or item.get("transcript", "")
                    title = item.get("title", "") or title
                    author = item.get("author", "") or author
                    break
                    
        elif platform in ["tiktok", "instagram"]:
            logger.info(f"📍 Routing to Social Media Scraper ({platform}): {url}")
            run_input = {"url": url, "start_urls": url, "language": "id"}
            actor_id = "tictechid/anoxvanzi-Transcriber"
            run = client.actor(actor_id).call(run_input=run_input)
            for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                transcript_text = item.get("text", "") or item.get("transcript", "") or item.get("caption", "")
                title = item.get("title", "") or item.get("description", "") or item.get("caption", "")
                author = item.get("author", "") or item.get("owner_username", "")
                break

        elif platform == "article":
            logger.info(f"📍 Routing to Website Content Crawler: {url}")
            # Use apify/website-content-crawler (more robust for SPAs)
            run_input = {
                "startUrls": [{"url": url}],
                "maxCrawlDepth": 0,
                "maxCrawlPages": 1,
                "saveHtml": False,
                "saveMarkdown": True, # We primarily want the markdown
                "proxyConfiguration": {"useApifyProxy": True}
            }
            actor_id = "apify/website-content-crawler"
            print(f"DEBUG: Running actor {actor_id} for Article...")
            
            run = client.actor(actor_id).call(run_input=run_input)
            
            for item in client.dataset(run["defaultDatasetId"]).iterate_items():
                print(f"DEBUG: Web Crawler Item Keys: {item.keys()}")
                
                # Extract clean text from markdown or text
                transcript_text = item.get("markdown", "") or item.get("text", "") or ""
                title = item.get("title", "") or item.get("metadata", {}).get("title", "")
                author = item.get("author", "") or item.get("metadata", {}).get("author", "") or "Unknown Author"
                
                break
                
        else:
            return {"error": "Unsupported platform"}

    except Exception as e:
        print(f"ERROR: Apify transcription failed: {e}")
        return {"error": str(e)}

    return {
        "full_text": transcript_text.strip(),
        "author": author,
        "title": title,
        "original_url": url,
        "platform": platform
    }

if __name__ == "__main__":
    # Test block
    test_url = input("Enter video URL to transcribe: ")
    result = transcribe_media(test_url)
    print("\n--- Transcription Result ---")
    print(result)
