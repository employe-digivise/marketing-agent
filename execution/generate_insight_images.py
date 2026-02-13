import os
import fal_client
import openai
import logging
from dotenv import load_dotenv

load_dotenv()

# Ensure API keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
FAL_KEY = os.getenv("FAL_KEY")

logger = logging.getLogger(__name__)

def generate_image_prompts(article_context: dict) -> list:
    """
    Uses OpenAI to analyze the article chunks and generate 3 distinctive prompts.
    Returns list of 3 strings.
    """
    client = openai.OpenAI(api_key=OPENAI_API_KEY)
    
    # Combine some text to give context
    full_text = f"""
    Title: {article_context.get('title')}
    Intro: {article_context.get('content')[:500]}
    Part 1: {article_context.get('content_1')[:500]}
    Part 2: {article_context.get('content_2')[:500]}
    Conclusion: {article_context.get('content_3')[:500]}
    """
    
    
    
    
    # Extract short headline for the image
    short_title = article_context.get('title', 'Knowledge Brief').split(':')[0].strip()
    if len(short_title) > 30: short_title = short_title[:25] + "..."

    system_prompt = (
        "You are an AI Information Designer creating a 'NotebookLM Style' Slide Deck. "
        "Create 3 distinct image prompts that look like educational presentation slides. "
        "STYLE RULES: 'White Background', 'Clean Vector Graphics', 'Pastel Colors (Blue/Green/Orange)', 'Hand-drawn Business Icons'. "
        "NO Photorealism. NO Dark Mode. NO Abstract Art. "
        "Must look like a clean business infographic summary."
    )
    
    user_prompt = f"""
    Context:
    {full_text}
    
    Generate 3 distinct slide prompts:
    1. Title Slide: A clean white title slide with the text "{short_title}" in bold modern font. Central vector illustration summarizing the topic (e.g. connected nodes, a magnifying glass, chart). Minimalist & Academic.
    2. Process Slide: A 'How-To' flowchart or linear process diagram on a white background. Shows Step 1 -> Step 2 -> Step 3 visual flow. (NO TEXT rendering aimed here, just visual nodes).
    3. Insight Slide: A comparative chart or data visualization (Bar chart or Venn diagram) exploring the solution. Clean lines, soft shadows, white background.
    
    Return ONLY the 3 prompts separated by '|||' delimiter.
    """
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    
    prompts = response.choices[0].message.content.split('|||')
    # Clean up
    return [p.strip() for p in prompts if p.strip()]

def generate_single_image(prompt: str) -> str:
    """Calls Fal.ai 'Nano Banana' with NotebookLM / Recraft Vector Style."""
    if not FAL_KEY:
        logger.warning("WARNING: FAL_KEY not found.")
        return "https://via.placeholder.com/1280x720?text=No+Fal+Key"
        
    logger.info(f"🎨 Generating Image (Infographic Mode): {prompt[:40]}...")
    
    try:
        # NOTEBOOKLM STYLE CONFIG (21:9 ULTRAWIDE)
        # User requested strict 21:9.
        style_suffix = ", vector illustration, flat design, white background, high quality educational infographic, clean lines, behance style, minimalist --ar 21:9"
        
        handler = fal_client.submit(
            "fal-ai/nano-banana-pro", 
            arguments={
                "prompt": prompt + style_suffix,
                "aspect_ratio": "21:9", 
                "image_size": "1K", # Correct Enum for Ultrawide
                "num_inference_steps": 30,
                "guidance_scale": 7.5
            }
        )
        result = handler.get()
        
        # Extract URL
        if result and "images" in result and len(result["images"]) > 0:
            return result["images"][0]["url"]
            
    except Exception as e:
        logger.error(f"ERROR: Fal.ai generation failed: {e}")
        
    return "https://via.placeholder.com/1280x720?text=Generation+Failed"

def generate_article_images(article_data: dict) -> dict:
    """
    Orchestrates the generation of 3 images.
    Returns the article_data enriched with image URLs.
    """
    logger.info("Generating Prompts with GPT-4o...")
    prompts = generate_image_prompts(article_data)
    
    # Ensure we have 3 prompts
    while len(prompts) < 3:
        prompts.append("Professional business office environment, cinematic lighting, 8k")
        
    # Generate images (could be parallelized, but sequential for safety first)
    img_urls = []
    
    # Save prompts to payload so UI can display them
    article_data["prompts_used"] = prompts
    
    for i, p in enumerate(prompts):
        logger.info(f"Generating Image {i+1} of {len(prompts)}...")
        url = generate_single_image(p)
        img_urls.append(url)
        
    article_data["featured_image"] = img_urls[0]
    article_data["image_2"] = img_urls[1]
    article_data["image_3"] = img_urls[2]
    
    return article_data

if __name__ == "__main__":
    # Test
    dummy_data = {
        "title": "Test Article",
        "content": "Intro text about business",
        "content_1": "Problem statement",
        "content_2": "Solution",
        "content_3": "Conclusion"
    }
    res = generate_article_images(dummy_data)
    print("Featured:", res["featured_image"])
    print("Image 2:", res["image_2"])
    print("Image 3:", res["image_3"])
