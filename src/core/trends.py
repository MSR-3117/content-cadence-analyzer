"""
Rolling-window trend analysis for the Content Cadence Entropy Analyzer.

Implements Phase 2 deliverables:
- Rolling-window entropy calculations
- Variance trend tracking over time
- Cadence shift identification
"""

from datetime import datetime, timedelta
from typing import Optional

from models.types import PostTimestamp, TrendPoint, MetricResult
from core.metrics import calculate_shannon_entropy, MIN_SAMPLE_ENTROPY
from core.normalizer import (
    build_hour_distribution,
    build_day_distribution,
    calculate_intervals,
)


# Default window configuration
DEFAULT_WINDOW_DAYS = 30
DEFAULT_STEP_DAYS = 7
MIN_POSTS_PER_WINDOW = 5
WARN_POSTS_PER_WINDOW = 10


def calculate_rolling_entropy_trend(
    posts: list[PostTimestamp],
    window_days: int = DEFAULT_WINDOW_DAYS,
    step_days: int = DEFAULT_STEP_DAYS,
    metric_type: str = "hour"
) -> list[TrendPoint]:
    """
    Calculate entropy over sliding time windows.
    
    Args:
        posts: List of validated PostTimestamp objects
        window_days: Size of each window in days
        step_days: Step size between windows in days
        metric_type: "hour" or "day" for respective entropy
    
    Returns:
        List of TrendPoint objects representing entropy over time
    """
    if len(posts) < MIN_POSTS_PER_WINDOW:
        return []
    
    # Sort posts chronologically
    sorted_posts = sorted(posts, key=lambda p: p.timestamp)
    
    # Determine date range
    start_date = sorted_posts[0].timestamp
    end_date = sorted_posts[-1].timestamp
    
    # Generate windows
    trend_points: list[TrendPoint] = []
    window_start = start_date
    
    while window_start + timedelta(days=window_days) <= end_date + timedelta(days=step_days):
        window_end = window_start + timedelta(days=window_days)
        
        # Filter posts in window
        window_posts = [
            p for p in sorted_posts
            if window_start <= p.timestamp < window_end
        ]
        
        if len(window_posts) >= MIN_POSTS_PER_WINDOW:
            # Calculate entropy for this window
            if metric_type == "hour":
                dist = build_hour_distribution(window_posts)
            else:
                dist = build_day_distribution(window_posts)
            
            entropy = calculate_shannon_entropy(dist.counts, dist.total)
            
            if entropy is not None:
                trend_points.append(TrendPoint(
                    window_start=window_start,
                    window_end=window_end,
                    value=entropy,
                    sample_size=len(window_posts)
                ))
        
        window_start += timedelta(days=step_days)
    
    return trend_points


def calculate_rolling_variance_trend(
    posts: list[PostTimestamp],
    window_days: int = DEFAULT_WINDOW_DAYS,
    step_days: int = DEFAULT_STEP_DAYS
) -> list[TrendPoint]:
    """
    Calculate interval variance over sliding time windows.
    
    Args:
        posts: List of validated PostTimestamp objects
        window_days: Size of each window in days
        step_days: Step size between windows in days
    
    Returns:
        List of TrendPoint objects representing variance over time
    """
    if len(posts) < MIN_POSTS_PER_WINDOW:
        return []
    
    # Sort posts chronologically
    sorted_posts = sorted(posts, key=lambda p: p.timestamp)
    
    # Determine date range
    start_date = sorted_posts[0].timestamp
    end_date = sorted_posts[-1].timestamp
    
    # Generate windows
    trend_points: list[TrendPoint] = []
    window_start = start_date
    
    while window_start + timedelta(days=window_days) <= end_date + timedelta(days=step_days):
        window_end = window_start + timedelta(days=window_days)
        
        # Filter posts in window
        window_posts = [
            p for p in sorted_posts
            if window_start <= p.timestamp < window_end
        ]
        
        # Need at least 3 posts for meaningful variance
        if len(window_posts) >= 3:
            stats = calculate_intervals(window_posts)
            
            if stats.variance_hours_squared is not None:
                trend_points.append(TrendPoint(
                    window_start=window_start,
                    window_end=window_end,
                    value=stats.variance_hours_squared,
                    sample_size=len(window_posts)
                ))
        
        window_start += timedelta(days=step_days)
    
    return trend_points


def detect_cadence_shifts(
    trend_points: list[TrendPoint],
    threshold_ratio: float = 0.5
) -> list[dict]:
    """
    Identify significant changes in trend values.
    
    A shift is detected when the value changes by more than threshold_ratio
    between consecutive windows.
    
    This is a descriptive identification only - no judgment on whether
    the shift is positive or negative.
    
    Args:
        trend_points: List of TrendPoint objects
        threshold_ratio: Minimum relative change to flag as shift (0.5 = 50%)
    
    Returns:
        List of shift descriptions with timing and magnitude
    """
    if len(trend_points) < 2:
        return []
    
    shifts = []
    
    for i in range(1, len(trend_points)):
        prev = trend_points[i - 1]
        curr = trend_points[i]
        
        if prev.value == 0:
            continue
        
        relative_change = abs(curr.value - prev.value) / prev.value
        
        if relative_change >= threshold_ratio:
            shifts.append({
                "from_window_end": prev.window_end.isoformat(),
                "to_window_start": curr.window_start.isoformat(),
                "previous_value": prev.value,
                "current_value": curr.value,
                "relative_change": relative_change,
                "direction": "increase" if curr.value > prev.value else "decrease"
            })
    
    return shifts


def analyze_trends(
    posts: list[PostTimestamp],
    window_days: int = DEFAULT_WINDOW_DAYS,
    step_days: int = DEFAULT_STEP_DAYS
) -> dict:
    """
    Perform complete trend analysis on a set of posts.
    
    Args:
        posts: List of validated PostTimestamp objects
        window_days: Size of each window in days
        step_days: Step size between windows in days
    
    Returns:
        Dictionary containing all trend analysis results
    """
    hour_entropy_trend = calculate_rolling_entropy_trend(
        posts, window_days, step_days, "hour"
    )
    
    day_entropy_trend = calculate_rolling_entropy_trend(
        posts, window_days, step_days, "day"
    )
    
    variance_trend = calculate_rolling_variance_trend(
        posts, window_days, step_days
    )
    
    return {
        "hour_entropy_trend": hour_entropy_trend,
        "day_entropy_trend": day_entropy_trend,
        "variance_trend": variance_trend,
        "hour_entropy_shifts": detect_cadence_shifts(hour_entropy_trend),
        "day_entropy_shifts": detect_cadence_shifts(day_entropy_trend),
        "variance_shifts": detect_cadence_shifts(variance_trend),
        "window_config": {
            "window_days": window_days,
            "step_days": step_days
        }
    }
