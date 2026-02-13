import os
import sys
import argparse
import json
import logging
from dotenv import load_dotenv

# Local imports (assuming run from project root)
sys.path.append(os.getcwd())

try:
    from execution.transcribe_media import transcribe_media
    from execution.research_topic import research_topic
    from execution.generate_insight_content import generate_insight_content
    from execution.generate_insight_images import generate_article_images
    from execution.publish_insight import publish_insight
except ImportError:
    # Fallback if specific python path is needed
    try:
        from transcribe_media import transcribe_media
        from research_topic import research_topic
        from generate_insight_content import generate_insight_content
        from generate_insight_images import generate_article_images
        from publish_insight import publish_insight
    except ImportError:
         print("ERROR: Could not import execution modules. Make sure you run from project root.")
         sys.exit(1)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_workflow(input_data: str, category: str = "marketplace", skip_publish: bool = False):
    """
    Main orchestration logic.
    """
    logger.info(f"🚀 Starting workflow for input: {input_data}")
    
    # 1. Input Analysis & Transcription
    transcript_text = ""
    author_name = "Digivise Team"
    video_url = ""
    transcription = {} 
    
    if "http" in input_data:
        logger.info("Step 1: URL detected. Transcribing...")
        transcription = transcribe_media(input_data)
        if "error" in transcription:
            logger.error(f"Transcription failed: {transcription['error']}")
            return {"success": False, "error": f"Transcription Error: {transcription['error']}"}
        
        transcript_text = transcription.get("full_text", "")
        author_name = transcription.get("author", "Digivise Team")
        video_url = transcription.get("original_url", input_data)
        topic = transcription.get("title", "Insight E-commerce")
        logger.info(f"Transcription complete. Length: {len(transcript_text)}")
    else:
        logger.info("Step 1: Text topic detected.")
        topic = input_data
        transcript_text = "" # No transcript context
        transcription = {"title": topic, "full_text": ""}
    
    # 2. Research
    logger.info("Step 2: Researching...")
    research_summary = research_topic(topic, context=transcript_text)
    logger.info("Research complete.")
    
    # 3. Content Generation
    logger.info("Step 3: Generating Content...")
    # Pass the transcription dict which now guaranteed exists
    content_payload = generate_insight_content(transcription, research_summary, category)
    
    # Enrich Payload
    content_payload["author"] = author_name
    if video_url:
        content_payload["video_url"] = video_url
    content_payload["category"] = category
    
    # 4. Image Generation
    logger.info("Step 4: Generating Images (may take 10-30s)...")
    content_with_images = generate_article_images(content_payload)
    
    # 5. Publish OR Return Draft
    if skip_publish:
        logger.info("Step 5: Publishing Skipped (Draft Mode).")
        return {"success": True, "result": content_with_images, "status": "DRAFT"}
    
    logger.info("Step 5: Publishing to Webhook...")
    result = publish_insight(content_with_images)
    
    if result.get("success"):
        logger.info("✅ SUCCESS! Article Published.")
        logger.info(f"Response: {result.get('response')}")
        return {"success": True, "result": result}
    else:
        logger.error("❌ FAILED to Publish.")
        logger.error(result.get("error"))
        return {"success": False, "error": result.get("error")}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Digivise Insight Workflow")
    parser.add_argument("--input", required=True, help="URL or Topic")
    parser.add_argument("--category", default="marketplace", help="Category slug")
    parser.add_argument("--draft", action="store_true", help="Skip publishing, strict draft mode")
    
    args = parser.parse_args()
    
    run_workflow(args.input, args.category, skip_publish=args.draft)
