import io
import json
import os
import re
import sys
import trace
import traceback
import urllib.parse
from typing import Any, Dict, List, Optional
import urllib.request

import bs4
import duckdb
import pandas as pd
import requests

# Safety timeout for network requests & python execution
DEFAULT_TIMEOUT = 30


def execute_python(code: str) -> Dict[str, Any]:
    """Executes arbitrary Python code safely and captures stdout and return value.
    Provides pre-imported `pd` (pandas), `np` (numpy), `duckdb`, `re`, `json`, `requests`, `bs4`.
    """
    stdout_capture = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = stdout_capture

    global_namespace = {
        "pd": pd,
        "np": pd.np if hasattr(pd, "np") else None,
        "duckdb": duckdb,
        "re": re,
        "json": json,
        "requests": requests,
        "bs4": bs4,
        "io": io,
        "urllib": urllib,
    }
    local_namespace = {}

    try:
        exec(code, global_namespace, local_namespace)
        output = stdout_capture.getvalue()
        result = local_namespace.get("result", None)
        return {
            "success": True,
            "stdout": output,
            "result": str(result) if result is not None else None,
            "error": None,
        }
    except Exception as e:
        error_msg = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
        return {
            "success": False,
            "stdout": stdout_capture.getvalue(),
            "result": None,
            "error": error_msg,
        }
    finally:
        sys.stdout = old_stdout


def web_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Performs a web search via DuckDuckGo HTML search to locate datasets, articles, or MOSPI data."""
    try:
        url = "https://html.duckduckgo.com/html/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        data = {"q": query}
        res = requests.post(url, data=data, headers=headers, timeout=DEFAULT_TIMEOUT)
        soup = bs4.BeautifulSoup(res.text, "html.parser")

        results = []
        for a in soup.find_all("a", class_="result__url"):
            title_elem = a.find_parent("div", class_="result__body")
            title = title_elem.find("a", class_="result__a").get_text(strip=True) if title_elem else ""
            snippet = title_elem.find("a", class_="result__snippet").get_text(strip=True) if title_elem else ""
            href = a.get("href", "")
            if href.startswith("//"):
                href = "https:" + href
            results.append({"title": title, "snippet": snippet, "url": href})
            if len(results) >= max_results:
                break

        return results
    except Exception as e:
        return [{"error": f"Search failed: {str(e)}"}]


def fetch_url_content(url: str, max_chars: int = 8000) -> Dict[str, Any]:
    """Fetches text, CSV, or HTML content from a given URL."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()

        content_type = resp.headers.get("Content-Type", "").lower()

        if "csv" in content_type or url.endswith(".csv"):
            df = pd.read_csv(io.StringIO(resp.text))
            return {
                "type": "csv",
                "columns": list(df.columns),
                "shape": df.shape,
                "head": df.head(10).to_dict(orient="records"),
                "raw_preview": resp.text[:max_chars],
            }
        elif "json" in content_type or url.endswith(".json"):
            return {"type": "json", "data": resp.json()}
        else:
            soup = bs4.BeautifulSoup(resp.text, "html.parser")
            # Remove scripts & styles
            for s in soup(["script", "style"]):
                s.decompose()
            text = soup.get_text(separator="\n", strip=True)
            return {"type": "html", "text": text[:max_chars]}
    except Exception as e:
        return {"error": f"Failed to fetch {url}: {str(e)}"}


AVAILABLE_TOOLS = {
    "execute_python": execute_python,
    "web_search": web_search,
    "fetch_url_content": fetch_url_content,
}
