import logging
import json
import os
from typing import Dict, List
from execution.api_schemas import SynthesisPayload
from execution.ingest import ingest_all_sources
from execution.research_topic import research_topic
from execution.generate_insight_images import generate_article_images
from openai import OpenAI

logger = logging.getLogger(__name__)

# Initialize OpenAI Client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_synthesis_prompt(payload: SynthesisPayload, ingested_data: List[Dict], research_context: str) -> str:
    """
    Constructs the prompt for GPT-4o to write the synthesized article.
    """
    sources_text = ""
    for idx, item in enumerate(ingested_data, 1):
        meta = item.get("metadata", {})
        title = meta.get("title", "Untitled")
        author = meta.get("author", "Unknown")
        content = item.get("content", "")[:3000] # Truncate to avoid exploding context
        notes = item.get("notes", "")
        
        sources_text += f"\n--- SOURCE {idx}: {title} by {author} ---\n"
        if notes:
            sources_text += f"[User Notes: {notes}]\n"
        sources_text += f"{content}\n"

    prompt = f"""
You are a world-class content synthesizer and expert editor for 'Digivise'. 
Your task is to write a comprehensive, high-quality insight article based on multiple input sources.

# PROJECT DETAILS
- **Title**: {payload.project_title}
- **Target Audience**: {payload.target_audience}
- **Goal**: {payload.goals}

# INPUT SOURCES
{sources_text}

# DEEP RESEARCH CONTEXT (Progressivity)
The following additional research was conducted to verify facts and add depth:
{research_context}

# WRITING GUIDELINES - DEEP & RICH (INDONESIAN EXPERT)
1. **Language**: **BAHASA INDONESIA INTELLECTUAL & PROFESSIONAL**. 
   - Use standard formal Indonesian (KBBI).
   - Use English terms only for specific industry jargon (e.g., "Customer Acquisition Cost"), but explain them if complex.
2. **Depth & Expertise**: 
   - **NO SURFACE LEVEL SUMMARY**. This must be an expert deep-dive.
   - **Length**: Each section (`content_1`, `content_2`, etc.) MUST be substantial (min. 300-400 words).
   - **Analysis**: Explain *WHY* this is happening, *WHAT* are the second-order effects, and *HOW* to solve it specifically.
   - Use analogies and case studies.
3. **Visual & Structural Formatting**: 
   - Use **bold** for key insights.
   - Use `<div class="data-callout">` for every single stat found.
   - Use `<blockquote>` for expert quotes.
   - Use `<ul>`/`<ol>` for actionable steps.
4. **Deterministic JSON Structure**:
   - `content`: **Executive Summary & Hook** (Page 1) - Set the context vividly.
   - `content_1`: **Problem Analysis & Market Context** (Page 2) - Why is this a problem? Data backing?
   - `content_2`: **Strategic Solutions & Methodology** (Page 3) - Step-by-step implementation guide.
   - `content_3`: **Future Outlook & Conclusion** (Page 4) - What's next? Final recommendation.
5. **Tone**: 
   - Authoritative, Experienced, Strategic. Like a McKinsey/BCG report but readable.
   - Avoid robotic phrases ("Kesimpulannya", "Selanjutnya"). Flow naturally.
6. **Format**: Return ONLY the JSON object with the following structure (no code blocks):
{{
    "title": "Judul Clickworthy (Bahasa Indonesia)",
    "slug": "slug-indonesia-seo",
    "excerpt": "Ringkasan padat 2 kalimat untuk preview sosial media.",
    "content": "<div class='insight-article'><div class='page page-1'><h1>Judul</h1><p><strong>Hook:</strong>...</p>...</div></div>",
    "content_1": "<div class='page page-2'><h2>Analisis Mendalam</h2><p>...</p><div class='data-callout'>...</div></div>",
    "content_2": "<div class='page page-3'><h2>Strategi & Solusi</h2><p>Contoh konkret...</p></div>",
    "content_3": "<div class='page page-4'><h2>Kesimpulan</h2><p>...</p></div>",
    "tags": ["Tag1", "Tag2"],
    "meta_description": "Deskripsi SEO Bahasa Indonesia",
    "author": "Digivise Team",
    "category": "{payload.goals[:20]}..."
}}


IMPORTANT: OUTPUT MUST BE IN **BAHASA INDONESIA**. DO NOT OUTPUT IN ENGLISH.
IF THE SOURCE IS ENGLISH, TRANSLATE AND ADAPT IT TO INDONESIAN CONTEXT.
CHECK: Is the hook in Indonesian? Is the conclusion in Indonesian? If no, REWRITE IT.

6. **HTML Styling & Design System (MANDATORY)**:
   - **Supported Tags**: Use these specific tags to style the content.
   - **`<h3>1. Heading`**: Use numbered sub-headings for clarity.
   - **`<div class="callout-info">`**: Use for general facts, context, or neutral data.
   - **`<div class="callout-warning">`**: Use for risks, critical warnings, or negative trends.
   - **`<mark>`**: Use to highlight the SINGLE most important keyword in a paragraph (don't overuse).
   - **`<blockquote>`**: Use for expert quotes or key principles.
   - **`<ul>`/`<ol>`**: NEVER use standard paragraphs for lists. Always use proper HTML lists.
   
   **Visual Rule**: Every `content_X` section MUST contain at least THREE different types of visual elements from the list above. No wall of text permitted.
   
   - `content`: Start with `<div class="insight-article"><div class="page page-1">` + `<h1>Title</h1>`.
   - `content_X`: Wrap in `<div class="page page-X">`.
"""
    return prompt

async def synthesize_content(payload: SynthesisPayload) -> Dict:
    """
    Main orchestration function for Multi-Source Synthesis.
    """
    logger.info(f"🚀 Starting Synthesis for: {payload.project_title}")
    
    # 1. Ingest All Sources
    ingested_data = await ingest_all_sources(payload.sources)
    
    if not ingested_data:
        return {"success": False, "error": "No valid sources could be ingested."}
    
    # 2. Progressivity: Deep Research (Perplexity)
    research_context = ""
    if payload.include_deep_research:
        logger.info("🧠 Triggering Deep Research (Progressivity)...")
        # Combine snippets to give context to Perplexity
        seed_context = " ".join([d.get("content", "")[:500] for d in ingested_data])
        research_context = research_topic(payload.project_title, context=seed_context)
    else:
        logger.info("⏩ Skipping Deep Research.")

    # 3. Synthesize with LLM
    logger.info("✍️ Synthesizing Final Content with GPT-4o...")
    prompt = generate_synthesis_prompt(payload, ingested_data, research_context)
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an advanced content marketing AI."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.7
        )
        
        result_json = json.loads(response.choices[0].message.content)
        
        # Structure the final result similar to standard workflow
        final_output = {
            "success": True,
            "data": {
                **result_json,
                "project_title": payload.project_title,
                "sources_used": len(ingested_data),
                "research_included": payload.include_deep_research
            }
        }
        
        # 4. POST-PROCESSING: Enforce Guidelines (Force Split if LLM missed it)
        data = final_output["data"]
        # Basic check: if content_1 is missing but content is long, let's split it manually
        if "content_1" not in data and "content" in data:
            logger.warning("⚠️ LLM returned content in single block. Applying Manual Splitter.")
            full_html = data["content"]
            # Remove main wrapper for splitting
            inner_html = full_html.replace('<div class="insight-article">', '').replace('</div>', '', 1) 
            
            # Simple splitter by headers or paragraphs
            # This is a fallback; ideally LLM does it.
            # We will just split by rough length for safety to match schema
            parts = inner_html.split("<h2>")
            
            # Reconstruct with proper page wrappers
            # Page 1: Intro + First H2 section
            page_1_content = parts[0]
            if len(parts) > 1: page_1_content += "<h2>" + parts[1]
            
            data["content"] = f'<div class="insight-article"><div class="page page-1">{page_1_content}</div></div>'
            
            # Page 2
            if len(parts) > 2:
                data["content_1"] = f'<div class="page page-2"><h2>{parts[2]}</div>'
            else:
                data["content_1"] = '<div class="page page-2"><p>...</p></div>'

            # Page 3
            if len(parts) > 3:
                data["content_2"] = f'<div class="page page-3"><h2>{parts[3]}</div>'
            else:
                data["content_2"] = '<div class="page page-3"><p>...</p></div>'

            # Page 4 (Conclusion)
            if len(parts) > 4:
                remaining = "<h2>".join(parts[4:])
                data["content_3"] = f'<div class="page page-4"><h2>{remaining}</div>'
            else:
                data["content_3"] = '<div class="page page-4"><div class="closing-cta"><p>End of Insight</p></div></div>'
        
        # 5. GENERATE IMAGES (Feature, Detail, Outcome)
        logger.info("🎨 Generating AI Images for the article...")
        try:
             # This modifies 'data' in place, adding 'featured_image', 'image_2', 'image_3'
            data = generate_article_images(data)
            final_output["data"] = data # Ensure update
            logger.info("✅ Images Generated Successfully!")
        except Exception as img_err:
            logger.error(f"⚠️ Image Generation Failed: {img_err}")
            # Don't fail the whole request, just log it.
            
        logger.info("✅ Synthesis Complete!")
        return final_output

    except Exception as e:
        logger.error(f"❌ Synthesis Failed: {e}")
        return {"success": False, "error": str(e)}
