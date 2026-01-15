"""
Type definitions for the Content Cadence Entropy Analyzer.

All types are dataclasses representing temporal metadata and analysis results.
No content, text, or engagement data is represented.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum


class Platform(Enum):
    """Supported platform identifiers."""
    LINKEDIN = "linkedin"
    INSTAGRAM = "instagram"
    X = "x"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class PostTimestamp:
    """
    Validated post timestamp with platform and grouping identifiers.
    
    Attributes:
        timestamp: UTC datetime of the post
        platform: Platform identifier
        account_id: Optional account/tenant identifier
        campaign_id: Optional campaign grouping identifier
    """
    timestamp: datetime
    platform: Platform
    account_id: Optional[str] = None
    campaign_id: Optional[str] = None


@dataclass
class HourDistribution:
    """Hour-of-day frequency distribution (0-23)."""
    counts: dict[int, int] = field(default_factory=lambda: {h: 0 for h in range(24)})
    total: int = 0


@dataclass
class DayDistribution:
    """Day-of-week frequency distribution (0=Monday, 6=Sunday)."""
    counts: dict[int, int] = field(default_factory=lambda: {d: 0 for d in range(7)})
    total: int = 0


@dataclass
class IntervalStats:
    """Inter-post interval statistics."""
    intervals_hours: list[float] = field(default_factory=list)
    mean_hours: Optional[float] = None
    variance_hours_squared: Optional[float] = None
    std_dev_hours: Optional[float] = None


@dataclass
class MetricResult:
    """
    Result container for a single metric calculation.
    
    Attributes:
        name: Metric identifier
        value: Calculated value (None if suppressed)
        unit: Unit of measurement
        description: Neutral description of what this metric represents
        sample_size: Number of data points used
        suppressed: True if sample size insufficient
        warning: Optional warning message
    """
    name: str
    value: Optional[float]
    unit: str
    description: str
    sample_size: int
    suppressed: bool = False
    warning: Optional[str] = None


@dataclass
class TrendPoint:
    """Single point in a rolling-window trend series."""
    window_start: datetime
    window_end: datetime
    value: float
    sample_size: int


@dataclass
class AnalysisReport:
    """
    Complete analysis report for a posting dataset.
    
    Contains all metrics, trends, and metadata.
    No recommendations or judgments are included.
    """
    # Metadata
    account_id: Optional[str]
    platform: Optional[Platform]
    analysis_timestamp: datetime
    total_posts: int
    date_range_start: Optional[datetime]
    date_range_end: Optional[datetime]
    
    # Core metrics (Phase 1)
    hour_entropy: MetricResult
    day_entropy: MetricResult
    interval_variance: MetricResult
    repetition_density: MetricResult
    
    # Trend analysis (Phase 2)
    entropy_trend: list[TrendPoint] = field(default_factory=list)
    variance_trend: list[TrendPoint] = field(default_factory=list)
    
    # Warnings
    warnings: list[str] = field(default_factory=list)
