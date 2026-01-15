"""
Report generator for structured JSON output.

Produces machine-readable reports with:
- Metric values and descriptions
- Sample size warnings
- Trend data

All outputs are descriptive. No recommendations or judgments.
"""

import json
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Optional, Any

from .metrics.entropy import hour_entropy, day_entropy, MAX_HOUR_ENTROPY, MAX_DAY_ENTROPY
from .metrics.variance import interval_statistics, IntervalStats
from .metrics.repetition import repetition_statistics, RepetitionStats
from .metrics.trends import rolling_entropy, rolling_variance, TrendPoint


# Sample size thresholds
HOUR_ENTROPY_MIN = 10
HOUR_ENTROPY_WARN = 30
DAY_ENTROPY_MIN = 7
DAY_ENTROPY_WARN = 21
INTERVAL_VARIANCE_MIN = 3
INTERVAL_VARIANCE_WARN = 10
REPETITION_MIN = 10
REPETITION_WARN = 30


def generate_report(
    timestamps: list[datetime],
    platform: Optional[str] = None,
    account_id: Optional[str] = None,
    window_size: int = 30
) -> dict:
    """
    Generate a complete analysis report.
    
    Args:
        timestamps: List of validated datetime objects (UTC)
        platform: Optional platform identifier
        account_id: Optional account identifier
        window_size: Size of rolling window for trend analysis
    
    Returns:
        Structured dictionary suitable for JSON serialization
    """
    n = len(timestamps)
    warnings: list[str] = []
    
    # Date range
    if n > 0:
        sorted_ts = sorted(timestamps)
        date_start = sorted_ts[0]
        date_end = sorted_ts[-1]
    else:
        date_start = None
        date_end = None
    
    # Build report structure
    report = {
        "metadata": {
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
            "platform": platform,
            "account_id": account_id,
            "post_count": n,
            "date_range": {
                "start": date_start.isoformat() if date_start else None,
                "end": date_end.isoformat() if date_end else None
            }
        },
        "metrics": {},
        "trends": {},
        "warnings": warnings
    }
    
    # Hour entropy
    h_entropy = hour_entropy(timestamps)
    report["metrics"]["hour_entropy"] = _build_metric(
        value=h_entropy,
        max_possible=MAX_HOUR_ENTROPY,
        sample_size=n,
        min_threshold=HOUR_ENTROPY_MIN,
        warn_threshold=HOUR_ENTROPY_WARN,
        description="Shannon entropy of hour-of-day distribution. "
                    "Higher values indicate posts are spread across more hours; "
                    "lower values indicate concentration in fewer hours.",
        warnings=warnings,
        metric_name="hour_entropy"
    )
    
    # Day entropy
    d_entropy = day_entropy(timestamps)
    report["metrics"]["day_entropy"] = _build_metric(
        value=d_entropy,
        max_possible=MAX_DAY_ENTROPY,
        sample_size=n,
        min_threshold=DAY_ENTROPY_MIN,
        warn_threshold=DAY_ENTROPY_WARN,
        description="Shannon entropy of day-of-week distribution. "
                    "Higher values indicate posts are spread across more days; "
                    "lower values indicate concentration on fewer days.",
        warnings=warnings,
        metric_name="day_entropy"
    )
    
    # Interval variance
    interval_stats = interval_statistics(timestamps)
    report["metrics"]["interval_variance"] = _build_interval_metric(
        stats=interval_stats,
        sample_size=n,
        min_threshold=INTERVAL_VARIANCE_MIN,
        warn_threshold=INTERVAL_VARIANCE_WARN,
        warnings=warnings
    )
    
    # Repetition density
    rep_stats = repetition_statistics(timestamps)
    report["metrics"]["repetition_density"] = _build_repetition_metric(
        stats=rep_stats,
        min_threshold=REPETITION_MIN,
        warn_threshold=REPETITION_WARN,
        warnings=warnings
    )
    
    # Trend analysis
    if n >= window_size:
        entropy_trend = rolling_entropy(timestamps, window_size=window_size, step=1)
        report["trends"]["rolling_hour_entropy"] = [
            _format_trend_point(p) for p in entropy_trend
        ]
        
        variance_trend = rolling_variance(timestamps, window_size=window_size, step=1)
        report["trends"]["rolling_interval_variance"] = [
            _format_trend_point(p) for p in variance_trend
        ]
    else:
        report["trends"]["rolling_hour_entropy"] = []
        report["trends"]["rolling_interval_variance"] = []
        if n > 0:
            warnings.append(
                f"Trend analysis requires at least {window_size} posts; "
                f"only {n} provided."
            )
    
    return report


def _build_metric(
    value: Optional[float],
    max_possible: float,
    sample_size: int,
    min_threshold: int,
    warn_threshold: int,
    description: str,
    warnings: list[str],
    metric_name: str
) -> dict:
    """Build a metric entry with sample size handling."""
    suppressed = sample_size < min_threshold
    sample_sufficient = sample_size >= warn_threshold
    
    result = {
        "value": round(value, 4) if value is not None else None,
        "max_possible": round(max_possible, 4),
        "description": description,
        "sample_size": sample_size,
        "suppressed": suppressed,
        "sample_sufficient": sample_sufficient
    }
    
    if suppressed:
        result["value"] = None
        warnings.append(
            f"{metric_name}: Suppressed due to insufficient data "
            f"(minimum: {min_threshold} posts, provided: {sample_size})."
        )
    elif not sample_sufficient:
        warnings.append(
            f"{metric_name}: Calculated from {sample_size} posts; "
            f"consider {warn_threshold}+ for stable estimates."
        )
    
    return result


def _build_interval_metric(
    stats: IntervalStats,
    sample_size: int,
    min_threshold: int,
    warn_threshold: int,
    warnings: list[str]
) -> dict:
    """Build interval variance metric entry."""
    suppressed = stats.count < min_threshold - 1  # Need n-1 intervals
    sample_sufficient = stats.count >= warn_threshold - 1
    
    result = {
        "variance_hours_squared": (
            round(stats.variance_hours_squared, 4)
            if stats.variance_hours_squared is not None else None
        ),
        "std_dev_hours": (
            round(stats.std_dev_hours, 2)
            if stats.std_dev_hours is not None else None
        ),
        "mean_hours": (
            round(stats.mean_hours, 2)
            if stats.mean_hours is not None else None
        ),
        "description": "Variance of inter-post intervals. "
                       "Lower values indicate consistent timing; "
                       "higher values indicate variable timing.",
        "interval_count": stats.count,
        "suppressed": suppressed,
        "sample_sufficient": sample_sufficient
    }
    
    if suppressed:
        result["variance_hours_squared"] = None
        result["std_dev_hours"] = None
        warnings.append(
            f"interval_variance: Suppressed due to insufficient data "
            f"(minimum: {min_threshold} posts, provided: {sample_size})."
        )
    elif not sample_sufficient:
        warnings.append(
            f"interval_variance: Calculated from {stats.count} intervals; "
            f"consider {warn_threshold}+ posts for stable estimates."
        )
    
    return result


def _build_repetition_metric(
    stats: RepetitionStats,
    min_threshold: int,
    warn_threshold: int,
    warnings: list[str]
) -> dict:
    """Build repetition density metric entry."""
    suppressed = stats.total_posts < min_threshold
    sample_sufficient = stats.total_posts >= warn_threshold
    
    result = {
        "density": (
            round(stats.density, 4)
            if stats.density is not None else None
        ),
        "collision_rate": (
            round(stats.collision_rate, 4)
            if stats.collision_rate is not None else None
        ),
        "description": "Proportion of posts occurring at repeated (hour:minute) time slots. "
                       "Values near 0 indicate unique times; values near 1 indicate repetition.",
        "total_posts": stats.total_posts,
        "unique_time_slots": stats.unique_time_slots,
        "suppressed": suppressed,
        "sample_sufficient": sample_sufficient
    }
    
    if suppressed:
        result["density"] = None
        result["collision_rate"] = None
        warnings.append(
            f"repetition_density: Suppressed due to insufficient data "
            f"(minimum: {min_threshold} posts, provided: {stats.total_posts})."
        )
    elif not sample_sufficient:
        warnings.append(
            f"repetition_density: Calculated from {stats.total_posts} posts; "
            f"consider {warn_threshold}+ for stable estimates."
        )
    
    return result


def _format_trend_point(point: TrendPoint) -> dict:
    """Format a trend point for JSON output."""
    return {
        "window_start": point.window_start.isoformat(),
        "window_end": point.window_end.isoformat(),
        "value": round(point.value, 4) if point.value is not None else None,
        "sample_size": point.sample_size
    }


def to_json(report: dict, indent: int = 2) -> str:
    """Serialize report to JSON string."""
    return json.dumps(report, indent=indent, default=str)
