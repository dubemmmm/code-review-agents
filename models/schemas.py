from pydantic import BaseModel
from typing import Literal


class Issue(BaseModel):
    severity: Literal["critical", "high", "medium", "low", "info"]
    category: str
    line_reference: str  # e.g. "line 42" or "lines 10-15" or "N/A"
    description: str
    suggestion: str


class StaticAnalysisReport(BaseModel):
    language_detected: str
    overall_quality: Literal["poor", "fair", "good", "excellent"]
    issues: list[Issue]
    summary: str


class SecurityReport(BaseModel):
    risk_level: Literal["critical", "high", "medium", "low", "clean"]
    issues: list[Issue]
    summary: str


class PerformanceReport(BaseModel):
    efficiency_rating: Literal["poor", "fair", "good", "excellent"]
    issues: list[Issue]
    summary: str


class DocumentationReport(BaseModel):
    coverage_rating: Literal["poor", "fair", "good", "excellent"]
    issues: list[Issue]
    summary: str


class AggregatedReport(BaseModel):
    overall_score: int  # 0-100
    overall_verdict: Literal["needs major work", "needs minor work", "good to go", "excellent"]
    critical_issues: list[str]       # top priority fixes
    high_issues: list[str]
    medium_issues: list[str]
    low_issues: list[str]
    top_3_actions: list[str]         # the 3 most important things to fix first
    executive_summary: str
