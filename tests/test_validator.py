"""
Unit tests for input validation.

Tests verify:
- Valid timestamps are accepted
- Invalid timestamps are rejected
- Platform identifiers are parsed correctly
- Batch validation works correctly
"""

import pytest
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.validator import validate_timestamp, validate_batch, MIN_VALID_YEAR, MAX_VALID_YEAR
from models.types import Platform


class TestTimestampValidation:
    """Tests for single timestamp validation."""
    
    def test_valid_timestamp(self):
        """Valid timestamp should be accepted."""
        ts = datetime(2024, 1, 15, 10, 30, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "linkedin")
        
        assert result.is_valid
        assert result.post is not None
        assert result.post.platform == Platform.LINKEDIN
    
    def test_valid_naive_timestamp(self):
        """Naive timestamp should be normalized to UTC."""
        ts = datetime(2024, 1, 15, 10, 30)  # No timezone
        result = validate_timestamp(ts, "instagram")
        
        assert result.is_valid
        assert result.post.timestamp.tzinfo is not None
    
    def test_missing_timestamp(self):
        """Missing timestamp should fail validation."""
        result = validate_timestamp(None, "linkedin")
        
        assert not result.is_valid
        assert len(result.errors) > 0
    
    def test_invalid_type(self):
        """Non-datetime timestamp should fail validation."""
        result = validate_timestamp("2024-01-15", "linkedin")
        
        assert not result.is_valid
    
    def test_year_too_old(self):
        """Timestamp before MIN_VALID_YEAR should fail."""
        ts = datetime(1999, 1, 1, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "linkedin")
        
        assert not result.is_valid
        assert any("year" in e.message.lower() for e in result.errors)
    
    def test_year_too_new(self):
        """Timestamp after MAX_VALID_YEAR should fail."""
        ts = datetime(2101, 1, 1, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "linkedin")
        
        assert not result.is_valid
    
    def test_future_timestamp(self):
        """Timestamp in future should fail."""
        ts = datetime.now(timezone.utc) + timedelta(days=30)
        result = validate_timestamp(ts, "linkedin")
        
        assert not result.is_valid
        assert any("future" in e.message.lower() for e in result.errors)


class TestPlatformParsing:
    """Tests for platform identifier parsing."""
    
    def test_linkedin(self):
        """LinkedIn should be recognized."""
        ts = datetime(2024, 1, 15, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "linkedin")
        
        assert result.post.platform == Platform.LINKEDIN
    
    def test_instagram(self):
        """Instagram should be recognized."""
        ts = datetime(2024, 1, 15, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "instagram")
        
        assert result.post.platform == Platform.INSTAGRAM
    
    def test_x(self):
        """X should be recognized."""
        ts = datetime(2024, 1, 15, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "x")
        
        assert result.post.platform == Platform.X
    
    def test_twitter_alias(self):
        """Twitter should map to X."""
        ts = datetime(2024, 1, 15, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "twitter")
        
        assert result.post.platform == Platform.X
    
    def test_case_insensitive(self):
        """Platform parsing should be case-insensitive."""
        ts = datetime(2024, 1, 15, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "LINKEDIN")
        
        assert result.post.platform == Platform.LINKEDIN
    
    def test_unknown_platform(self):
        """Unknown platform should map to UNKNOWN."""
        ts = datetime(2024, 1, 15, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "facebook")
        
        assert result.is_valid
        assert result.post.platform == Platform.UNKNOWN
    
    def test_missing_platform(self):
        """Missing platform should fail validation."""
        ts = datetime(2024, 1, 15, tzinfo=timezone.utc)
        result = validate_timestamp(ts, "")
        
        assert not result.is_valid


class TestBatchValidation:
    """Tests for batch validation."""
    
    def test_valid_batch(self):
        """Batch of valid records should pass."""
        records = [
            {"timestamp": "2024-01-15T10:30:00Z", "platform": "linkedin"},
            {"timestamp": "2024-01-16T11:30:00Z", "platform": "instagram"},
        ]
        
        posts, errors = validate_batch(records)
        
        assert len(posts) == 2
        assert len(errors) == 0
    
    def test_partial_valid_batch(self):
        """Batch with some invalid records should return valid ones."""
        records = [
            {"timestamp": "2024-01-15T10:30:00Z", "platform": "linkedin"},
            {"timestamp": "invalid", "platform": "instagram"},
            {"timestamp": "2024-01-16T11:30:00Z", "platform": "x"},
        ]
        
        posts, errors = validate_batch(records)
        
        assert len(posts) == 2
        assert len(errors) == 1
    
    def test_iso_timestamp_parsing(self):
        """ISO format timestamps should be parsed correctly."""
        records = [
            {"timestamp": "2024-01-15T10:30:00Z", "platform": "linkedin"},
            {"timestamp": "2024-01-15T10:30:00+00:00", "platform": "linkedin"},
        ]
        
        posts, errors = validate_batch(records)
        
        assert len(posts) == 2
        assert len(errors) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
