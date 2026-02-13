from enum import Enum
from typing import List, Optional
from pydantic import BaseModel

class SourceType(str, Enum):
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    ARTICLE = "article"
    TEXT = "text"

class ResearchSource(BaseModel):
    type: SourceType
    url: Optional[str] = None
    text_content: Optional[str] = None # For raw text input or manual override
    notes: Optional[str] = None # Specific user "notes" like "Tolong highlight bagian ini"

class SynthesisPayload(BaseModel):
    project_title: str = "Research Project"
    target_audience: str = "General Audience"
    goals: str = "Synthesize these sources into a comprehensive insight article."
    sources: List[ResearchSource]
    include_deep_research: bool = True
    callback_url: Optional[str] = None
