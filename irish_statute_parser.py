"""
Parser for Irish Statute Book regulatory documents.
Source: https://www.irishstatutebook.ie
Extracts title, metadata, parts, and sections into structured JSON.

Usage:
    python irish_statute_parser.py --url https://www.irishstatutebook.ie/eli/2018/act/25/enacted/en/print.html
    python irish_statute_parser.py --file local_copy.html
"""

import json
import argparse
from pathlib import Path
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; RegulatoryParserBot/1.0)"
    )
}


def fetch_html(url: str) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.text


def load_html(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def parse_statute(html: str, source_url: str = "") -> dict:
    soup = BeautifulSoup(html, "html.parser")

    # --- Metadata ---
    title = soup.select_one("h1") or soup.select_one("title")
    title_text = title.get_text(strip=True) if title else ""

    date = ""
    date_meta = soup.find("meta", {"name": "eli:date_document"})
    if date_meta:
        date = date_meta.get("content", "")

    description = ""
    desc_meta = soup.find("meta", {"name": "eli:description"})
    if desc_meta:
        description = desc_meta.get("content", "")

    # --- Parts and Sections ---
    parts = []
    current_part = None

    # The statute body lives inside div.pageContent or the main container
    body = soup.select_one("div.pageContent") or soup.select_one("div#content") or soup.body

    if body:
        for el in body.find_all(["h2", "h3", "h4", "p", "div"]):
            tag = el.name
            css_classes = el.get("class", [])
            text = el.get_text(strip=True)

            if not text:
                continue

            # Detect PART headings — e.g. "PART 1", "PART 2"
            if tag in ("h2", "h3") and ("part" in text.lower()[:10] or "parte" in text.lower()[:10]):
                current_part = {
                    "part": text,
                    "sections": []
                }
                parts.append(current_part)
                continue

            # Detect section headings — numeric anchors like "1.", "2.", "Section 1"
            if tag in ("h3", "h4") and any(c in ["section", "sectionTitle", "akn-section"] for c in css_classes):
                section = {
                    "heading": text,
                    "body": []
                }
                if current_part is None:
                    current_part = {"part": "General", "sections": []}
                    parts.append(current_part)
                current_part["sections"].append(section)
                continue

            # Collect paragraph body text into the last section
            if tag == "p" and current_part and current_part["sections"]:
                current_part["sections"][-1]["body"].append(text)

    # --- Fallback: simpler flat section extraction if structure above yields nothing ---
    if not parts:
        parts = _fallback_parse(body)

    return {
        "source_url": source_url,
        "title": title_text,
        "date": date,
        "description": description,
        "parts": parts
    }


def _fallback_parse(body) -> list:
    """
    Fallback: grab all heading + paragraph pairs sequentially.
    Used when the document doesn't follow the expected class structure.
    """
    parts = []
    current = None

    if not body:
        return parts

    for el in body.find_all(["h1", "h2", "h3", "h4", "p"]):
        text = el.get_text(strip=True)
        if not text:
            continue
        if el.name in ("h1", "h2", "h3", "h4"):
            current = {"heading": text, "body": []}
            parts.append(current)
        elif el.name == "p" and current:
            current["body"].append(text)

    return parts


def run(url: str = None, file: str = None) -> dict:
    if file:
        html = load_html(file)
        source = file
    elif url:
        html = fetch_html(url)
        source = url
    else:
        raise ValueError("Provide --url or --file")

    result = parse_statute(html, source_url=source)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse Irish Statute Book regulatory HTML to JSON")
    parser.add_argument("--url", help="URL to fetch and parse")
    parser.add_argument("--file", help="Local HTML file to parse")
    parser.add_argument("--output", help="Output JSON file (optional)")
    args = parser.parse_args()

    data = run(url=args.url, file=args.file)
    output_json = json.dumps(data, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).write_text(output_json, encoding="utf-8")
        print(f"Saved to {args.output}")
    else:
        print(output_json)