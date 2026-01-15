"""
Repetition density calculation for posting times.

Measures how often exact posting times (hour:minute) repeat.
Higher density = more repeated time slots.

All calculations are deterministic and mathematically explainable.
No value judgments (good/bad/optimal) are made.
"""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class RepetitionStats:
    """
    Complete repetition statistics.
    
    Attributes:
        total_posts: Number of posts analyzed
        unique_time_slots: Number of distinct (hour, minute) combinations
        repeated_time_slots: Number of time slots that appear more than once
        posts_at_repeated_slots: Number of posts occurring at repeated slots
        density: Proportion of posts at repeated time slots
        collision_rate: 1 - (unique_slots / total_posts)
    """
    total_posts: int
    unique_time_slots: int
    repeated_time_slots: int
    posts_at_repeated_slots: int
    density: Optional[float]
    collision_rate: Optional[float]


def repetition_density(timestamps: list[datetime]) -> Optional[float]:
    """
    Compute proportion of posts at repeated (hour:minute) time slots.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        Density value [0, 1], or None if insufficient data
    
    A "repeated time slot" is any (hour, minute) pair appearing more than once.
    
    Interpretation (descriptive only):
        - 0: All posts occur at unique times
        - 1: All posts occur at the same time
    """
    stats = repetition_statistics(timestamps)
    return stats.density


def repetition_statistics(timestamps: list[datetime]) -> RepetitionStats:
    """
    Compute complete repetition statistics for posting times.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        RepetitionStats with counts and rates
    """
    total_posts = len(timestamps)
    
    if total_posts == 0:
        return RepetitionStats(
            total_posts=0,
            unique_time_slots=0,
            repeated_time_slots=0,
            posts_at_repeated_slots=0,
            density=None,
            collision_rate=None
        )
    
    # Extract (hour, minute) tuples
    time_slots = [(ts.hour, ts.minute) for ts in timestamps]
    counts = Counter(time_slots)
    
    unique_time_slots = len(counts)
    
    # Count slots that appear more than once
    repeated_slots = {slot: count for slot, count in counts.items() if count > 1}
    repeated_time_slots = len(repeated_slots)
    
    # Count total posts at repeated slots
    posts_at_repeated_slots = sum(repeated_slots.values())
    
    # Calculate metrics
    density = posts_at_repeated_slots / total_posts
    collision_rate = 1 - (unique_time_slots / total_posts)
    
    return RepetitionStats(
        total_posts=total_posts,
        unique_time_slots=unique_time_slots,
        repeated_time_slots=repeated_time_slots,
        posts_at_repeated_slots=posts_at_repeated_slots,
        density=density,
        collision_rate=collision_rate
    )


def time_slot_distribution(timestamps: list[datetime]) -> dict[tuple[int, int], int]:
    """
    Build (hour, minute) frequency distribution.
    
    Args:
        timestamps: List of datetime objects
    
    Returns:
        Dictionary mapping (hour, minute) to count
    """
    time_slots = [(ts.hour, ts.minute) for ts in timestamps]
    return dict(Counter(time_slots))
