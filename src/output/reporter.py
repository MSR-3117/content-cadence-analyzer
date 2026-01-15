"""
Report generation for the Content Cadence Entropy Analyzer.

Produces structured JSON outputs with:
- Raw metric values
- Clear descriptions
- Sample size warnings
- No recommendations or judgments
"""

import json
from datetime import datetime, timezone
from dataclasses import asdict
from typing import Optional, Any

from models.types import AnalysisReport, PostTimestamp, Platform, MetricResult, TrendPoint
from core.metrics import calculate_all_metrics
from core.trends import analyze_trends
from core.normalizer import get_date_range


def generate_report(
    posts: list[PostTimestamp],
    account_id: Optional[str] = None,
    platform: Optional[Platform] = None,
    window_days: int = 30,
    step_days: int = 7
) -> AnalysisReport:
    """
    Generate a complete analysis report for a set of posts.
    
    Args:
        posts: List of validated PostTimestamp objects
        account_id: Optional account identifier for the report
        platform: Optional platform filter applied
        window_days: Window size for trend analysis
        step_days: Step size for trend analysis
    
    Returns:
        AnalysisReport with all metrics and trends
    """
    # Calculate core metrics
    metrics = calculate_all_metrics(posts)
    
    # Calculate trends
    trend_analysis = analyze_trends(posts, window_days, step_days)
    
    # Get date range
    date_start, date_end = get_date_range(posts)
    
    # Collect warnings
    warnings = []
    for metric in metrics.values():
        if metric.warning:
            warnings.append(f"{metric.name}: {metric.warning}")
    
    if len(posts) == 0:
        warnings.append("No posts to analyze")
    
    return AnalysisReport(
        account_id=account_id,
        platform=platform,
        analysis_timestamp=datetime.now(timezone.utc),
        total_posts=len(posts),
        date_range_start=date_start,
        date_range_end=date_end,
        hour_entropy=metrics["hour_entropy"],
        day_entropy=metrics["day_entropy"],
        interval_variance=metrics["interval_variance"],
        repetition_density=metrics["repetition_density"],
        entropy_trend=trend_analysis["hour_entropy_trend"],
        variance_trend=trend_analysis["variance_trend"],
        warnings=warnings
    )


def report_to_dict(report: AnalysisReport) -> dict[str, Any]:
    """
    Convert an AnalysisReport to a JSON-serializable dictionary.
    
    Args:
        report: AnalysisReport object
    
    Returns:
        Dictionary suitable for JSON serialization
    """
    def serialize_datetime(dt: Optional[datetime]) -> Optional[str]:
        return dt.isoformat() if dt else None
    
    def serialize_metric(metric: MetricResult) -> dict:
        return {
            "name": metric.name,
            "value": metric.value,
            "unit": metric.unit,
            "description": metric.description,
            "sample_size": metric.sample_size,
            "suppressed": metric.suppressed,
            "warning": metric.warning
        }
    
    def serialize_trend_point(point: TrendPoint) -> dict:
        return {
            "window_start": serialize_datetime(point.window_start),
            "window_end": serialize_datetime(point.window_end),
            "value": point.value,
            "sample_size": point.sample_size
        }
    
    return {
        "metadata": {
            "account_id": report.account_id,
            "platform": report.platform.value if report.platform else None,
            "analysis_timestamp": serialize_datetime(report.analysis_timestamp),
            "total_posts": report.total_posts,
            "date_range": {
                "start": serialize_datetime(report.date_range_start),
                "end": serialize_datetime(report.date_range_end)
            }
        },
        "metrics": {
            "hour_entropy": serialize_metric(report.hour_entropy),
            "day_entropy": serialize_metric(report.day_entropy),
            "interval_variance": serialize_metric(report.interval_variance),
            "repetition_density": serialize_metric(report.repetition_density)
        },
        "trends": {
            "entropy": [serialize_trend_point(p) for p in report.entropy_trend],
            "variance": [serialize_trend_point(p) for p in report.variance_trend]
        },
        "warnings": report.warnings
    }


def report_to_json(report: AnalysisReport, indent: int = 2) -> str:
    """
    Convert an AnalysisReport to a JSON string.
    
    Args:
        report: AnalysisReport object
        indent: JSON indentation level
    
    Returns:
        JSON string representation
    """
    return json.dumps(report_to_dict(report), indent=indent)


def print_summary(report: AnalysisReport) -> str:
    """
    Generate a human-readable summary of the report.
    
    This is a neutral summary with no recommendations.
    
    Args:
        report: AnalysisReport object
    
    Returns:
        Multi-line string summary
    """
    lines = [
        "=" * 60,
        "CONTENT CADENCE ENTROPY ANALYSIS",
        "=" * 60,
        "",
        "METADATA",
        "-" * 40,
        f"  Total posts analyzed: {report.total_posts}",
    ]
    
    if report.account_id:
        lines.append(f"  Account: {report.account_id}")
    if report.platform:
        lines.append(f"  Platform: {report.platform.value}")
    if report.date_range_start and report.date_range_end:
        lines.append(f"  Date range: {report.date_range_start.date()} to {report.date_range_end.date()}")
    
    lines.extend([
        "",
        "CORE METRICS",
        "-" * 40,
    ])
    
    for metric in [report.hour_entropy, report.day_entropy, 
                   report.interval_variance, report.repetition_density]:
        if metric.suppressed:
            lines.append(f"  {metric.name}: SUPPRESSED ({metric.warning})")
        else:
            lines.append(f"  {metric.name}: {metric.value:.4f} {metric.unit}")
    
    if report.warnings:
        lines.extend([
            "",
            "WARNINGS",
            "-" * 40,
        ])
        for warning in report.warnings:
            lines.append(f"  • {warning}")
    
    lines.extend([
        "",
        "=" * 60,
        "Note: These metrics are descriptive observations only.",
        "No recommendations or quality judgments are implied.",
        "=" * 60,
    ])
    
    return "\n".join(lines)
