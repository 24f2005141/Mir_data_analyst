# Data Analyst Telegram Bot (LLM Agent)

An LLM-powered Telegram Bot Agent designed for automated data analysis tasks. When messaged a data-analysis question (single-turn or multi-turn), the agent analyzes the prompt, fetches data, executes code or calculations, and replies with a single valid JSON object containing the `answer` and a public, wget-able `log_url`.

## Features

- **Multi-Turn Conversation Support**: Tracks chat history per Telegram session to resolve multi-turn analytical questions.
- **Python Execution Tool (REPL)**: Runs Python code dynamically with pre-loaded libraries (`pandas`, `duckdb`, `bs4`, `requests`, `numpy`, `scipy`, `pdfplumber`).
- **Web Search & Data Fetching**: Locates public datasets (MOSPI, data.gov.in, SRS bulletins, etc.) and extracts data from HTML, CSV, JSON, and PDF files.
- **Structured JSON Output**: Strictly formats responses as a single JSON object matching the requested schema.
- **Public Log Delivery**: Integrated FastAPI log server serving step-by-step execution logs at `/run.jsonl`.

## Project Structure

```
├── agent/
│   ├── core.py         # LLM Agent core, prompt engineering, and ReAct loop
│   ├── logger.py       # JSONL run logger
│   └── tools.py        # Python interpreter, Web search, and Web fetch tools
├── bot/
│   ├── log_server.py   # FastAPI HTTP server delivering /run.jsonl
│   └── telegram_bot.py # Telegram bot listener & chat session manager
├── tests/
│   └── test_agent.py   # Unit tests for JSON output validation & log server
├── eval_harness/       # Cloned grading pipeline & test question suites
├── main.py             # Application entry point (runs log server + bot)
├── requirements.txt    # Python dependencies
└── README.md           # Documentation
```

## Setup & Local Development

### 1. Installation

Clone the repository and install dependencies:

```bash
git clone <your-repo-url>
cd TDS-PROJECT
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Set the following variables in `.env`:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
GEMINI_API_KEY=your_gemini_api_key
PUBLIC_BASE_URL=https://your-public-host-url
PORT=8000
```

### 3. Run Unit Tests

Run pytest to verify the agent and log server:

```bash
python -m pytest
```

### 4. Start the Agent & Log Server

Run `main.py` to start the HTTP log server (on port 8000) and the Telegram bot listener:

```bash
python main.py
```

## Deployment & Public Log URL

To ensure your bot stays reachable and public during grading:

1. **Deploying the Bot**: Deploy to a cloud service (e.g., Render, Railway, Hugging Face Spaces, or AWS EC2).
2. **Exposing `log_url`**: Set `PUBLIC_BASE_URL` in `.env` to your public app domain (e.g., `https://your-app.onrender.com`).
3. **Verify Log Endpoint**: Ensure `wget https://your-host/run.jsonl` successfully downloads the `.jsonl` log file.

## Registration Identifiers

- **GitHub Repository**: `<your-github-repo-url>`
- **Telegram Bot Username**: `<your_telegram_bot_username>`
