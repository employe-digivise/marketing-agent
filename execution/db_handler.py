import json
import os
import uuid
from datetime import datetime
from typing import List, Dict, Optional

DB_FILE = "data/db_insights.json"

class DBHandler:
    def __init__(self, db_path: str = DB_FILE):
        self.db_path = db_path
        self._ensure_db()

    def _ensure_db(self):
        """Ensure the database file and directory exist."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        if not os.path.exists(self.db_path):
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump([], f)

    def _read_db(self) -> List[Dict]:
        with open(self.db_path, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def _write_db(self, data: List[Dict]):
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def create_insight(self, content_payload: Dict, topic: str) -> Dict:
        """Create a new insight in PENDING status."""
        insights = self._read_db()
        
        new_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        new_insight = {
            "id": new_id,
            "status": "PENDING",
            "created_at": timestamp,
            "updated_at": timestamp,
            "topic": topic,
            "content_payload": content_payload
        }
        
        insights.insert(0, new_insight) # Prepend to show newest first
        self._write_db(insights)
        return new_insight

    def get_insight(self, insight_id: str) -> Optional[Dict]:
        insights = self._read_db()
        for item in insights:
            if item["id"] == insight_id:
                return item
        return None

    def list_insights(self, status: Optional[str] = None, limit: int = 50) -> List[Dict]:
        insights = self._read_db()
        if status:
            filtered = [item for item in insights if item.get("status") == status]
            return filtered[:limit]
        return insights[:limit]

    def update_insight(self, insight_id: str, updates: Dict) -> Optional[Dict]:
        """Update fields of an insight (e.g., content_payload, status)."""
        insights = self._read_db()
        for item in insights:
            if item["id"] == insight_id:
                item.update(updates)
                item["updated_at"] = datetime.now().isoformat()
                self._write_db(insights)
                return item
        return None

    def delete_insight(self, insight_id: str) -> bool:
        insights = self._read_db()
        initial_len = len(insights)
        insights = [item for item in insights if item["id"] != insight_id]
        if len(insights) < initial_len:
            self._write_db(insights)
            return True
        return False
        
    def get_stats(self) -> Dict:
        insights = self._read_db()
        total = len(insights)
        pending = len([i for i in insights if i.get("status") == "PENDING"])
        published = len([i for i in insights if i.get("status") == "PUBLISHED"])
        return {
            "total": total,
            "pending": pending,
            "published": published
        }
