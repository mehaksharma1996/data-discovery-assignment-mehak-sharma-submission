# SecLink Data Discovery Pipeline Submission

## Author

- **Name:** Mehak Sharma
- **Email:** mehaksharma091996@gmail.com

---

## Table of Contents
- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Running the Pipeline](#running-the-pipeline)
- [Output Files](#output-files)
- [Data Selection Strategy](#data-selection-strategy)
- [Design Decisions](#design-decisions)
- [Limitations](#limitations)

---

## Overview

This project implements a repeatable data ingestion pipeline that extracts explicitly stated, high-signal information from public investor relations web pages and normalizes it into a structured format suitable for analytics and downstream product use.

The pipeline ingests a CSV file containing company names and URLs, fetches each page using Selenium, extracts meaningful structured content (headings, financial tables, and official PDF artifacts), and writes machine-readable JSONL outputs.

### Working

- Extract only explicitly stated information (no inference or enrichment)
- Prioritize high-signal content like pdf lines, headings, etc
- Preserve provenance for every extracted fact
- Gracefully handles blocked or failed pages

---

## Architecture

The system uses a thin Node.js wrapper and a Python-based processing engine.

### Execution Flow

1. Read input CSV (`data/companies.csv`)
2. Fetch page HTML using Selenium (`python/extract.py`)
3. Extract structured facts from HTML (`python/parse_facts.py`)
4. Write normalized outputs via `python/pipeline.py`
5. Generate run summary statistics

Node.js is used only as a command-line entrypoint to match the assignment requirements. All data logic is implemented in Python.

---

## Project Structure

```
data-discovery-assignment/
├── data/
│   └── companies.csv                          # Input CSV with company URLs
├── out/
│   ├── pages.jsonl                            # Processed page metadata
│   ├── facts.jsonl                            # Extracted facts
│   └── run_summary.json                       # Execution statistics
├── python/
│   ├── extract.py                             # Web extraction logic
│   ├── parse_facts.py                         # Fact parsing and normalization
│   └── pipeline.py                            # Main pipeline orchestration
├── src/
│   └── pipeline.ts                            # TypeScript CLI wrapper
├── package.json                               # NPM dependencies
├── PROJECT_README.md                          # This file
└── README.md                                  # Assignment brief
```

---

## Installation

### Step 1: Install Node.js Dependencies

```bash
npm install
```

### Step 2: Create and Activate Python Virtual Environment

**On Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**On macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r python/requirements.txt
```

---

## Running the Pipeline

### Basic Execution

```bash
npm run pipeline -- --input data/companies.csv --out out
```

### With Options

```bash
npm run pipeline -- --input data/companies.csv --out out --delayMs 750
```

### Available Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--input` | Path to input CSV file | `data/companies.csv` |
| `--out` | Output directory for results | `out` |
| `--delayMs` | Delay between requests (ms) | `750` |
| `--concurrency` | Reserved for future concurrency expansion | — |

---

## Output Files

### `pages.jsonl`

One record per processed URL.

**Fields:**
- Company metadata from CSV
- `source_url` — The fetched URL
- `ok` — Boolean success indicator
- `parse_status` — One of: `ok`, `blocked`, `empty`, `error`
- `fetched_at` — ISO timestamp
- `error` — Error message (if applicable)

**Note:** Bot-protection or interstitial pages are detected and labeled as `blocked` and are excluded from fact extraction.

### `facts.jsonl`

One record per extracted fact.

**Fields:**
- Company metadata
- `source_url` — Source of the fact
- `fact_type` — One of: `metadata`, `heading`, `link`, `table_row`
- `field` — Fact field/property name
- `value` — Extracted value or structured cells array
- `value_type` — Data type of the value
- `evidence` — Object containing:
  - `extraction_method` — How the fact was extracted
  - `selector_or_pattern` — CSS selector or regex pattern
  - `text_snippet` — Original text excerpt

This structure allows direct loading into a database or analytics platform.

### `run_summary.json`

**Contains:**
- `total_urls_processed` — Total number of URLs
- `successful_fetches` — Count of successfully fetched pages
- `failed_fetches` — Count of failed or blocked pages
- `total_facts_emitted` — Count of extracted facts
- `start_timestamp` — ISO timestamp of execution start
- `end_timestamp` — ISO timestamp of execution end

---

## Data Selection Strategy

The pipeline intentionally focuses on high-signal content likely to power analytics or product features.

### Included Content
- Document titles
- H1 and H2 headings from main content
- Official PDF artifacts (earnings releases, fact sheets, transcripts)
- Structured financial table rows

### Excluded Content
- Navigation menus
- Social media links
- Cookie/privacy notice links
- Bot-protection interstitial content

**Important:** Only explicitly stated information is captured. No derived metrics or inferred values are generated.

---

## Design Decisions

- **JSONL Format:** Streaming-friendly ingestion and line-by-line processing
- **Facts-Style Schema:** Flexible, extensible structure for various fact types
- **Explicit Provenance:** Every extracted value includes source and extraction method
- **Structured Table Rows:** Stored as arrays for direct database loading
- **Transparent Failure Handling:** Blocked pages and errors are clearly labeled
- **Configurable Request Delay:** Ensures responsible fetching behavior

---

## Limitations

- Some investor sites deploy sophisticated bot protection and may block requests
- PDF document links are captured but content is not parsed
- Selenium is instantiated per page (no connection pooling)
- Table detection uses heuristic-based methods and may miss edge cases
- Large documents may trigger timeouts
- Complex JavaScript-rendered content may not be fully captured

---