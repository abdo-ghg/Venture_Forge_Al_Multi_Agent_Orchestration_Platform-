from pathlib import Path
import os
import re
import json
import base64
import requests

from datetime import datetime
from typing import Optional
from langchain_core.tools import tool


BASE_DIR = Path(__file__).resolve().parent
INPUTS_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"


# =========================
# Internal file tools
# =========================

def read_input(filename):
    allowed = {
        "brand-brief.md",
        "marketing-brief.md",
        "strategy-brief.md",
    }

    if filename not in allowed:
        raise ValueError("Input file not allowed")

    path = INPUTS_DIR / filename

    if not path.exists():
        return (
            f"FILE_NOT_FOUND: {filename} has not been provided. "
            "Do not assume or invent its contents. Continue using the "
            "available briefs and list this file as a missing input in your answer."
        )

    return path.read_text(encoding="utf-8")


@tool
def read_brand_brief() -> str:
    """Read the brand brief and understand brand identity and voice."""
    return read_input("brand-brief.md")


@tool
def read_marketing_brief() -> str:
    """Read competitor and marketing research brief."""
    return read_input("marketing-brief.md")


@tool
def read_strategy_brief() -> str:
    """Read the main content strategy and execution instructions."""
    return read_input("strategy-brief.md")


@tool
def save_markdown_file(filename: str, content: str) -> str:
    """Save a Markdown file inside output only."""

    if not filename.endswith(".md"):
        raise ValueError("Only Markdown files are allowed")

    OUTPUT_DIR.mkdir(exist_ok=True)

    target = (OUTPUT_DIR / filename).resolve()

    if OUTPUT_DIR.resolve() not in target.parents:
        raise ValueError("Invalid output path")

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")

    return f"Saved: {target}"


@tool
def validate_marketing_content(
    content: str,
    platform: str = "general"
) -> str:
    """Validate marketing content before publishing."""

    issues = []

    limits = {
        "x": 280,
        "twitter": 280,
        "instagram": 2200,
        "linkedin": 3000,
    }

    limit = limits.get(platform.lower())

    if not content.strip():
        issues.append("Content is empty")

    if limit and len(content) > limit:
        issues.append(f"Character limit exceeded: {limit}")

    if re.search(r"\[(insert|add|your|link)", content, re.I):
        issues.append("Unresolved placeholder found")

    if issues:
        return "\n".join(issues)

    return "Content passed basic validation."


# =========================
# Web Search - Tavily
# =========================

@tool
def web_search(query: str, max_results: int = 8) -> str:
    """Search competitors, industry news, and marketing trends."""

    api_key = os.environ["TAVILY_API_KEY"]

    response = requests.post(
        "https://api.tavily.com/search",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "query": query,
            "max_results": max_results,
            "search_depth": "advanced",
        },
        timeout=45,
    )

    response.raise_for_status()

    return json.dumps(
        response.json().get("results", []),
        ensure_ascii=False,
        indent=2,
    )


# =========================
# Google Sheets
# =========================

@tool
def save_content_calendar_to_sheets(rows_json: str) -> str:
    """Append content calendar rows to Google Sheets."""

    import gspread

    credentials = os.environ["GOOGLE_SERVICE_ACCOUNT_FILE"]
    spreadsheet_id = os.environ["GOOGLE_SHEETS_SPREADSHEET_ID"]

    rows = json.loads(rows_json)

    client = gspread.service_account(filename=credentials)
    sheet = client.open_by_key(spreadsheet_id).sheet1

    headers = [
        "date",
        "platform",
        "content_pillar",
        "topic",
        "caption",
        "format",
        "status",
    ]

    if not sheet.row_values(1):
        sheet.append_row(headers)

    values = [
        [str(row.get(key, "")) for key in headers]
        for row in rows
    ]

    sheet.append_rows(values)

    return f"Saved {len(values)} calendar entries."

# =========================
# SEO - DataForSEO
# =========================

@tool
def seo_keyword_research(
    keywords: str,
    location_code: int,
    language_code: str = "en",
) -> str:
    """Get keyword search volume and competition data."""

    login = os.environ["DATAFORSEO_LOGIN"]
    password = os.environ["DATAFORSEO_PASSWORD"]

    keyword_list = [
        item.strip()
        for item in keywords.split(",")
        if item.strip()
    ]

    response = requests.post(
        "https://api.dataforseo.com/v3/keywords_data/google_ads/search_volume/live",
        auth=(login, password),
        json=[{
            "keywords": keyword_list,
            "location_code": location_code,
            "language_code": language_code,
        }],
        timeout=60,
    )

    response.raise_for_status()

    return json.dumps(
        response.json(),
        ensure_ascii=False,
        indent=2,
    )


# =========================
# Social Media - Buffer
# =========================

@tool
def schedule_social_post(
    channel_id: str,
    text: str,
    due_at_utc: Optional[str] = None,
) -> str:
    """Schedule a social media post through Buffer."""

    api_key = os.environ["BUFFER_API_KEY"]

    input_data = {
        "channelId": channel_id,
        "text": text,
        "schedulingType": "automatic",
        "mode": "customScheduled" if due_at_utc else "addToQueue",
    }

    if due_at_utc:
        parsed = datetime.fromisoformat(
            due_at_utc.replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            raise ValueError("Timestamp must include UTC timezone")

        input_data["dueAt"] = due_at_utc

    query = """
    mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess {
          post {
            id
            text
            status
            dueAt
          }
        }
        ... on MutationError {
          message
        }
      }
    }
    """

    response = requests.post(
        "https://api.buffer.com",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "query": query,
            "variables": {"input": input_data},
        },
        timeout=45,
    )

    response.raise_for_status()

    data = response.json()

    if data.get("errors"):
        raise RuntimeError(str(data["errors"]))

    result = data["data"]["createPost"]

    if result.get("message"):
        raise RuntimeError(result["message"])

    return json.dumps(
        result.get("post"),
        ensure_ascii=False,
        indent=2,
    )


# =========================
# Export all tools
# =========================

CONTENT_TOOLS = [
    read_brand_brief,
    read_marketing_brief,
    read_strategy_brief,
    validate_marketing_content,
    save_markdown_file,
    web_search,
    save_content_calendar_to_sheets,
    seo_keyword_research,
    schedule_social_post,
]