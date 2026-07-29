import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agent.core import DataAnalystAgent
from agent.logger import MASTER_LOG_FILE
from bot.log_server import app


def test_agent_output_format():
    agent = DataAnalystAgent()
    user_msg = (
        'Which state has the highest maternal mortality rate based on MOSPI data? '
        'Reply with ONLY this JSON object and nothing else: '
        '{"answer": {"state": "<state name>"}, "log_url": "https://your-host/run.jsonl"}'
    )
    log_url = "http://localhost:8000/run.jsonl"
    result = agent.process_message(user_msg, session_id="test_session", log_url=log_url)

    assert isinstance(result, dict)
    assert "answer" in result
    assert "log_url" in result
    assert result["log_url"] == log_url
    assert "state" in result["answer"]


def test_log_server_endpoint():
    client = TestClient(app)
    response = client.get("/run.jsonl")
    assert response.status_code == 200

    # Ensure master log exists and contains valid JSON lines if not empty
    if MASTER_LOG_FILE.exists() and MASTER_LOG_FILE.stat().st_size > 0:
        lines = MASTER_LOG_FILE.read_text(encoding="utf-8").strip().splitlines()
        assert len(lines) > 0
        first_entry = json.loads(lines[0])
        assert "timestamp" in first_entry
        assert "event_type" in first_entry
