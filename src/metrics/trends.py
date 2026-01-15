"""
Rolling-window trend analysis for temporal metrics.

Tracks how entropy and variance change over time to detect cadence shifts.
Outputs time series of metric values, not recommendations.

All calculations are deterministic and mathematically explainable.
No value judgments (good/bad/optimal) are made.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from .entropy import hour_entropy, day_entropy
from .variance import interval_variance


@dataclass
class TrendPoint:
    """
    Single point in a rolling-window trend series.
    
    Attributes:
        window_start: Start datetime of this window
        window_end: End datetime of this window
        value: Metric value for this window
        sample_size: Number of posts in this window
    """
    window_start: datetime
    window_end: datetime
    value: Optional[float]
    sample_size: int


def rolling_entropy(
    timestamps: list[datetime],
    window_size: int = 30,
    step: int = 1,
    metric: str = "hour"
) -> list[TrendPoint]:
    """
    Compute entropy over rolling windows.
    
    Args:
        timestamps: List of datetime objects
        window_size: Number of posts per window
        step: Number of posts to advance between windows
        metric: "hour" for hour_entropy, "day" for day_entropy
    
    Returns:
        List of TrendPoints showing entropy evolution
    
    The window slides over posts sorted chronologically.
    Each point represents entropy calculated on that window.
    """
    if len(timestamps) < window_size:
        return []
    
    sorted_ts = sorted(timestamps)
    results: list[TrendPoint] = []
    
    entropy_func = hour_entropy if metric == "hour" else day_entropy
    
    for i in range(0, len(sorted_ts) - window_size + 1, step):
        window = sorted_ts[i:i + window_size]
        value = entropy_func(window)
        
        results.append(TrendPoint(
            window_start=window[0],
            window_end=window[-1],
            value=value,
            sample_size=len(window)
        ))
    
    return results


def rolling_variance(
    timestamps: list[datetime],
    window_size: int = 30,
    step: int = 1
) -> list[TrendPoint]:
    """
    Compute interval variance over rolling windows.
    
    Args:
        timestamps: List of datetime objects
        window_size: Number of posts per window
        step: Number of posts to advance between windows
    
    Returns:
        List of TrendPoints showing variance evolution
    
    The window slides over posts sorted chronologically.
    Each point represents variance calculated on that window.
    """
    if len(timestamps) < window_size:
        return []
    
    sorted_ts = sorted(timestamps)
    results: list[TrendPoint] = []
    
    for i in range(0, len(sorted_ts) - window_size + 1, step):
        window = sorted_ts[i:i + window_size]
        value = interval_variance(window)
        
        results.append(TrendPoint(
            window_start=window[0],
            window_end=window[-1],
            value=value,
            sample_size=len(window)
        ))
    
    return results


def detect_entropy_shift(
    trend: list[TrendPoint],
    threshold_pct: float = 0.3
) -> list[dict]:
    """
    Identify points where entropy changes significantly.
    
    Args:
        trend: List of TrendPoints from rolling_entropy
        threshold_pct: Percentage change to flag as significant
    
    Returns:
        List of shift events with window info and change magnitude
    
    This function does NOT judge whether changes are good or bad.
    It simply identifies where changes exceed the threshold.
    """
    if len(trend) < 2:
        return []
    
    shifts = []
    
    for i in range(1, len(trend)):
        prev = trend[i - 1]
        curr = trend[i]
        
        if prev.value is None or curr.value is None:
            continue
        
        if prev.value == 0:
            continue  # Avoid division by zero
        
        change_pct = (curr.value - prev.value) / prev.value
        
        if abs(change_pct) >= threshold_pct:
            shifts.append({
                "window_end": curr.window_end.isoformat(),
                "previous_value": prev.value,
                "current_value": curr.value,
                "change_percent": round(change_pct * 100, 2)
            })
    
    return shifts
