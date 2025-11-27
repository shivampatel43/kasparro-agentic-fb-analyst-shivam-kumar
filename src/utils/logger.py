import json
import os
from datetime import datetime
from typing import Any, Dict

class JsonLogger:
    """Very simple JSON logger that appends events to a file."""

    def __init__(self, log_path: str):
        self.log_path = log_path
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        # if file does not exist, create empty list
        if not os.path.exists(self.log_path):
            with open(self.log_path, "w", encoding="utf-8") as f:
                json.dump([], f)

    def log(self, event: str, payload: Dict[str, Any] | None = None) -> None:
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event": event,
            "payload": payload or {},
        }
        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = []
        data.append(entry)
        with open(self.log_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
