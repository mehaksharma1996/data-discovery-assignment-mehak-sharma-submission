import sys, json
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def clean(s: str) -> str:
    return " ".join((s or "").split()).strip()

def is_relevant_link(text: str, href: str) -> bool:
    blob = (text + " " + href).lower()

    # Exclude noise
    if any(x in blob for x in [
        "privacy", "cookie", "terms", "linkedin", "facebook",
        "twitter", "instagram", "mailto:", "javascript:"
    ]):
        return False

    # Include high-signal data points
    if href.lower().endswith(".pdf"):
        return True

    if any(k in blob for k in [
        "earnings release",
        "quarter results",
        "transcript",
        "presentation",
        "slides",
        "download",
        "financial results"
    ]):
        return True

    return False

def extract_facts(url: str, html: str):
    soup = BeautifulSoup(html, "lxml")
    main = soup.find("main")
    if main:
        soup = main
    facts = []
    seen_links = set()

    # Title
    if soup.title and soup.title.get_text():
        title = clean(soup.title.get_text())
        if title:
            facts.append({
                "fact_type": "metadata",
                "field": "title",
                "value": title,
                "value_type": "string",
                "unit": None,
                "context": None,
                "evidence": {
                    "method": "soup",
                    "selector_or_pattern": "title",
                    "text_snippet": title
                }
            })

    # Meta description
    meta = soup.find("meta", attrs={"name": "description"})
    if meta and meta.get("content"):
        desc = clean(meta.get("content"))
        if desc:
            facts.append({
                "fact_type": "metadata",
                "field": "meta_description",
                "value": desc,
                "value_type": "string",
                "unit": None,
                "context": None,
                "evidence": {
                    "method": "soup",
                    "selector_or_pattern": 'meta[name="description"]',
                    "text_snippet": desc
                }
            })

    # Headings
    for tag in ["h1", "h2"]:
        for h in soup.find_all(tag):
            txt = clean(h.get_text())
            if not txt:
                continue
            facts.append({
                "fact_type": "heading",
                "field": tag,
                "value": txt,
                "value_type": "string",
                "unit": None,
                "context": None,
                "evidence": {
                    "method": "soup",
                    "selector_or_pattern": tag,
                    "text_snippet": txt
                }
            })

    # Relevant links
    for a in soup.find_all("a"):
        href = (a.get("href") or "").strip()
        if not href:
            continue
        text = clean(a.get_text() or "")
        abs_href = urljoin(url, href)

        # Handling page duplicate
        key = abs_href.lower()
        if key in seen_links:
            continue

        if is_relevant_link(text, abs_href):
            seen_links.add(key)
            facts.append({
                "fact_type": "link",
                "field": "pdf_link" if abs_href.lower().endswith(".pdf") else "relevant_link",
                "value": abs_href,
                "value_type": "url",
                "unit": None,
                "context": None,
                "evidence": {
                    "method": "soup",
                    "selector_or_pattern": "a[href]",
                    "text_snippet": text or abs_href
                }
            })

    # Tables
    tables = soup.find_all("table")

    for ti, table in enumerate(tables):
        rows = table.find_all("tr")

        # Skip tiny tables
        if len(rows) < 2:
            continue

        for ri, tr in enumerate(rows[:15]):
            cells = []
            for cell in tr.find_all(["th", "td"]):
                t = clean(cell.get_text())
                if t:
                    cells.append(t)

            if not cells:
                continue

            facts.append({
                "fact_type": "table_row",
                "field": "table_row",
                "table_index": ti,
                "row_index": ri,
                "cells": cells,
                "value": None,
                "value_type": "array",
                "unit": None,
                "context": None,
                "evidence": {
                    "method": "table_parse",
                    "selector_or_pattern": "table tr th/td",
                    "text_snippet": " | ".join(cells[:12])
                }
            })

    return facts

def main():
    payload = json.loads(sys.stdin.read() or "{}")
    url = payload.get("url")
    html = payload.get("html")

    if not url or not html:
        print(json.dumps({"error": "missing url or html", "facts": []}))
        return

    facts = extract_facts(url, html)
    print(json.dumps({"url": url, "facts": facts}))

if __name__ == "__main__":
    main()