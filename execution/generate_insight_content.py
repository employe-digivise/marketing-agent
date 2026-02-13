import os
import re
import json
import logging
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

def generate_insight_content(topic_data: dict, research: str, category: str) -> dict:
    """
    Generates article content strictly following ARTIKEL GUIDLINE.MD.
    
    Args:
        topic_data (dict): Contains 'title', 'full_text' (transcript), etc.
        research (str): Perplexity research summary.
        category (str): Content category.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not set")
        
    client = OpenAI(api_key=api_key)
    
    # Load The Master Guideline
    # We look for ARTIKEL GUIDLINE.MD in the root
    guideline_path = os.path.join(os.getcwd(), "ARTIKEL GUIDLINE.MD")
    try:
        with open(guideline_path, "r", encoding="utf-8") as f:
            guideline_text = f.read()
            # Truncate if too huge, but usually fine for 128k context
    except Exception as e:
        logger.warning(f"Could not read ARTIKEL GUIDLINE.MD: {e}")
        guideline_text = "Style: Professional, Data-Driven, Indonesian Language."

    # Extract topic title properly
    topic_title = topic_data.get('title') if isinstance(topic_data, dict) else str(topic_data)
    transcript = topic_data.get('full_text', '')[:20000] if isinstance(topic_data, dict) else ""

    prompt = f"""
    CRITICAL: You MUST follow the EXACT HTML structure template provided below.
    
    ===== ARTIKEL GUIDLINE (STRUKTUR WAJIB) =====
    {guideline_text[:5000]}
    
    ===== INPUT DATA =====
    Research Summary:
    {research[:3000]}
    
    Video Transcript:
    {transcript[:3000]}
    
    ===== YOUR TASK =====
    Create a "Trusted Advisor" tier insight article about "{topic_title}" in Bahasa Indonesia.
    Category: {category}
    
    ===== STRICT FORMATTING RULES =====
    
    1. **HTML STRUCTURE (NON-NEGOTIABLE)**:
       - MUST wrap ALL content in `<div class="insight-article">`
       - Use `<div class="page">` for each major section
       - NO standalone <h1> tags - must be inside proper containers
    
    2. **CONTENT RULES**:
       - NO fluff intro ("Dalam era digital...", "Di zaman sekarang...")
       - Start with DATA or a PROBING question
       - Use `<div class="data-callout"><strong>Data:</strong> ...</div>` for ALL statistics
       - Bold 2-3 key phrases per paragraph using `<b>` tag
       - Use `<ul><li>` for lists
    
    3. **TONE**:
       - Professional Indonesian (Bahasa baku)
       - Data-driven
       - Analytical, not promotional
       - Soft CTA only at the end
    
    ===== OUTPUT SCHEMA (STRICT JSON) =====
    You MUST return valid JSON with these exact keys:
    
    {{
      "title": "Probing headline (no clickbait)",
      "slug": "seo-friendly-slug-kebab-case",
      "excerpt": "2 sentence summary for preview",
      
      "html_intro": "<div class='insight-article'><div class='page page-1'><h1 class='hook-headline'>TITLE HERE</h1><p class='lead'>Hook paragraph...</p><div class='data-callout'><strong>Data:</strong> stat here</div></div>",
      
      "html_body_1": "<div class='page page-2'><h2>Context Deep Dive</h2><p>Analysis of the <b>problem/situation</b>...</p><ul><li>Point 1</li><li>Point 2</li></ul></div>",
      
      "html_body_2": "<div class='page page-3'><h2>Strategic Solution</h2><p>Actionable <b>strategy</b>...</p></div>",
      
      "html_conclusion": "<div class='page page-4'><h2>Kesimpulan</h2><p>Summary...</p><div class='closing-cta'><p>Ingin diskusi strategi? Hubungi kami.</p></div></div></div>",
      
      "meta": "SEO description max 160 chars",
      "tags": ["tag-1", "tag-2", "tag-3"]
    }}
    
    ===== VALIDATION CHECKLIST =====
    Before you output, verify:
    - [ ] html_intro starts with `<div class='insight-article'><div class='page'>`
    - [ ] html_conclusion ends with `</div></div>` (closing insight-article + last page)
    - [ ] Each h1/h2 is inside a page div
    - [ ] At least ONE `<div class='data-callout'>` with real data
    - [ ] No external links in body
    - [ ] Professional Indonesian tone
    
    GENERATE NOW.
    """
    
    logger.info("📝 Generating Content with GPT-4o (Strict Mode)...")
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are Digivise's Senior Content Writer. You speak professional Indonesian (Bahasa baku tapi mengalir via copywriting principles)."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        
        content_json = json.loads(response.choices[0].message.content)
        
        # Extract raw sections from LLM
        intro_raw = content_json.get("html_intro", "")
        body_1_raw = content_json.get("html_body_1", "")
        body_2_raw = content_json.get("html_body_2", "")
        conclusion_raw = content_json.get("html_conclusion", "")
        
        # FORCE-WRAP: Always apply proper structure (LLM rarely follows it correctly)
        logger.info("🔧 Applying HTML structure wrapper...")
        
        # Strip any existing wrappers first (to avoid double-wrapping)
        intro_clean = intro_raw.replace('<div class="insight-article">', '').replace("<div class='insight-article'>", '')
        intro_clean = intro_clean.replace('<div class="page', '<div class="TEMP_PAGE')  # Temp marker
        
        # Build proper structure
        intro = f'<div class="insight-article"><div class="page page-1">{intro_clean}</div>'
        
        # Wrap body sections
        body_1 = f'<div class="page page-2">{body_1_raw}</div>'
        body_2 = f'<div class="page page-3">{body_2_raw}</div>'
        
        # Wrap conclusion and close insight-article
        conclusion = f'<div class="page page-4">{conclusion_raw}</div></div>'
        
        return {
            "title": content_json.get("title"),
            "slug": content_json.get("slug"),
            "excerpt": content_json.get("excerpt"),
            "content": intro,
            "content_1": body_1,
            "content_2": body_2,
            "content_3": conclusion,
            "meta_description": content_json.get("meta"),
            "tags": content_json.get("tags")
        }
        
    except Exception as e:
        logger.error(f"❌ Content generation failed: {e}")
        return {
            "title": f"Insight: {topic_title}",
            "slug": "error",
            "content": f"<p>Error: {e}</p>",
            "content_1": "", "content_2": "", "content_3": ""
        }

if __name__ == "__main__":
    t = input("Topic: ")
    res = generate_insight_content(t, "Research summary placeholder", "marketplace")
    print(json.dumps(res, indent=2))
