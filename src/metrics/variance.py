"""
Variance calculations for inter-post intervals.

Measures the consistency of time gaps between consecutive posts.
Low variance = consistent intervals, high variance = irregular intervals.

All calculations are deterministic and mathematically explainable.
No value judgments (good/bad/optimal) are made.
"""

import statistics
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class IntervalStats:
    """
    Complete statistics for inter-post intervals.
    
    All values are in hours for human readability.
    Variance is in hours-squared.
    """
    count: int
    mean_hours: Optional[float]
    variance_hours_squared: Optional[float]
    std_dev_hours: Optional[float]
    min_hours: Optional[float]
    max_hours: Optional[float]
    intervals_hours: list[float]


def interval_variance(timestamps: list[datetime]) -> Optional[float]:
    """
    Compute variance of inter-post intervals.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        Variance in hours-squared, or None if insufficient data
    
    Requires at least 3 timestamps (2 intervals) to compute variance.
    
    Interpretation (descriptive only):
        - Low variance: Time between posts is consistent
        - High variance: Time between posts varies widely
    """
    stats = interval_statistics(timestamps)
    return stats.variance_hours_squared


def interval_statistics(timestamps: list[datetime]) -> IntervalStats:
    """
    Compute complete statistics for inter-post intervals.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        IntervalStats with mean, variance, std dev, min, max
    """
    if len(timestamps) < 2:
        return IntervalStats(
            count=0,
            mean_hours=None,
            variance_hours_squared=None,
            std_dev_hours=None,
            min_hours=None,
            max_hours=None,
            intervals_hours=[]
        )
    
    # Sort chronologically and compute intervals
    sorted_ts = sorted(timestamps)
    intervals_seconds = [
        (sorted_ts[i + 1] - sorted_ts[i]).total_seconds()
        for i in range(len(sorted_ts) - 1)
    ]
    
    # Convert to hours for readability
    intervals_hours = [s / 3600.0 for s in intervals_seconds]
    
    count = len(intervals_hours)
    mean_hours = statistics.mean(intervals_hours)
    min_hours = min(intervals_hours)
    max_hours = max(intervals_hours)
    
    # Variance requires at least 2 intervals
    if count >= 2:
        variance_hours_squared = statistics.variance(intervals_hours)
        std_dev_hours = statistics.stdev(intervals_hours)
    else:
        variance_hours_squared = None
        std_dev_hours = None
    
    return IntervalStats(
        count=count,
        mean_hours=mean_hours,
        variance_hours_squared=variance_hours_squared,
        std_dev_hours=std_dev_hours,
        min_hours=min_hours,
        max_hours=max_hours,
        intervals_hours=intervals_hours
    )
