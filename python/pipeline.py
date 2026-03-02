import argparse
import csv
import json, os, time, re
import subprocess
from datetime import datetime, timezone

def utc_now_iso():
    return datetime.now(timezone.utc).isoformat()

def ensure_dir(p):
    os.makedirs(p, exist_ok=True)

def write_jsonl(path, obj):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj) + "\n")

def slugify_company_id(name: str) -> str:
    return (
        name.lower()
        .replace("&", "and")
        .replace(",", "")
        .replace(".", "")
        .replace(" ", "_")
    )

def detect_bot(html: str):
    """
    Returns (is_blocked: bool, reason: str | None)
    Detect common bot-protection / interstitial pages (Cloudflare, etc.)
    """
    if not html:
        return False, None

    # lowercased sample for fast checks
    sample = html[:200000].lower()

    # Cloudflare / bot checks
    phrases = [
        "just a moment",
        "checking your browser",
        "security verification",
        "verify you are human",
        "cf-browser-verification",
        "cloudflare",
        "attention required",
        "enable javascript and cookies",
    ]
    if any(p in sample for p in phrases):
        return True, "bot_protection_or_interstitial"

    return False, None

def parse_status_from_fetch(fetched: dict):
    """
    Normalize fetch outcome into parse_status.
    """
    if not fetched:
        return "error"
    if fetched.get("error"):
        return "error"
    html = fetched.get("html")
    if not html or not str(html).strip():
        return "empty"
    blocked, _ = detect_bot(html)
    if blocked:
        return "blocked"
    return "ok"

def run_python(script_path: str, payload: dict):
    # Runs another python script and returns parsed JSON
    p = subprocess.run(
        ["python", script_path],
        input=json.dumps(payload).encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8") or f"{script_path} exited with {p.returncode}")
    out = p.stdout.decode("utf-8")
    try:
        return json.loads(out)
    except Exception:
        raise RuntimeError(f"{script_path} did not return valid JSON.\nstdout:\n{out}\nstderr:\n{p.stderr.decode('utf-8')}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=2)  # not used yet (next step)
    ap.add_argument("--delayMs", type=int, default=750)
    args = ap.parse_args()

    run_id = utc_now_iso()
    started_at = utc_now_iso()

    out_dir = args.out
    ensure_dir(out_dir)

    pages_path = os.path.join(out_dir, "pages.jsonl")
    facts_path = os.path.join(out_dir, "facts.jsonl")
    summary_path = os.path.join(out_dir, "run_summary.json")

    # reset files
    for p in [pages_path, facts_path, summary_path]:
        if os.path.exists(p):
            os.remove(p)

    # read CSV
    rows = []
    with open(args.input, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)

    pages_ok = 0
    pages_failed = 0
    facts_emitted = 0

    for r in rows:
        company_name = (r.get("Company") or "").strip()
        company_id = slugify_company_id(company_name or "unknown_company")
        period = r.get("Period of Report")
        doc_type = r.get("Document Type")
        url = (r.get("URL") or "").strip()

        if not url:
            continue

        fetched_at = utc_now_iso()

        # 1) Fetch HTML using existing selenium script (unchanged)
        try:
            fetched = run_python("python/extract.py", {"url": url})
            status = parse_status_from_fetch(fetched)
            blocked, blocked_reason = detect_bot(fetched.get("html") or "")
        except Exception as e:
            write_jsonl(pages_path, {
                "run_id": run_id,
                "company_id": company_id,
                "company_name": company_name,
                "period_of_report": period,
                "document_type": doc_type,
                "source_url": url,
                "ok": False,
                "parse_status": "error",
                "fetched_at": fetched_at,
                "content_type": None,
                "error": str(e)
            })
            pages_failed += 1
            time.sleep(args.delayMs / 1000.0)
            continue

        # Parse_status (ok / blocked / empty / error) and write pages.jsonl
        page_record = {
            "run_id": run_id,
            "company_id": company_id,
            "company_name": company_name,
            "period_of_report": period,
            "document_type": doc_type,
            "source_url": url,
            "ok": (status == "ok"),
            "parse_status": status,
            "fetched_at": fetched_at,
            "content_type": "text/html",
            "error": None
        }

        # Set error message for non-ok cases
        if status == "blocked":
            page_record["error"] = blocked_reason or "bot_protection_or_interstitial"
        elif status == "empty":
            page_record["error"] = "empty_html"
        elif status == "error":
            page_record["error"] = fetched.get("error") or "fetch_error"

        write_jsonl(pages_path, page_record)

        # Only proceed to fact extraction if the page is OK
        if status != "ok":
            pages_failed += 1
            time.sleep(args.delayMs / 1000.0)
            continue

        pages_ok += 1

        # 2) Extract facts using new parse_facts.py
        try:
            parsed = run_python("python/parse_facts.py", {"url": url, "html": fetched["html"]})
            facts = parsed.get("facts") or []
        except Exception as e:
            facts = [{
                "fact_type": "error",
                "field": "parse_facts",
                "value": str(e),
                "value_type": "string",
                "unit": None,
                "context": None,
                "evidence": {"method": "python_error", "selector_or_pattern": "", "text_snippet": ""}
            }]

        for fact in facts:
            write_jsonl(facts_path, {
                "run_id": run_id,
                "company_id": company_id,
                "company_name": company_name,
                "period_of_report": period,
                "document_type": doc_type,
                "source_url": url,
                "source_type": "html",
                **fact
            })
            facts_emitted += 1

        time.sleep(args.delayMs / 1000.0)

    summary = {
        "record_type": "run_summary",
        "run_id": run_id,
        "input_rows": len(rows),
        "urls_total": len(rows),
        "pages_ok": pages_ok,
        "pages_failed": pages_failed,
        "facts_emitted": facts_emitted,
        "started_at": started_at,
        "finished_at": utc_now_iso()
    }
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Done. Wrote {pages_path}, {facts_path}, {summary_path}")

if __name__ == "__main__":
    main()