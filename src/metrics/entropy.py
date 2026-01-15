"""
Entropy calculations for temporal distributions.

Shannon entropy measures the "surprisingness" or spread of a distribution.
Higher entropy = more spread out, lower entropy = more concentrated.

All calculations are deterministic and mathematically explainable.
No value judgments (good/bad/optimal) are made.
"""

import math
from collections import Counter
from datetime import datetime
from typing import Optional


# Maximum possible entropy values for reference
MAX_HOUR_ENTROPY = math.log2(24)  # ~4.585 bits
MAX_DAY_ENTROPY = math.log2(7)    # ~2.807 bits


def hour_entropy(timestamps: list[datetime]) -> Optional[float]:
    """
    Compute Shannon entropy of hour-of-day distribution.
    
    Args:
        timestamps: List of datetime objects (timezone-aware or naive)
    
    Returns:
        Entropy value in bits [0, log2(24)], or None if insufficient data
    
    The hour is extracted from each timestamp (0-23).
    
    Interpretation (descriptive only):
        - 0: All posts occur in exactly one hour
        - ~4.585: Posts are uniformly distributed across all 24 hours
    """
    if not timestamps or len(timestamps) < 1:
        return None
    
    hours = [ts.hour for ts in timestamps]
    return _shannon_entropy(hours)


def day_entropy(timestamps: list[datetime]) -> Optional[float]:
    """
    Compute Shannon entropy of day-of-week distribution.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        Entropy value in bits [0, log2(7)], or None if insufficient data
    
    The weekday is extracted from each timestamp (0=Monday, 6=Sunday).
    
    Interpretation (descriptive only):
        - 0: All posts occur on exactly one day
        - ~2.807: Posts are uniformly distributed across all 7 days
    """
    if not timestamps or len(timestamps) < 1:
        return None
    
    # weekday() returns 0=Monday, 6=Sunday
    days = [ts.weekday() for ts in timestamps]
    return _shannon_entropy(days)


def _shannon_entropy(values: list[int]) -> float:
    """
    Compute Shannon entropy for a list of discrete values.
    
    Uses the standard formula:
        H = -Σ p_i * log2(p_i)
    
    Where p_i is the proportion of occurrences of value i.
    By convention, 0 * log2(0) = 0 (excluded from sum).
    
    Args:
        values: List of discrete values
    
    Returns:
        Entropy in bits
    """
    if not values:
        return 0.0
    
    counts = Counter(values)
    total = len(values)
    
    entropy = 0.0
    for count in counts.values():
        if count > 0:
            probability = count / total
            entropy -= probability * math.log2(probability)
    
    return entropy


def hour_distribution(timestamps: list[datetime]) -> dict[int, int]:
    """
    Build hour-of-day frequency distribution.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        Dictionary mapping hour (0-23) to count
    """
    # Initialize all hours to 0
    distribution = {h: 0 for h in range(24)}
    
    for ts in timestamps:
        distribution[ts.hour] += 1
    
    return distribution


def day_distribution(timestamps: list[datetime]) -> dict[int, int]:
    """
    Build day-of-week frequency distribution.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        Dictionary mapping day (0=Monday, 6=Sunday) to count
    """
    # Initialize all days to 0
    distribution = {d: 0 for d in range(7)}
    
    for ts in timestamps:
        distribution[ts.weekday()] += 1
    
    return distribution
