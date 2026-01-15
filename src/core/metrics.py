"""
Core metric calculations for the Content Cadence Entropy Analyzer.

All metrics are:
- Deterministic
- Reproducible
- Platform-agnostic
- Mathematically explainable

No metric is labeled "good", "bad", "optimal", or "suboptimal".
"""

import math
from typing import Optional

from models.types import (
    HourDistribution,
    DayDistribution,
    IntervalStats,
    MetricResult,
    PostTimestamp,
)
from core.normalizer import (
    build_hour_distribution,
    build_day_distribution,
    calculate_intervals,
    extract_time_slots,
)


# Sample size thresholds
MIN_SAMPLE_ENTROPY = 7
WARN_SAMPLE_HOUR_ENTROPY = 24
WARN_SAMPLE_DAY_ENTROPY = 14
MIN_SAMPLE_VARIANCE = 3
WARN_SAMPLE_VARIANCE = 10
MIN_SAMPLE_REPETITION = 2
WARN_SAMPLE_REPETITION = 7


def calculate_shannon_entropy(distribution: dict[int, int], total: int) -> Optional[float]:
    """
    Calculate Shannon entropy from a frequency distribution.
    
    Formula: H = -Σ p(x) × log₂(p(x))
    
    Args:
        distribution: Mapping of category to count
        total: Total number of observations
    
    Returns:
        Entropy in bits, or None if total is 0
    """
    if total == 0:
        return None
    
    entropy = 0.0
    for count in distribution.values():
        if count > 0:
            p = count / total
            entropy -= p * math.log2(p)
    
    return entropy


def calculate_hour_entropy(posts: list[PostTimestamp]) -> MetricResult:
    """
    Calculate hour-of-day distribution entropy.
    
    Range: 0 to log₂(24) ≈ 4.58 bits
    - 0: All posts in single hour (maximally predictable)
    - 4.58: Uniform distribution across all hours
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        MetricResult with entropy value and metadata
    """
    sample_size = len(posts)
    
    # Check minimum sample
    if sample_size < MIN_SAMPLE_ENTROPY:
        return MetricResult(
            name="hour_entropy",
            value=None,
            unit="bits",
            description="Shannon entropy of hour-of-day posting distribution",
            sample_size=sample_size,
            suppressed=True,
            warning=f"Insufficient sample size ({sample_size} < {MIN_SAMPLE_ENTROPY})"
        )
    
    # Calculate entropy
    dist = build_hour_distribution(posts)
    entropy = calculate_shannon_entropy(dist.counts, dist.total)
    
    # Build result
    warning = None
    if sample_size < WARN_SAMPLE_HOUR_ENTROPY:
        warning = f"Sample size ({sample_size}) below recommended threshold ({WARN_SAMPLE_HOUR_ENTROPY}); results may be unstable"
    
    return MetricResult(
        name="hour_entropy",
        value=entropy,
        unit="bits",
        description="Shannon entropy of hour-of-day posting distribution (0 = all posts same hour, 4.58 = uniform across 24 hours)",
        sample_size=sample_size,
        suppressed=False,
        warning=warning
    )


def calculate_day_entropy(posts: list[PostTimestamp]) -> MetricResult:
    """
    Calculate day-of-week distribution entropy.
    
    Range: 0 to log₂(7) ≈ 2.81 bits
    - 0: All posts on single day
    - 2.81: Uniform distribution across all days
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        MetricResult with entropy value and metadata
    """
    sample_size = len(posts)
    
    # Check minimum sample
    if sample_size < MIN_SAMPLE_ENTROPY:
        return MetricResult(
            name="day_entropy",
            value=None,
            unit="bits",
            description="Shannon entropy of day-of-week posting distribution",
            sample_size=sample_size,
            suppressed=True,
            warning=f"Insufficient sample size ({sample_size} < {MIN_SAMPLE_ENTROPY})"
        )
    
    # Calculate entropy
    dist = build_day_distribution(posts)
    entropy = calculate_shannon_entropy(dist.counts, dist.total)
    
    # Build result
    warning = None
    if sample_size < WARN_SAMPLE_DAY_ENTROPY:
        warning = f"Sample size ({sample_size}) below recommended threshold ({WARN_SAMPLE_DAY_ENTROPY}); results may be unstable"
    
    return MetricResult(
        name="day_entropy",
        value=entropy,
        unit="bits",
        description="Shannon entropy of day-of-week posting distribution (0 = all posts same day, 2.81 = uniform across 7 days)",
        sample_size=sample_size,
        suppressed=False,
        warning=warning
    )


def calculate_interval_variance(posts: list[PostTimestamp]) -> MetricResult:
    """
    Calculate inter-post interval variance.
    
    High variance indicates irregular gaps; low variance indicates consistent cadence.
    Neither is inherently "better."
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        MetricResult with variance value and metadata
    """
    sample_size = len(posts)
    
    # Need at least 2 posts for 1 interval, 3 posts for variance calculation
    if sample_size < MIN_SAMPLE_VARIANCE:
        return MetricResult(
            name="interval_variance",
            value=None,
            unit="hours²",
            description="Variance of inter-post time intervals",
            sample_size=sample_size,
            suppressed=True,
            warning=f"Insufficient sample size ({sample_size} < {MIN_SAMPLE_VARIANCE})"
        )
    
    # Calculate intervals and variance
    stats = calculate_intervals(posts)
    
    if stats.variance_hours_squared is None:
        return MetricResult(
            name="interval_variance",
            value=None,
            unit="hours²",
            description="Variance of inter-post time intervals",
            sample_size=sample_size,
            suppressed=True,
            warning="Could not calculate variance"
        )
    
    # Build result
    warning = None
    if sample_size < WARN_SAMPLE_VARIANCE:
        warning = f"Sample size ({sample_size}) below recommended threshold ({WARN_SAMPLE_VARIANCE}); results may be unstable"
    
    return MetricResult(
        name="interval_variance",
        value=stats.variance_hours_squared,
        unit="hours²",
        description=f"Variance of inter-post time intervals (mean interval: {stats.mean_hours:.2f} hours, std dev: {stats.std_dev_hours:.2f} hours)",
        sample_size=sample_size,
        suppressed=False,
        warning=warning
    )


def calculate_repetition_density(posts: list[PostTimestamp]) -> MetricResult:
    """
    Calculate repetition density of posting time slots.
    
    Measures proportion of posts occurring at previously-used (hour, day) slots.
    
    Range: 0 to 1
    - 0: Every post at unique time slot
    - 1: All posts at same slot
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        MetricResult with repetition density value and metadata
    """
    sample_size = len(posts)
    
    if sample_size < MIN_SAMPLE_REPETITION:
        return MetricResult(
            name="repetition_density",
            value=None,
            unit="ratio",
            description="Proportion of posts at repeated (hour, day) time slots",
            sample_size=sample_size,
            suppressed=True,
            warning=f"Insufficient sample size ({sample_size} < {MIN_SAMPLE_REPETITION})"
        )
    
    # Extract time slots
    slots = extract_time_slots(posts)
    unique_slots = len(set(slots))
    
    # Calculate repetition density
    # 1 - (unique / total) gives proportion of "repeated" slots
    repetition_density = 1 - (unique_slots / sample_size)
    
    # Build result
    warning = None
    if sample_size < WARN_SAMPLE_REPETITION:
        warning = f"Sample size ({sample_size}) below recommended threshold ({WARN_SAMPLE_REPETITION}); results may be unstable"
    
    return MetricResult(
        name="repetition_density",
        value=repetition_density,
        unit="ratio",
        description=f"Proportion of posts at repeated (hour, day) slots ({unique_slots} unique slots from {sample_size} posts)",
        sample_size=sample_size,
        suppressed=False,
        warning=warning
    )


def calculate_all_metrics(posts: list[PostTimestamp]) -> dict[str, MetricResult]:
    """
    Calculate all Phase 1 metrics for a set of posts.
    
    Args:
        posts: List of validated PostTimestamp objects
    
    Returns:
        Dictionary mapping metric names to MetricResult objects
    """
    return {
        "hour_entropy": calculate_hour_entropy(posts),
        "day_entropy": calculate_day_entropy(posts),
        "interval_variance": calculate_interval_variance(posts),
        "repetition_density": calculate_repetition_density(posts),
    }
