# Regulatory Document Parser

Python parser that extracts structured JSON from HTML regulatory/legal documents published on public government websites.

Built as a work sample demonstrating HTML parsing with BeautifulSoup and CSS selectors.

---

## What it does

Given a URL or a local HTML file from a regulatory source (e.g. Irish Statute Book), the parser extracts:

- Document **title** and **metadata** (date, description)
- **Parts** and **sections** with their headings and body text
- Clean, structured **JSON output** ready for downstream processing

---

## Example

Input URL:
```
https://www.irishstatutebook.ie/eli/2018/act/25/enacted/en/print.html
```

Output JSON structure:
```json
{
  "source_url": "https://www.irishstatutebook.ie/...",
  "title": "Markets in Financial Instruments Act 2018",
  "date": "2018-10-29",
  "description": "An Act to make provision...",
  "parts": [
    {
      "part": "PART 1 — Preliminary and General",
      "sections": [
        {
          "heading": "1. Short title",
          "body": ["This Act may be cited as the Markets in Financial Instruments Act 2018."]
        }
      ]
    }
  ]
}
```

---

## Usage

**From a URL:**
```bash
python irish_statute_parser.py --url https://www.irishstatutebook.ie/eli/2018/act/25/enacted/en/print.html
```

**From a local HTML file (offline):**
```bash
python irish_statute_parser.py --file local_copy.html
```

**Save output to file:**
```bash
python irish_statute_parser.py --url <URL> --output result.json
```

---

## Tech stack

- Python 3.10+
- BeautifulSoup4
- Requests

Install dependencies:
```bash
pip install beautifulsoup4 requests
```

---

## CSS selectors used

The parser targets the document structure using selectors such as:

```python
soup.select_one("h1")                         # document title
soup.find("meta", {"name": "eli:date_document"})  # publication date
soup.find_all(["h2", "h3", "h4", "p"])        # parts, sections, body
el.get("class", [])                           # structural classification
```

A fallback parser handles documents with non-standard class structures by sequentially pairing headings with their following paragraphs.

---

## Part of a larger portfolio

This parser is a standalone work sample. My full Data Engineering portfolio includes batch and streaming pipelines built with PySpark, Apache Kafka, Airflow, and PostgreSQL:

- [github.com/matheustrindad](https://github.com/matheustrindad)
- [LinkedIn](https://www.linkedin.com/in/matheuscoimbra-data)