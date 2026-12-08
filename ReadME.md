# AI Agent Learning Journey — Weeks 1–3 Summary

This repository documents the first three weeks of my 12-week AI Agent Learning Plan: moving from Python fundamentals to calling the Anthropic Claude API, validating structured JSON responses, and building a resilient batch report-comment generator on practice student data.

> **Data & Security Note:** All student records in this repository use fictional practice data (`students.json`). API keys are stored strictly in environment variables (`ANTHROPIC_API_KEY`) and excluded from version control alongside `.venv/`.

---

## Weekly Progression & Mini-Projects

### Week 1: Python Foundations
Built core Python skills needed to load, process, and summarize structured student records without external AI dependencies.
* **Key Topics:** Lists, dictionaries, conditionals (`if / elif / else`), loops, functions (`def`, parameters, return values, scope), file I/O (`with open`), `json.load` / `json.dump`, and cross-platform file paths using `pathlib.Path`.
* **Mini-Project (Student Report Tool):**
  * Loaded practice student records from `students.json` and added new students safely without duplicates (`add_student`).
  * Computed exact metrics in Python (`get_status`, `average`, `top_student`, honor roll count) and generated a formatted `report.txt` summary.

### Week 2: Talking to an AI API
Connected Python scripts to the Anthropic Claude API safely and handled real-world network and input errors.
* **Key Topics:** Defensive error handling (`try / except` for missing files, invalid JSON, HTTP/connection errors, and timeouts), virtual environments (`.venv`), `pip`, HTTP `POST` requests, API key management via environment variables, token usage tracking, and `stop_reason` inspection.
* **Mini-Project (Report Commenter):**
  * Built a reusable `ask_claude(prompt, system=None, max_tokens=...)` helper that returns reply text, input/output token counts, and `stop_reason`.
  * Combined `load_students`, `get_status`, and `ask_claude` to generate one-sentence progress comments for all 25 practice students while ensuring a failed call for one student never crashes the batch.

### Week 3: Conversations and Structured Output
Upgraded from raw HTTP requests to the official `anthropic` Python SDK, enforced strict JSON schemas, and implemented validation and retry logic.
* **Key Topics:** Multi-turn message history management, prompt engineering (role, format rules, few-shot examples, negative constraints), JSON parsing and schema validation (`json.loads`, type/key checks), official `anthropic` library integration, and bounded retry loops.
* **Mini-Project (`week3_day5.py` — Structured Student Comments):**
  * **Separation of Responsibility:** Python computes all exact fields (`grade`, `status` via `get_status`, and `follow_up` flag when `grade < 50`), while Claude generates only a strict JSON object with `name` and a single-sentence `comment`.
  * **Validation & Guardrails:** Verifies valid JSON, exact string keys, matching student full name, presence of the student's first name in the comment, absence of `*` or line breaks, and banned-word filtering.
  * **Controlled Retries & Failure Logging:** Retries once when a reply is missing text or fails validation; does **not** waste retries on hard API/connection failures (`401`, timeouts) or `max_tokens` cutoffs. Writes successful records to `results_day5.json` and failure reasons to `failures.json`.
  * **Verified Failure Testing:** Tested and verified expected behavior across three failure modes—invalid API key (`401` auth error, 25 failed, 0 tokens), `max_tokens=10` (25 cut off, 0 retries, 250 output tokens), and `timeout=0.001` (`APIConnectionError`, 25 failed, 0 tokens).

---

## Project Structure

```text
ai-journey/
├── week 1/          # Python basics, functions, file I/O, and text report mini-project
├── week 2/          # Error handling, requests API calls, and initial report commenter
├── week 3/
│   ├── students.json       # 25 fictional practice student records
│   ├── week3_day5.py       # Validated JSON comment generator with retry & failure logging
│   ├── results_day5.json   # Generated structured student records (5 keys per student)
│   └── failures.json       # Logged errors/cutoffs from failed or test runs
├── notes.md         # Weekly debugging logs, prompt comparisons, and failure test notes
├── requirements.txt # Python dependencies (anthropic, requests)
├── .gitignore       # Excludes .venv/, secrets, and local environment files
└── README.md        # Project overview (Weeks 1–3)
```

---

## Setup & How to Run

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set your Anthropic API key in your environment:**
   ```powershell
   # Windows PowerShell:
   $env:ANTHROPIC_API_KEY="your-api-key-here"
   ```
   ```bash
   # macOS / Linux:
   export ANTHROPIC_API_KEY="your-api-key-here"
   ```

4. **Run the Week 3 Day 5 mini-project:**
   ```bash
   python "week 3/week3_day5.py"
   ```

### Expected Output (`week3_day5.py`)
* Prints first-try successes, retry successes, failed count (summing to 25), total API calls attempted, and total input/output tokens used.
* Saves validated student objects (`name`, `grade`, `status`, `comment`, `follow_up`) to `week 3/results_day5.json` and any failures to `week 3/failures.json`.