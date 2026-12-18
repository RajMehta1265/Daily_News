#!/usr/bin/env python3
"""Daily 07:00 AM IST Morning Tech Gazette generator.

Fetches Tech News, Voice AI (India & Global), and newly trending tools/libraries,
synthesizes them via Gemini into structured editorial JSON, and writes data/YYYY-MM-DD.json.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import feedparser
import requests
from google import genai
from google.genai import types

IST = timezone(timedelta(hours=5, minutes=30))
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

REQUEST_TIMEOUT = 12
USER_AGENT = "MorningTechGazette/1.0 (+https://github.com)"


def clean_html(raw_html: str) -> str:
    """Strip HTML tags and collapse whitespace from RSS summaries."""
    text = re.sub(r"<[^>]+>", " ", raw_html or "")
    return re.sub(r"\s+", " ", text).strip()


def fetch_rss_items(url: str, source_name: str, limit: int = 8) -> list[dict[str, str]]:
    """Fetch and normalize entries from an RSS/Atom feed."""
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        feed = feedparser.parse(resp.text)
        items: list[dict[str, str]] = []
        for entry in feed.entries[:limit]:
            items.append(
                {
                    "title": getattr(entry, "title", "").strip(),
                    "link": getattr(entry, "link", "").strip(),
                    "summary": clean_html(getattr(entry, "summary", ""))[:360],
                    "source": source_name,
                    "published": getattr(entry, "published", ""),
                }
            )
        return [i for i in items if i["title"] and i["link"]]
    except Exception as exc:
        print(f"[warn] RSS fetch failed for {source_name}: {exc}", file=sys.stderr)
        return []


def fetch_hn_stories(endpoint: str, label: str, limit: int = 12) -> list[dict[str, str]]:
    """Fetch top or Show HN stories from the Hacker News Firebase API."""
    try:
        ids_resp = requests.get(
            f"https://hacker-news.firebaseio.com/v0/{endpoint}.json",
            timeout=REQUEST_TIMEOUT,
        )
        ids_resp.raise_for_status()
        story_ids = ids_resp.json()[:limit]
        items: list[dict[str, str]] = []
        for sid in story_ids:
            r = requests.get(
                f"https://hacker-news.firebaseio.com/v0/item/{sid}.json",
                timeout=REQUEST_TIMEOUT,
            )
            if r.status_code != 200:
                continue
            data = r.json() or {}
            title = data.get("title", "").strip()
            url = data.get("url") or f"https://news.ycombinator.com/item?id={sid}"
            if title:
                items.append(
                    {
                        "title": title,
                        "link": url,
                        "summary": f"HN score: {data.get('score', 0)}, comments: {data.get('descendants', 0)}",
                        "source": label,
                        "published": "",
                    }
                )
        return items
    except Exception as exc:
        print(f"[warn] HN fetch failed ({endpoint}): {exc}", file=sys.stderr)
        return []


def fetch_github_trending(days_back: int = 7, limit: int = 10) -> list[dict[str, str]]:
    """Fetch recently created popular repositories from GitHub Search API."""
    since = (datetime.now(IST) - timedelta(days=days_back)).strftime("%Y-%m-%d")
    url = (
        f"https://api.github.com/search/repositories"
        f"?q=created:>{since}+stars:>40&sort=stars&order=desc&per_page={limit}"
    )
    try:
        headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
        gh_token = os.environ.get("GITHUB_TOKEN")
        if gh_token:
            headers["Authorization"] = f"Bearer {gh_token}"
        resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        repos = resp.json().get("items", [])
        return [
            {
                "title": r["full_name"],
                "link": r["html_url"],
                "summary": f"{r.get('description') or ''} (Language: {r.get('language') or 'Multi'}, Stars: {r.get('stargazers_count', 0)})",
                "source": "GitHub Trending",
                "published": r.get("created_at", ""),
            }
            for r in repos
        ]
    except Exception as exc:
        print(f"[warn] GitHub trending fetch failed: {exc}", file=sys.stderr)
        return []


def collect_raw_signals() -> dict[str, list[dict[str, str]]]:
    """Gather raw articles and repos for all 3 sections."""
    tech_news = (
        fetch_hn_stories("topstories", "Hacker News", limit=12)
        + fetch_rss_items("https://techcrunch.com/feed/", "TechCrunch", limit=8)
        + fetch_rss_items("https://www.theverge.com/rss/index.xml", "The Verge", limit=6)
        + fetch_rss_items("https://inc42.com/feed/", "Inc42", limit=6)
    )

    india_q = quote_plus(
        '"Voice AI" OR "Sarvam AI" OR "Bhashini" OR "Krutrim" OR "Gnani" OR "Bolna" OR "Indic TTS" India'
    )
    global_q = quote_plus(
        '"Voice AI" OR "ElevenLabs" OR "Deepgram" OR "LiveKit" OR "Cartesia" OR "WebRTC" OR "VAD" OR "endpointing"'
    )

    voice_india = fetch_rss_items(
        f"https://news.google.com/rss/search?q={india_q}&hl=en-IN&gl=IN&ceid=IN:en",
        "Google News India",
        limit=10,
    )
    if not voice_india:
        # Fallback if Google News rate-limits (HTTP 429): pull AI/Voice stories from Indian tech feeds
        indian_feeds = (
            fetch_rss_items("https://inc42.com/feed/", "Inc42", limit=10)
            + fetch_rss_items("https://entrackr.com/feed/", "Entrackr", limit=10)
        )
        ai_keywords = ("ai", "voice", "speech", "llm", "sarvam", "bhashini", "fintech", "agent")
        matched = [
            item
            for item in indian_feeds
            if any(k in (item["title"] + " " + item["summary"]).lower() for k in ai_keywords)
        ]
        voice_india = (matched or indian_feeds)[:4]
    voice_global = (
        fetch_rss_items(
            f"https://news.google.com/rss/search?q={global_q}&hl=en-US&gl=US&ceid=US:en",
            "Google News Global",
            limit=10,
        )
        + fetch_rss_items("https://rss.arxiv.org/rss/cs.SD", "arXiv Audio/Speech", limit=5)
    )

    new_tech = (
        fetch_github_trending(days_back=7, limit=10)
        + fetch_hn_stories("showstories", "Show HN", limit=10)
    )

    return {
        "tech_news": tech_news,
        "voice_india": voice_india,
        "voice_global": voice_global,
        "new_tech": new_tech,
    }


def build_prompt(raw: dict[str, list[dict[str, str]]], date_str: str, edition_no: int) -> str:
    """Construct the Gemini prompt for structured broadsheet JSON."""
    return f"""
You are the chief editor of "The Morning Tech Gazette", an editorial daily briefing published at 07:00 AM IST.
Today's date is {date_str} (Edition No. {edition_no}).

Using the raw signals below, produce a crisp, factual, high-signal JSON edition with NO hallucinated URLs (always use URLs from the provided signals).

Return valid JSON matching this exact schema:
{{
  "editionNumber": {edition_no},
  "date": "{date_str}",
  "generatedAt": "{datetime.now(IST).isoformat()}",
  "weatherLine": "One crisp editorial sentence summarizing the mood of today's tech, Voice AI, and developer tooling.",
  "numbers": [
    {{ "value": "e.g. 6", "label": "short label explaining the number" }},
    {{ "value": "...", "label": "..." }},
    {{ "value": "...", "label": "..." }},
    {{ "value": "...", "label": "..." }}
  ],
  "techNews": [
    {{
      "id": "tn-1",
      "title": "Sharp newspaper headline",
      "deck": "1-sentence italic sub-headline",
      "summary": "2-3 concise sentences explaining what happened.",
      "takeaway": "1 actionable sentence: What to do next / Why it matters.",
      "category": "AI | Cloud | India Tech | Hardware | Security | DevTools",
      "ignosisFit": "Agent Builder | Agent Library | Telephony / PSTN | Collections Ops | Compliance",
      "impact": "ops | money | customer | noise",
      "source": "Source name",
      "url": "https://...",
      "isLead": true
    }}
  ],
  "voiceAI": {{
    "india": [
      {{
        "id": "vai-in-1",
        "title": "Headline",
        "organization": "Company / Initiative (e.g. Sarvam AI, Bhashini, Krutrim, Gnani.ai)",
        "summary": "2-3 concise sentences on what is happening in Indian Voice AI.",
        "category": "Indic TTS | ASR | Telephony | Startup | Policy",
        "ignosisFit": "Agent Library | Agent Builder | Telephony / PSTN | Compliance",
        "source": "Source name",
        "url": "https://..."
      }}
    ],
    "global": [
      {{
        "id": "vai-gl-1",
        "title": "Headline",
        "organization": "Company / Project (e.g. ElevenLabs, Deepgram, LiveKit, Cartesia, OpenAI)",
        "summary": "2-3 concise sentences on global Voice AI progress.",
        "category": "Realtime API | TTS | STT | Open Weights | Agents",
        "ignosisFit": "Agent Library | Agent Builder | Telephony / PSTN",
        "source": "Source name",
        "url": "https://..."
      }}
    ]
  }},
  "newTechAndCode": [
    {{
      "id": "nt-1",
      "name": "Library or Tool Name",
      "tagline": "1-line description of what it does",
      "ecosystem": "Python | TypeScript | CLI | Rust | AI",
      "starsOrVersion": "e.g. 1.2k stars or v0.4.0",
      "verdict": "Adopt | Benchmark | Watch",
      "ignosisFit": "Agent Builder | Agent Library | Collections Ops | Dev Automation",
      "automationUseCase": "1-2 sentences explaining how a developer can use this to automate a repetitive task.",
      "installCommand": "pip install ... or npm i ...",
      "language": "python | typescript | bash",
      "codeSnippet": "Clean, runnable 10-20 line automation example using this library/tool",
      "sourceUrl": "https://..."
    }}
  ]
}}

Requirements:
- Include 5 to 6 items in `techNews` (first item has `isLead: true`, others `false`).
- Include 3 to 4 items in `voiceAI.india` and 3 to 4 items in `voiceAI.global`.
- Include 4 items in `newTechAndCode`, each with a genuinely useful, copy-pasteable `codeSnippet` for automating a real task.
- Keep prose crisp, plain, and newspaper-sharp.

RAW SIGNALS:
{json.dumps(raw, indent=2)[:28000]}
""".strip()


def next_edition_number() -> int:
    """Count existing editions in data/ to assign the next issue number."""
    if not DATA_DIR.exists():
        return 1
    existing = [p for p in DATA_DIR.glob("*.json") if p.stem[:4].isdigit()]
    return len(existing) + 1


def build_fallback_edition(
    raw: dict[str, list[dict[str, str]]], date_str: str, edition_no: int
) -> dict[str, Any]:
    """Build a complete 3-page edition without any LLM API key."""
    tech_items = raw["tech_news"][:6]
    india_items = raw["voice_india"][:4]
    global_items = raw["voice_global"][:4]
    new_tech_items = raw["new_tech"][:4]

    tech_news = []
    for idx, item in enumerate(tech_items):
        tech_news.append(
            {
                "id": f"tn-{idx + 1}",
                "title": item["title"],
                "deck": f"Reported by {item['source']}.",
                "summary": item["summary"] or item["title"],
                "takeaway": f"Read the full dispatch from {item['source']} for implementation details.",
                "category": "India Tech" if item["source"] == "Inc42" else "Tech",
                "ignosisFit": "Collections Ops" if idx % 2 == 0 else "Agent Builder",
                "impact": "ops" if idx % 2 == 0 else "money",
                "source": item["source"],
                "url": item["link"],
                "isLead": idx == 0,
            }
        )

    def map_voice(items: list[dict[str, str]], prefix: str) -> list[dict[str, Any]]:
        return [
            {
                "id": f"{prefix}-{idx + 1}",
                "title": item["title"],
                "organization": item["source"],
                "summary": item["summary"] or item["title"],
                "category": "Voice AI",
                "ignosisFit": "Telephony / PSTN" if prefix == "vai-in" else "Agent Library",
                "source": item["source"],
                "url": item["link"],
            }
            for idx, item in enumerate(items)
        ]

    new_tech_and_code = []
    for idx, item in enumerate(new_tech_items):
        is_gh = item["source"] == "GitHub Trending"
        repo_name = item["title"]
        if is_gh:
            install_cmd = f"git clone {item['link']}.git"
            lang = "bash"
            snippet = (
                f"# Clone and inspect {repo_name}\n"
                f"git clone {item['link']}.git\n"
                f"cd {repo_name.split('/')[-1]}\n"
                f"ls -la"
            )
        else:
            install_cmd = f"# Open {item['link']}"
            lang = "python"
            snippet = (
                f'import webbrowser\n\n'
                f'# Inspect Show HN launch: {repo_name}\n'
                f'webbrowser.open("{item["link"]}")'
            )

        new_tech_and_code.append(
            {
                "id": f"nt-{idx + 1}",
                "name": repo_name,
                "tagline": (item["summary"] or repo_name)[:160],
                "ecosystem": "GitHub" if is_gh else "Show HN",
                "starsOrVersion": item["source"],
                "verdict": "Benchmark",
                "ignosisFit": "Agent Builder",
                "automationUseCase": f"Evaluate {repo_name} for automating daily developer or research workflows.",
                "installCommand": install_cmd,
                "language": lang,
                "codeSnippet": snippet,
                "sourceUrl": item["link"],
            }
        )

    return {
        "editionNumber": edition_no,
        "date": date_str,
        "generatedAt": datetime.now(IST).isoformat(),
        "weatherLine": (
            f"Morning edition #{edition_no} assembled directly from live RSS feeds and GitHub Trending "
            f"({len(tech_news)} tech stories, {len(india_items) + len(global_items)} Voice AI updates, "
            f"and {len(new_tech_and_code)} new tools)."
        ),
        "numbers": [
            {"value": str(len(tech_news)), "label": "tech stories fetched for the morning brief"},
            {"value": str(len(india_items)), "label": "India Voice AI dispatches tracked"},
            {"value": str(len(global_items)), "label": "Global Voice AI & audio updates"},
            {"value": str(len(new_tech_and_code)), "label": "new tools & repos from GitHub / Show HN"},
        ],
        "techNews": tech_news,
        "voiceAI": {
            "india": map_voice(india_items, "vai-in"),
            "global": map_voice(global_items, "vai-gl"),
        },
        "newTechAndCode": new_tech_and_code,
    }


def generate_edition() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    today_str = datetime.now(IST).strftime("%Y-%m-%d")
    out_path = DATA_DIR / f"{today_str}.json"

    print(f"[info] Collecting signals for {today_str} (IST)...")
    raw = collect_raw_signals()
    edition_no = next_edition_number()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("[info] No GEMINI_API_KEY set; building edition in free zero-API-key RSS/GitHub mode.")
        payload = build_fallback_edition(raw, today_str, edition_no)
    else:
        prompt = build_prompt(raw, today_str, edition_no)
        model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        print(f"[info] Synthesizing edition #{edition_no} with {model_name}...")

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.3,
            ),
        )
        payload = json.loads(response.text)

    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[ok] Wrote {out_path}")
    post_to_slack(payload)
    return out_path


def post_to_slack(payload: dict[str, Any]) -> None:
    """Optionally post the 'In one minute' digest to Slack if SLACK_WEBHOOK_URL is set."""
    webhook = os.environ.get("SLACK_WEBHOOK_URL", "").strip()
    if not webhook:
        return
    bullets = "\n".join(
        f"• *{s.get('ignosisFit', s.get('category', 'Tech'))}*: <{s['url']}|{s['title']}>"
        for s in payload.get("techNews", [])[:5]
    )
    site_url = os.environ.get("GAZETTE_URL", "").strip()
    footer = f"\n<{site_url}|Open full 3-page Gazette →>" if site_url else ""
    text = f"*The Morning Tech Gazette — {payload['date']} (07:00 IST)*\n{payload['weatherLine']}\n\n{bullets}{footer}"
    try:
        resp = requests.post(webhook, json={"text": text}, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        print("[ok] Posted morning digest to Slack.")
    except Exception as exc:
        print(f"[warn] Slack webhook post failed: {exc}", file=sys.stderr)


if __name__ == "__main__":
    generate_edition()
