import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse
from dotenv import load_dotenv

load_dotenv()

LOGS_DIR = Path(os.getenv("LOGS_DIR", "logs"))
MASTER_LOG_FILE = LOGS_DIR / "run.jsonl"

app = FastAPI(title="Data Analyst Agent Log Server", version="1.0.0")


@app.get("/")
def health_check():
    return {"status": "ok", "service": "Data Analyst Agent Log Server"}


@app.get("/run.jsonl")
def get_master_log():
    """Serves the master run log as JSONL for grading review."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    if not MASTER_LOG_FILE.exists():
        # Touch file if not existing
        MASTER_LOG_FILE.touch()
    return FileResponse(
        path=MASTER_LOG_FILE,
        media_type="application/x-ndjson",
        filename="run.jsonl",
    )


@app.get("/logs/{session_id}.jsonl")
def get_session_log(session_id: str):
    """Serves session-specific run log as JSONL."""
    log_path = LOGS_DIR / f"{session_id}.jsonl"
    if not log_path.exists():
        raise HTTPException(status_code=404, detail="Log file not found")
    return FileResponse(
        path=log_path,
        media_type="application/x-ndjson",
        filename=f"{session_id}.jsonl",
    )


def start_server(host: str = "0.0.0.0", port: int = 8000):
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    start_server(port=port)
