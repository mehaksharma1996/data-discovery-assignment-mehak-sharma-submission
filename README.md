### SecLink Case Study: Data Discovery
**Background:** You are given a CSV file containing public companies and one or more URLs associated with each company. These URLs point to public web pages that may contain a mix of text, tables, documents, and other structured or semi-structured elements. Assume that this data will eventually power analytics and product features in a production data platform.

**Objective:** Build a repeatable data ingestion pipeline that extracts high-signal, explicitly stated information from public web pages and normalizes it into a structured, queryable format.

**Task:** Your pipeline should:
-   Ingest the provided CSV file
-   Fetch associated public web pages responsibly
-   Process page content (HTML required; PDF support optional/bonus)
-   Normalize extracted data into aconsistent structure suitable for analytics
-   Produce outputs ready for loadinginto a database

You are not expected to extract any specificpredefined fields. Part of the exercise is deciding:
-   What data is worth extracting
-   How to structure it in a reusable,scalable way

**Time Expectation:** This exercise is intended to take approximately 4-6 hours.

**Notes:**
-   Do not infer or enrich data beyond what is explicitly present on the source pages used.
-   Feel free to supplement the provided URLs with other public or company websites. They are provided as a starting point. However, if going outside the scope of the provided data, treat any additional sources consistently with the provided URLs.

**Outputs:** Produce machine-readable outputs such as CSV, JSON, or similar formats. These should reflect a structured dataset rather than raw scraped content. Your outputs should make it easy to understand:
-   Where each piece of data came from
-   How values were parsed or normalized
-   Where data was missing, ambiguous, or failed to parse

A flexible “facts-style” schema is encouraged.

**Deliverables:** Please submit:
-   Source code
-   A short README explaining:
    -   How to run the pipeline
    -   Design decisions and tradeoffs
    -   What data you chose to extract andwhy
    -   Known limitations and potential improvements
-   Example output files generated from a run

### Getting Started
**Setup:**
npm install

python3 -m venv .venv
source .venv/bin/activate
pip install -r python/requirements.txt

**Run:**
npm run pipeline -- --input data/companies.csv --out out

**Output:**
Writes machine-readable outputs to `out/` (JSONL plus a run summary).

**Submit:**
Source code (and any instructions needed to run it).

### Submission
- Leave the following information in the [Notes](#notes) sections below:
    -   Your name
    -   Your email
    -   Any message you want us to consider regarding this project.
- Zip the project folder and send your submissions
    -   To: kierank@seclink.com
    -   CC: recruiting@seclink.com

### Notes
- Name: Mehak Sharma
- Email: mehaksharma091996@gmail.com
- Message: For the solution readme, please read check my [submission document](PROJECT_README.md)!
