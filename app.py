import os
import logging
import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, WebSocket, BackgroundTasks, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import Optional, List

# Execution Logic
from execution.run_workflow import run_workflow
from execution.publish_insight import publish_insight
from execution.db_handler import DBHandler
from execution.api_schemas import SynthesisPayload
from execution.synthesize_content import synthesize_content

app = FastAPI()
db = DBHandler()

# Global Loop for logging from threads
MAIN_LOOP = None

@app.on_event("startup")
async def startup_event():
    global MAIN_LOOP
    MAIN_LOOP = asyncio.get_running_loop()

# --------------------------------------------------------------------------
# 1. WebSocket Logging System
# --------------------------------------------------------------------------
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                pass 

manager = ConnectionManager()

class WebSocketLogHandler(logging.Handler):
    def emit(self, record):
        log_entry = self.format(record)
        if MAIN_LOOP and MAIN_LOOP.is_running():
            # Use threadsafe call to schedule broadcast on main loop
            asyncio.run_coroutine_threadsafe(manager.broadcast(log_entry), MAIN_LOOP)

# Setup Logger
ws_handler = WebSocketLogHandler()
formatter = logging.Formatter('%(message)s') # Keep simple for UI
ws_handler.setFormatter(formatter)
root_logger = logging.getLogger()
root_logger.addHandler(ws_handler)
root_logger.setLevel(logging.INFO)

# --------------------------------------------------------------------------
# 2. Data Models
# --------------------------------------------------------------------------
class InsightRequest(BaseModel):
    url_or_topic: str
    category: str = "marketplace"

class UpdateInsightRequest(BaseModel):
    # Flexible update model
    title: Optional[str] = None
    content: Optional[str] = None
    content_1: Optional[str] = None
    content_2: Optional[str] = None
    content_3: Optional[str] = None
    image_prompt: Optional[str] = None 

# --------------------------------------------------------------------------
# 3. API Endpoints
# --------------------------------------------------------------------------

@app.get("/")
async def get_dashboard():
    return FileResponse("dashboard.html")

@app.get("/dashboard_simple.html")
async def get_simple_dashboard():
    return FileResponse("dashboard_simple.html")

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/insights")
async def list_insights(status: str = None):
    return db.list_insights(status=status, limit=100)

@app.get("/api/stats")
async def get_stats():
    return db.get_stats()

@app.get("/api/insights/{insight_id}")
async def get_insight_detail(insight_id: str):
    item = db.get_insight(insight_id)
    if not item:
        raise HTTPException(status_code=404, detail="Insight not found")
    return item

@app.delete("/api/insights/{insight_id}")
async def delete_insight(insight_id: str):
    success = db.delete_insight(insight_id)
    if not success:
        raise HTTPException(status_code=404, detail="Insight not found")
    return {"success": True}

@app.post("/api/generate")
async def generate_draft(request: InsightRequest, background_tasks: BackgroundTasks):
    """Start workflow in Draft Mode (skip publish)."""
    # Use background_tasks to run the async wrapper
    background_tasks.add_task(handle_draft_generation, request.url_or_topic, request.category)
    return {"status": "accepted", "message": "Draft generation started"}

async def handle_draft_generation(input_data: str, category: str):
    """Async wrapper to run blocking workflow in thread pool."""
    logging.info(f"🚀 Starting Draft Generation for: {input_data}")
    
    loop = asyncio.get_running_loop()
    
    try:
        # Run blocking code in executor
        result = await loop.run_in_executor(None, run_workflow, input_data, category, True)
        
        if result.get("success"):
            payload = result.get("result")
            topic = payload.get("title", input_data[:50])
            
            # Save to JSON DB
            new_insight = db.create_insight(payload, topic)
            
            logging.info(f"✅ Draft Saved! ID: {new_insight['id']}")
            
            # Notify UI
            final_msg = json.dumps({"type": "DRAFT_CREATED", "data": new_insight})
            await manager.broadcast(final_msg)
        else:
            logging.error(f"❌ Failed: {result.get('error')}")
            await manager.broadcast("ERROR: Workflow Failed")
            
    except Exception as e:
        logging.error(f"❌ Exception: {str(e)}")
        await manager.broadcast(f"ERROR: {str(e)}")

@app.post("/api/insights/{insight_id}/publish")
async def publish_draft_to_webhook(insight_id: str):
    """Finalize draft and send to Webhook."""
    insight = db.get_insight(insight_id)
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    logging.info(f"🚀 Publishing Draft {insight_id}...")
    try:
        # Use the stored payload
        payload = insight["content_payload"]
        
        # Call the existing publisher script
        pub_result = publish_insight(payload)
        
        if pub_result.get("success"):
            # Update DB status
            db.update_insight(insight_id, {"status": "PUBLISHED"})
            logging.info("✅ Published via API.")
            return {"success": True, "result": pub_result}
        else:
            logging.error(f"❌ Publish Failed: {pub_result.get('error')}")
            return JSONResponse(status_code=500, content=pub_result)
            
    except Exception as e:
        logging.error(f"❌ Publish Exception: {str(e)}")
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/insights/{insight_id}/regenerate-image")
async def regenerate_image(insight_id: str, request: UpdateInsightRequest):
    """Regenerate a specific image (e.g., featured_image, image_1)."""
    insight = db.get_insight(insight_id)
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
        
    prompt = request.image_prompt
    if not prompt:
        # Fallback to existing logic if prompt missing? For now require prompt.
        return JSONResponse(status_code=400, content={"message": "Prompt required"})
        
    logging.info(f"🎨 Regenerating Image for {insight_id} with prompt: {prompt}")
    
    from execution.generate_insight_images import generate_single_image
    
    try:
        new_url = generate_single_image(prompt)
        # Update DB - Determine which image slot to update?
        # For this prototype we update 'featured_image' by default or we need a slot param.
        # Let's assume the UI sends the target slot or we just update featured_image for now as per UI.
        # Ideally request model has 'target_slot'. Let's stick to updating 'image_featured' and return it.
        
        payload = insight["content_payload"]
        payload["featured_image"] = new_url # Simple default
        # If we had image_1, image_2 we'd need logic.
        
        db.update_insight(insight_id, {"content_payload": payload})
        
        return {"success": True, "new_url": new_url}
        
    except Exception as e:
        logging.error(f"❌ Regen Failed: {str(e)}")
        return JSONResponse(status_code=500, content={"message": str(e)})

@app.post("/api/research/synthesize")
async def research_synthesize(payload: SynthesisPayload):
    """
    New Endpoint for Multi-Source Content Synthesis + Deep Research.
    Accepts mixed inputs (YouTube, Article, Text) and returns a synthesized article.
    """
    try:
        # Run synthesis (this can be slow, so ideally background tasks, but for response we await)
        # Note: If this takes > 30s, might need to use background tasks + webhook callback.
        # For now, we await to return immediate result for testing.
        result = await synthesize_content(payload)
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
            
        return result
    except Exception as e:
        logging.error(f"Synthesis Endpoint Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/insights/{insight_id}/update")
async def update_draft_content(insight_id: str, request: UpdateInsightRequest):
    """Update fields in the content payload."""
    insight = db.get_insight(insight_id)
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    payload = insight["content_payload"]
    
    # Update known fields
    if request.title: payload["title"] = request.title
    if request.content: payload["content"] = request.content
    if request.content_1: payload["content_1"] = request.content_1
    if request.content_2: payload["content_2"] = request.content_2
    if request.content_3: payload["content_3"] = request.content_3
    
    # Save back to DB
    db.update_insight(insight_id, {"content_payload": payload})
    return {"success": True, "message": "Draft updated"}
