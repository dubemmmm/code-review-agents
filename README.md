# Autonomous Multi-Agent Code Reviewer

A CLI tool that runs four specialized AI agents in parallel to review your code across static analysis, security, performance, and documentation — then synthesizes all findings into a single prioritized report with an overall quality score.

## What It Does

Point it at a file, a directory, or paste code directly. Four agents run concurrently, each with a distinct lens, and a fifth aggregator agent merges the results into one actionable report saved as a Markdown file.

```
Input: file path / directory / pasted code
          │
          ├──► StaticAnalyzer      → code quality, style, smells
          ├──► SecurityAuditor     → vulnerabilities, CVEs, OWASP
          ├──► PerformanceReviewer → bottlenecks, complexity, memory
          └──► DocChecker          → docstrings, naming, type hints
                    │
                    └──► ReportAggregator → unified score, verdict, top 3 actions
                                │
                         output/reports/review_*.md
```

## Agents

| Agent | Role | Tools |
|---|---|---|
| `StaticAnalyzer` | Code quality, style violations, anti-patterns, structural issues | `read_file`, `read_directory`, `web_search` |
| `SecurityAuditor` | OWASP Top 10, injection, hardcoded secrets, CVE lookup | `read_file`, `read_directory`, `web_search` |
| `PerformanceReviewer` | Algorithm complexity, N+1 patterns, memory leaks, async misuse | `read_file`, `read_directory`, `web_search` |
| `DocChecker` | Docstrings, type hints, naming, magic numbers, dead code | `read_file`, `read_directory` |
| `ReportAggregator` | Deduplicates and prioritizes findings, produces final score | — |

All four reviewer agents run concurrently via `asyncio.gather`, making the review as fast as a single agent call.

## Output

**Terminal** — each agent prints its findings immediately as it finishes, then the aggregated report prints last.

**Markdown file** saved to `output/reports/review_<target>_<timestamp>.md` containing:
- Overall score (0–100) and verdict
- Executive summary
- Top 3 priority actions
- Issues grouped by severity (critical → low)
- Full detail tables for each of the four reviews

## Project Structure

```
code-reviewer/
├── main.py                  # Entry point, pipeline orchestration, report rendering
├── agents/
│   ├── static_analyzer.py   # Code quality agent
│   ├── security_auditor.py  # Security audit agent
│   ├── performance_reviewer.py
│   ├── doc_checker.py       # Documentation review agent
│   └── aggregator.py        # Report synthesis agent
├── tools/
│   ├── file_reader.py       # read_file / read_directory tools
│   └── brave_search.py      # web_search tool (Brave Search API)
├── models/
│   └── schemas.py           # Pydantic output schemas for structured agent output
├── prompts/
│   └── instructions.py      # System prompts for all five agents
└── output/
    └── reports/             # Generated Markdown reports
```

## Setup

### 1. Install dependencies

```bash
pip install openai-agents pydantic python-dotenv requests
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

```env
OPENAI_API_KEY=your_openai_api_key
BRAVE_API_KEY=your_brave_search_api_key   # for security CVE lookups and performance benchmarks
```

Get a Brave Search API key at [brave.com/search/api](https://brave.com/search/api/).

### 3. Run

```bash
python main.py
```

You will be prompted to either:
- **Option 1** — enter a file or directory path
- **Option 2** — paste code directly (type `END` on a new line when done)

## Supported Languages / File Types

`.py` `.js` `.ts` `.jsx` `.tsx` `.html` `.css` `.json` `.yaml` `.yml`

## Scoring Guide

| Score | Verdict |
|---|---|
| 90–100 | Excellent — production ready |
| 75–89 | Good — minor fixes needed |
| 50–74 | Fair — meaningful work required |
| 25–49 | Poor — significant problems |
| 0–24 | Critical — major rework needed |

## Severity Levels

`critical` → `high` → `medium` → `low` → `info`

The aggregator deduplicates overlapping findings across agents and surfaces only the most impactful version of each issue.
