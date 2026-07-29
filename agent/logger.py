import json
import os
import time
from pathlib import Path
from typing import Any, Dict, Optional

LOGS_DIR = Path(os.getenv("LOGS_DIR", "logs"))
MASTER_LOG_FILE = LOGS_DIR / "run.jsonl"


class AgentLogger:
    """JSONL logger for tracking agent execution runs."""

    def __init__(self, session_id: Optional[str] = None):
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self.session_id = session_id or f"session_{int(time.time() * 1000)}"
        self.session_log_file = LOGS_DIR / f"{self.session_id}.jsonl"

    def log(self, event_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Appends a log entry to the session log file and master run.jsonl."""
        entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "session_id": self.session_id,
            "event_type": event_type,
            **data,
        }

        line = json.dumps(entry, ensure_ascii=False) + "\n"

        # Append to session-specific log file
        with open(self.session_log_file, "a", encoding="utf-8") as f:
            f.write(line)

        # Append to master run.jsonl log file
        with open(MASTER_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)

        return entry

    def log_input(self, user_message: str, chat_id: Optional[int] = None):
        return self.log("user_input", {"user_message": user_message, "chat_id": chat_id})

    def log_thinking(self, thought: str):
        return self.log("agent_thought", {"thought": thought})

    def log_tool_call(self, tool_name: str, tool_args: Dict[str, Any]):
        return self.log("tool_call", {"tool_name": tool_name, "tool_args": tool_args})

    def log_tool_result(self, tool_name: str, result: Any):
        return self.log("tool_result", {"tool_name": tool_name, "result": str(result)[:2000]})

    def log_output(self, answer: Any, log_url: str, raw_response: str = ""):
        return self.log("agent_output", {
            "answer": answer,
            "log_url": log_url,
            "raw_response": raw_response
        })

    def log_error(self, error_message: str):
        return self.log("error", {"error": error_message})
