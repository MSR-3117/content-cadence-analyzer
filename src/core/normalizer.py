"""
Data normalization for the Content Cadence Entropy Analyzer.

Converts validated timestamps into analysis-ready structures:
- UTC normalization
- Hour-of-day extraction
- Day-of-week extraction
- Inter-post interval calculation
"""

from datetime import datetime, timezone
from typing import Optional

from models.types import PostTimestamp, HourDistribution, DayDistribution, IntervalStats


def normalize_to_utc(timestamp: datetime) -> datetime:
    """Ensure timestamp is in UTC."""
    if timestamp.tzinfo is None:
        return timestamp.replace(tzinfo=timezone.utc)
    return timestamp.astimezone(timezone.utc)


def extract_hour(timestamp: datetime) -> int:
    """Extract hour of day (0-23) from timestamp."""
    utc_ts = normalize_to_utc(timestamp)
    return utc_ts.hour


def extract_day_of_week(timestamp: datetime) -> int:
    """Extract day of week (0=Monday, 6=Sunday) from timestamp."""
    utc_ts = normalize_to_utc(timestamp)
    return utc_ts.weekday()


def build_hour_distribution(posts: list[PostTimestamp]) -> HourDistribution:
    """
    Build hour-of-day frequency distribution from posts.
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        HourDistribution with counts for each hour (0-23)
    """
    dist = HourDistribution()
    
    for post in posts:
        hour = extract_hour(post.timestamp)
        dist.counts[hour] += 1
        dist.total += 1
    
    return dist


def build_day_distribution(posts: list[PostTimestamp]) -> DayDistribution:
    """
    Build day-of-week frequency distribution from posts.
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        DayDistribution with counts for each day (0=Monday to 6=Sunday)
    """
    dist = DayDistribution()
    
    for post in posts:
        day = extract_day_of_week(post.timestamp)
        dist.counts[day] += 1
        dist.total += 1
    
    return dist


def calculate_intervals(posts: list[PostTimestamp]) -> IntervalStats:
    """
    Calculate inter-post intervals from chronologically sorted posts.
    
    Args:
        posts: List of validated PostTimestamp objects (will be sorted)
    
    Returns:
        IntervalStats with intervals in hours and basic statistics
    """
    if len(posts) < 2:
        return IntervalStats()
    
    # Sort posts chronologically
    sorted_posts = sorted(posts, key=lambda p: p.timestamp)
    
    # Calculate intervals in hours
    intervals: list[float] = []
    for i in range(1, len(sorted_posts)):
        delta = sorted_posts[i].timestamp - sorted_posts[i - 1].timestamp
        hours = delta.total_seconds() / 3600.0
        intervals.append(hours)
    
    # Calculate basic statistics
    n = len(intervals)
    mean = sum(intervals) / n
    
    # Sample variance (n-1 denominator for unbiased estimate)
    if n > 1:
        variance = sum((x - mean) ** 2 for x in intervals) / (n - 1)
        std_dev = variance ** 0.5
    else:
        variance = None
        std_dev = None
    
    return IntervalStats(
        intervals_hours=intervals,
        mean_hours=mean,
        variance_hours_squared=variance,
        std_dev_hours=std_dev
    )


def extract_time_slots(posts: list[PostTimestamp]) -> list[tuple[int, int]]:
    """
    Extract (hour, day) slots for repetition density calculation.
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        List of (hour, day_of_week) tuples
    """
    slots = []
    for post in posts:
        hour = extract_hour(post.timestamp)
        day = extract_day_of_week(post.timestamp)
        slots.append((hour, day))
    return slots


def get_date_range(posts: list[PostTimestamp]) -> tuple[Optional[datetime], Optional[datetime]]:
    """
    Get the date range covered by posts.
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        Tuple of (earliest_timestamp, latest_timestamp), or (None, None) if empty
    """
    if not posts:
        return None, None
    
    sorted_posts = sorted(posts, key=lambda p: p.timestamp)
    return sorted_posts[0].timestamp, sorted_posts[-1].timestamp
