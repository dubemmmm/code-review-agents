import asyncio
import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from agents import Runner

from agents.static_analyzer import static_analyzer_agent
from agents.security_auditor import security_auditor_agent
from agents.performance_reviewer import performance_reviewer_agent
from agents.doc_checker import doc_checker_agent
from agents.aggregator import aggregator_agent
from models.schemas import (
    StaticAnalysisReport,
    SecurityReport,
    PerformanceReport,
    DocumentationReport,
    AggregatedReport,
)

load_dotenv()

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "output", "reports")


# ─── Prompt Builders ──────────────────────────────────────────────────────────

def build_reviewer_prompt(code_input: str, is_path: bool) -> str:
    if is_path:
        return (
            f"Please review the code at this path: {code_input}\n"
            "Use the read_file or read_directory tool to load the code, then perform your review."
        )
    return (
        "Please review the following code:\n\n"
        f"```\n{code_input}\n```\n\n"
        "Perform your full review based on what you see above."
    )


def build_aggregator_prompt(
    static: StaticAnalysisReport,
    security: SecurityReport,
    performance: PerformanceReport,
    docs: DocumentationReport,
) -> str:
    return f"""
Please synthesize the following four code review reports into one unified report.

=== STATIC ANALYSIS REPORT ===
Language: {static.language_detected}
Quality: {static.overall_quality}
Summary: {static.summary}
Issues:
{json.dumps([i.model_dump() for i in static.issues], indent=2)}

=== SECURITY AUDIT REPORT ===
Risk Level: {security.risk_level}
Summary: {security.summary}
Issues:
{json.dumps([i.model_dump() for i in security.issues], indent=2)}

=== PERFORMANCE REVIEW REPORT ===
Efficiency: {performance.efficiency_rating}
Summary: {performance.summary}
Issues:
{json.dumps([i.model_dump() for i in performance.issues], indent=2)}

=== DOCUMENTATION REVIEW REPORT ===
Coverage: {docs.coverage_rating}
Summary: {docs.summary}
Issues:
{json.dumps([i.model_dump() for i in docs.issues], indent=2)}

Synthesize all findings into a single prioritized report.
"""


# ─── Terminal Output ───────────────────────────────────────────────────────────

def print_section(title: str):
    width = 60
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}")


def print_individual_report(label: str, summary: str, rating_label: str, rating: str, issues):
    print_section(f"{label}")
    print(f"  {rating_label}: {rating.upper()}")
    print(f"  Summary: {summary}")
    if issues:
        print(f"\n  Issues found ({len(issues)}):")
        for issue in issues:
            print(f"\n    [{issue.severity.upper()}] {issue.category}")
            print(f"    Location : {issue.line_reference}")
            print(f"    Problem  : {issue.description}")
            print(f"    Fix      : {issue.suggestion}")
    else:
        print("\n  No issues found.")


def print_final_report(report: AggregatedReport, target: str):
    print_section("FINAL AGGREGATED REPORT")
    print(f"  Target  : {target}")
    print(f"  Score   : {report.overall_score}/100")
    print(f"  Verdict : {report.overall_verdict.upper()}")
    print(f"\n  Executive Summary:\n  {report.executive_summary}")

    if report.top_3_actions:
        print(f"\n  Top 3 Actions to Take First:")
        for i, action in enumerate(report.top_3_actions, 1):
            print(f"    {i}. {action}")

    def print_issue_group(label, items):
        if items:
            print(f"\n  {label} Issues:")
            for item in items:
                print(f"    - {item}")

    print_issue_group("CRITICAL", report.critical_issues)
    print_issue_group("HIGH", report.high_issues)
    print_issue_group("MEDIUM", report.medium_issues)
    print_issue_group("LOW", report.low_issues)


# ─── Markdown Report ──────────────────────────────────────────────────────────

def save_markdown_report(
    target: str,
    static: StaticAnalysisReport,
    security: SecurityReport,
    performance: PerformanceReport,
    docs: DocumentationReport,
    final: AggregatedReport,
) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = target.replace("/", "_").replace("\\", "_").replace(".", "_")
    filename = f"review_{safe_name}_{timestamp}.md"
    filepath = os.path.join(REPORTS_DIR, filename)

    def issues_table(issues) -> str:
        if not issues:
            return "_No issues found._\n"
        rows = ["| Severity | Category | Location | Description | Suggestion |",
                "|----------|----------|----------|-------------|------------|"]
        for i in issues:
            rows.append(
                f"| {i.severity} | {i.category} | {i.line_reference} | "
                f"{i.description} | {i.suggestion} |"
            )
        return "\n".join(rows) + "\n"

    lines = [
        f"# Code Review Report",
        f"",
        f"**Target:** `{target}`  ",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Overall Score:** {final.overall_score}/100  ",
        f"**Verdict:** {final.overall_verdict.upper()}",
        f"",
        f"---",
        f"",
        f"## Executive Summary",
        f"",
        f"{final.executive_summary}",
        f"",
        f"---",
        f"",
        f"## Top 3 Priority Actions",
        f"",
    ]
    for i, action in enumerate(final.top_3_actions, 1):
        lines.append(f"{i}. {action}")

    def severity_section(label, items):
        section = [f"", f"### {label}", f""]
        if items:
            for item in items:
                section.append(f"- {item}")
        else:
            section.append("_None_")
        return section

    lines += ["", "---", "", "## Issues by Severity", ""]
    lines += severity_section("Critical", final.critical_issues)
    lines += severity_section("High", final.high_issues)
    lines += severity_section("Medium", final.medium_issues)
    lines += severity_section("Low", final.low_issues)

    lines += [
        "",
        "---",
        "",
        "## Detailed Reports",
        "",
        f"### 1. Static Analysis",
        f"**Language:** {static.language_detected}  ",
        f"**Quality:** {static.overall_quality}  ",
        f"**Summary:** {static.summary}",
        "",
        issues_table(static.issues),
        "",
        f"### 2. Security Audit",
        f"**Risk Level:** {security.risk_level}  ",
        f"**Summary:** {security.summary}",
        "",
        issues_table(security.issues),
        "",
        f"### 3. Performance Review",
        f"**Efficiency:** {performance.efficiency_rating}  ",
        f"**Summary:** {performance.summary}",
        "",
        issues_table(performance.issues),
        "",
        f"### 4. Documentation Review",
        f"**Coverage:** {docs.coverage_rating}  ",
        f"**Summary:** {docs.summary}",
        "",
        issues_table(docs.issues),
    ]

    os.makedirs(REPORTS_DIR, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return filepath


# ─── Main Pipeline ────────────────────────────────────────────────────────────

async def run_review(code_input: str, is_path: bool):
    target_label = code_input if is_path else "pasted code"
    print(f"\nStarting code review for: {target_label}")
    print("Running all 4 reviewers in parallel...\n")

    prompt = build_reviewer_prompt(code_input, is_path)

    # Run all 4 reviewers concurrently
    static_task = Runner.run(static_analyzer_agent, prompt)
    security_task = Runner.run(security_auditor_agent, prompt)
    performance_task = Runner.run(performance_reviewer_agent, prompt)
    docs_task = Runner.run(doc_checker_agent, prompt)

    static_result, security_result, performance_result, docs_result = await asyncio.gather(
        static_task, security_task, performance_task, docs_task
    )

    static: StaticAnalysisReport = static_result.final_output
    security: SecurityReport = security_result.final_output
    performance: PerformanceReport = performance_result.final_output
    docs: DocumentationReport = docs_result.final_output

    # Print individual reports
    print_individual_report(
        "STATIC ANALYSIS", static.summary,
        "Quality", static.overall_quality, static.issues
    )
    print_individual_report(
        "SECURITY AUDIT", security.summary,
        "Risk Level", security.risk_level, security.issues
    )
    print_individual_report(
        "PERFORMANCE REVIEW", performance.summary,
        "Efficiency", performance.efficiency_rating, performance.issues
    )
    print_individual_report(
        "DOCUMENTATION REVIEW", docs.summary,
        "Coverage", docs.coverage_rating, docs.issues
    )

    # Run aggregator
    print_section("AGGREGATING RESULTS...")
    aggregator_prompt = build_aggregator_prompt(static, security, performance, docs)
    agg_result = await Runner.run(aggregator_agent, aggregator_prompt)
    final: AggregatedReport = agg_result.final_output

    # Print and save final report
    print_final_report(final, target_label)
    report_path = save_markdown_report(target_label, static, security, performance, docs, final)
    print(f"\n  Markdown report saved to:\n  {report_path}\n")


# ─── Entry Point ──────────────────────────────────────────────────────────────

def main():
    print("\n=== Autonomous Code Review System ===")
    print("Options:")
    print("  1. Review a file or directory path")
    print("  2. Paste code directly")
    choice = input("\nEnter choice (1 or 2): ").strip()

    if choice == "1":
        path = input("Enter file or directory path: ").strip()
        if not path:
            print("No path provided. Exiting.")
            sys.exit(1)
        asyncio.run(run_review(path, is_path=True))

    elif choice == "2":
        print("Paste your code below. When done, type END on a new line and press Enter:")
        lines = []
        while True:
            line = input()
            if line.strip() == "END":
                break
            lines.append(line)
        code = "\n".join(lines)
        if not code.strip():
            print("No code provided. Exiting.")
            sys.exit(1)
        asyncio.run(run_review(code, is_path=False))

    else:
        print("Invalid choice. Exiting.")
        sys.exit(1)


if __name__ == "__main__":
    main()
