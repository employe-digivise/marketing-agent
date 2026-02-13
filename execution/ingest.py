import logging
import asyncio
from typing import List, Dict
from execution.api_schemas import ResearchSource, SourceType
from execution.transcribe_media import transcribe_media

logger = logging.getLogger(__name__)

async def ingest_source(source: ResearchSource) -> Dict:
    """
    Ingests a single source based on its type.
    This wrapper calls the synchronous transcribe_media function (which uses Apify).
    Ideally, we would make transcribe_media async, but for now we wrap it.
    """
    try:
        logger.info(f"📥 Ingesting source: {source.type} - {source.url or 'Raw Text'}")
        
        if source.type == SourceType.TEXT:
            return {
                "type": "text",
                "content": source.text_content,
                "notes": source.notes,
                "metadata": {"title": "User Provided Text"}
            }
            
        elif source.type in [SourceType.YOUTUBE, SourceType.TIKTOK, SourceType.ARTICLE]:
            if not source.url:
                return {"error": "URL required for this source type"}
            
            # Run the synchronous Apify call in a thread to verify async flow don't block
            transcription = await asyncio.to_thread(transcribe_media, source.url)
            
            if "error" in transcription:
                logger.error(f"❌ Failed to ingest {source.url}: {transcription['error']}")
                return {"error": transcription['error'], "url": source.url}
                
            return {
                "type": source.type,
                "content": transcription.get("full_text", ""),
                "notes": source.notes,
                "metadata": {
                    "title": transcription.get("title", ""),
                    "author": transcription.get("author", ""),
                    "url": transcription.get("original_url", "")
                }
            }
            
        else:
            return {"error": "Unknown source type"}
            
    except Exception as e:
        logger.error(f"Error ingesting source: {e}")
        return {"error": str(e)}

async def ingest_all_sources(sources: List[ResearchSource]) -> List[Dict]:
    """
    Ingests multiple sources concurrently.
    """
    logger.info(f"🔄 Starting concurrent ingestion for {len(sources)} sources...")
    results = await asyncio.gather(*(ingest_source(s) for s in sources))
    
    valid_results = [r for r in results if "error" not in r]
    errors = [r for r in results if "error" in r]
    
    if errors:
        logger.warning(f"⚠️ {len(errors)} sources failed to ingest.")
        
    logger.info(f"✅ Successfully ingested {len(valid_results)} sources.")
    return valid_results
