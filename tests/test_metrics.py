"""
Unit tests for core metric calculations.

Tests verify:
- Entropy calculations produce expected values for known distributions
- Variance calculations are correct
- Sample size thresholds trigger suppression
- Edge cases are handled correctly
"""

import pytest
import math
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from models.types import PostTimestamp, Platform
from core.metrics import (
    calculate_shannon_entropy,
    calculate_hour_entropy,
    calculate_day_entropy,
    calculate_interval_variance,
    calculate_repetition_density,
    MIN_SAMPLE_ENTROPY,
    MIN_SAMPLE_VARIANCE,
    MIN_SAMPLE_REPETITION,
)


class TestShannonEntropy:
    """Tests for the core entropy calculation."""
    
    def test_uniform_distribution_24_hours(self):
        """Uniform distribution across 24 hours should give max entropy."""
        # Each hour has exactly 1 post
        dist = {h: 1 for h in range(24)}
        entropy = calculate_shannon_entropy(dist, 24)
        
        expected = math.log2(24)  # ~4.58 bits
        assert entropy == pytest.approx(expected, rel=1e-6)
    
    def test_single_category(self):
        """All observations in one category should give entropy = 0."""
        dist = {0: 10, 1: 0, 2: 0, 3: 0}
        entropy = calculate_shannon_entropy(dist, 10)
        
        assert entropy == 0.0
    
    def test_two_equal_categories(self):
        """Two equal categories should give entropy = 1 bit."""
        dist = {0: 5, 1: 5}
        entropy = calculate_shannon_entropy(dist, 10)
        
        assert entropy == pytest.approx(1.0, rel=1e-6)
    
    def test_empty_distribution(self):
        """Empty distribution should return None."""
        dist = {0: 0, 1: 0}
        entropy = calculate_shannon_entropy(dist, 0)
        
        assert entropy is None
    
    def test_uniform_7_days(self):
        """Uniform distribution across 7 days should give max entropy."""
        dist = {d: 1 for d in range(7)}
        entropy = calculate_shannon_entropy(dist, 7)
        
        expected = math.log2(7)  # ~2.81 bits
        assert entropy == pytest.approx(expected, rel=1e-6)


class TestHourEntropy:
    """Tests for hour-of-day entropy metric."""
    
    def create_posts(self, hours: list[int]) -> list[PostTimestamp]:
        """Create posts at specified hours."""
        base_date = datetime(2024, 1, 1, tzinfo=timezone.utc)
        return [
            PostTimestamp(
                timestamp=base_date.replace(hour=h, day=1 + i // 24),
                platform=Platform.LINKEDIN
            )
            for i, h in enumerate(hours)
        ]
    
    def test_all_same_hour(self):
        """All posts at same hour should give entropy = 0."""
        posts = self.create_posts([9] * 10)
        result = calculate_hour_entropy(posts)
        
        assert not result.suppressed
        assert result.value == 0.0
    
    def test_uniform_hours(self):
        """Posts spread across all hours should give max entropy."""
        posts = self.create_posts(list(range(24)))
        result = calculate_hour_entropy(posts)
        
        assert not result.suppressed
        assert result.value == pytest.approx(math.log2(24), rel=1e-6)
    
    def test_insufficient_sample(self):
        """Too few posts should suppress the metric."""
        posts = self.create_posts([9] * (MIN_SAMPLE_ENTROPY - 1))
        result = calculate_hour_entropy(posts)
        
        assert result.suppressed
        assert result.value is None
        assert "Insufficient" in result.warning


class TestDayEntropy:
    """Tests for day-of-week entropy metric."""
    
    def create_posts_on_days(self, days: list[int]) -> list[PostTimestamp]:
        """Create posts on specified days of week (0=Monday)."""
        base_date = datetime(2024, 1, 1, tzinfo=timezone.utc)  # This is a Monday
        return [
            PostTimestamp(
                timestamp=base_date + timedelta(days=d, hours=i),
                platform=Platform.INSTAGRAM
            )
            for i, d in enumerate(days)
        ]
    
    def test_all_same_day(self):
        """All posts on same day should give entropy = 0."""
        posts = self.create_posts_on_days([0] * 10)  # All Monday
        result = calculate_day_entropy(posts)
        
        assert not result.suppressed
        assert result.value == 0.0
    
    def test_uniform_days(self):
        """Posts spread across all days should give max entropy."""
        posts = self.create_posts_on_days(list(range(7)))
        result = calculate_day_entropy(posts)
        
        assert not result.suppressed
        assert result.value == pytest.approx(math.log2(7), rel=1e-6)


class TestIntervalVariance:
    """Tests for inter-post interval variance metric."""
    
    def create_posts_at_times(self, timestamps: list[datetime]) -> list[PostTimestamp]:
        """Create posts at specified timestamps."""
        return [
            PostTimestamp(timestamp=ts, platform=Platform.X)
            for ts in timestamps
        ]
    
    def test_uniform_intervals(self):
        """Uniform intervals should give variance = 0."""
        base = datetime(2024, 1, 1, tzinfo=timezone.utc)
        timestamps = [base + timedelta(hours=i * 24) for i in range(10)]
        posts = self.create_posts_at_times(timestamps)
        
        result = calculate_interval_variance(posts)
        
        assert not result.suppressed
        assert result.value == pytest.approx(0.0, abs=1e-10)
    
    def test_varying_intervals(self):
        """Non-uniform intervals should give positive variance."""
        base = datetime(2024, 1, 1, tzinfo=timezone.utc)
        # Intervals: 1h, 2h, 1h, 2h, 1h
        timestamps = [
            base,
            base + timedelta(hours=1),
            base + timedelta(hours=3),
            base + timedelta(hours=4),
            base + timedelta(hours=6),
            base + timedelta(hours=7),
        ]
        posts = self.create_posts_at_times(timestamps)
        
        result = calculate_interval_variance(posts)
        
        assert not result.suppressed
        assert result.value > 0
    
    def test_insufficient_sample(self):
        """Too few posts should suppress the metric."""
        base = datetime(2024, 1, 1, tzinfo=timezone.utc)
        timestamps = [base + timedelta(hours=i) for i in range(MIN_SAMPLE_VARIANCE - 1)]
        posts = self.create_posts_at_times(timestamps)
        
        result = calculate_interval_variance(posts)
        
        assert result.suppressed


class TestRepetitionDensity:
    """Tests for repetition density metric."""
    
    def create_posts(self, hour_day_pairs: list[tuple[int, int]]) -> list[PostTimestamp]:
        """Create posts at specified (hour, day_of_week) pairs."""
        base_date = datetime(2024, 1, 1, tzinfo=timezone.utc)  # Monday
        posts = []
        for i, (hour, day) in enumerate(hour_day_pairs):
            ts = base_date + timedelta(days=day, hours=hour, weeks=i)
            posts.append(PostTimestamp(timestamp=ts, platform=Platform.LINKEDIN))
        return posts
    
    def test_all_unique_slots(self):
        """All unique time slots should give density = 0."""
        # Different (hour, day) combinations
        pairs = [(9, 0), (10, 1), (11, 2), (12, 3), (13, 4), (14, 5), (15, 6)]
        posts = self.create_posts(pairs)
        
        result = calculate_repetition_density(posts)
        
        assert not result.suppressed
        assert result.value == 0.0
    
    def test_all_same_slot(self):
        """All posts at same slot should give density approaching 1."""
        # Same (hour, day) repeated
        pairs = [(9, 0)] * 10
        posts = self.create_posts(pairs)
        
        result = calculate_repetition_density(posts)
        
        assert not result.suppressed
        # 1 unique slot, 10 total posts -> 1 - (1/10) = 0.9
        assert result.value == pytest.approx(0.9, rel=1e-6)
    
    def test_half_repeated(self):
        """Half repeated slots should give density = 0.5."""
        # 4 unique slots, 8 posts
        pairs = [(9, 0), (9, 0), (10, 1), (10, 1), (11, 2), (11, 2), (12, 3), (12, 3)]
        posts = self.create_posts(pairs)
        
        result = calculate_repetition_density(posts)
        
        assert not result.suppressed
        # 4 unique slots, 8 posts -> 1 - (4/8) = 0.5
        assert result.value == pytest.approx(0.5, rel=1e-6)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
