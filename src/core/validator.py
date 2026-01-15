"""
Input validation for the Content Cadence Entropy Analyzer.

Enforces:
- Timestamp validity and chronological reasonableness
- Bounded date ranges
- Platform identifier validation
- Early rejection of malformed inputs
"""

from datetime import datetime, timezone
from typing import Optional
from dataclasses import dataclass

from models.types import PostTimestamp, Platform


# Validation boundaries
MIN_VALID_YEAR = 2000
MAX_VALID_YEAR = 2100


@dataclass
class ValidationError:
    """Details of a validation failure."""
    field: str
    message: str
    value: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of input validation."""
    is_valid: bool
    post: Optional[PostTimestamp] = None
    errors: list[ValidationError] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []


def validate_timestamp(
    timestamp: datetime,
    platform: str,
    account_id: Optional[str] = None,
    campaign_id: Optional[str] = None
) -> ValidationResult:
    """
    Validate a single post timestamp and create a PostTimestamp object.
    
    Args:
        timestamp: Post datetime (should be UTC or timezone-aware)
        platform: Platform identifier string
        account_id: Optional account/tenant identifier
        campaign_id: Optional campaign grouping identifier
    
    Returns:
        ValidationResult with either a valid PostTimestamp or error details
    """
    errors: list[ValidationError] = []
    
    # Validate timestamp exists and is datetime
    if timestamp is None:
        errors.append(ValidationError(
            field="timestamp",
            message="Timestamp is required"
        ))
        return ValidationResult(is_valid=False, errors=errors)
    
    if not isinstance(timestamp, datetime):
        errors.append(ValidationError(
            field="timestamp",
            message="Timestamp must be a datetime object",
            value=str(type(timestamp))
        ))
        return ValidationResult(is_valid=False, errors=errors)
    
    # Validate timestamp is within reasonable bounds
    if timestamp.year < MIN_VALID_YEAR:
        errors.append(ValidationError(
            field="timestamp",
            message=f"Timestamp year must be >= {MIN_VALID_YEAR}",
            value=str(timestamp.year)
        ))
    
    if timestamp.year > MAX_VALID_YEAR:
        errors.append(ValidationError(
            field="timestamp",
            message=f"Timestamp year must be <= {MAX_VALID_YEAR}",
            value=str(timestamp.year)
        ))
    
    # Validate timestamp is not in the future (with small tolerance)
    now = datetime.now(timezone.utc)
    if timestamp.tzinfo is not None:
        ts_utc = timestamp
    else:
        # Assume naive datetime is UTC
        ts_utc = timestamp.replace(tzinfo=timezone.utc)
    
    # Allow 1 hour tolerance for clock skew
    from datetime import timedelta
    if ts_utc > now + timedelta(hours=1):
        errors.append(ValidationError(
            field="timestamp",
            message="Timestamp cannot be in the future",
            value=str(timestamp)
        ))
    
    # Validate platform
    platform_enum = _parse_platform(platform)
    if platform_enum is None:
        errors.append(ValidationError(
            field="platform",
            message="Platform identifier is required"
        ))
        return ValidationResult(is_valid=False, errors=errors)
    
    # Return result
    if errors:
        return ValidationResult(is_valid=False, errors=errors)
    
    # Normalize timestamp to UTC
    if timestamp.tzinfo is None:
        normalized_ts = timestamp.replace(tzinfo=timezone.utc)
    else:
        normalized_ts = timestamp.astimezone(timezone.utc)
    
    post = PostTimestamp(
        timestamp=normalized_ts,
        platform=platform_enum,
        account_id=account_id,
        campaign_id=campaign_id
    )
    
    return ValidationResult(is_valid=True, post=post)


def validate_batch(
    records: list[dict]
) -> tuple[list[PostTimestamp], list[ValidationError]]:
    """
    Validate a batch of timestamp records.
    
    Expected record format:
        {
            "timestamp": datetime or ISO string,
            "platform": str,
            "account_id": str (optional),
            "campaign_id": str (optional)
        }
    
    Args:
        records: List of record dictionaries
    
    Returns:
        Tuple of (valid posts, errors)
    """
    valid_posts: list[PostTimestamp] = []
    all_errors: list[ValidationError] = []
    
    for i, record in enumerate(records):
        if not isinstance(record, dict):
            all_errors.append(ValidationError(
                field=f"record[{i}]",
                message="Record must be a dictionary",
                value=str(type(record))
            ))
            continue
        
        # Parse timestamp if string
        timestamp = record.get("timestamp")
        if isinstance(timestamp, str):
            try:
                timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError as e:
                all_errors.append(ValidationError(
                    field=f"record[{i}].timestamp",
                    message=f"Invalid ISO timestamp format: {e}",
                    value=timestamp
                ))
                continue
        
        result = validate_timestamp(
            timestamp=timestamp,
            platform=record.get("platform", ""),
            account_id=record.get("account_id"),
            campaign_id=record.get("campaign_id")
        )
        
        if result.is_valid:
            valid_posts.append(result.post)
        else:
            for error in result.errors:
                error.field = f"record[{i}].{error.field}"
                all_errors.append(error)
    
    return valid_posts, all_errors


def _parse_platform(platform: str) -> Optional[Platform]:
    """Parse a platform string to Platform enum."""
    if not platform:
        return None
    
    normalized = platform.lower().strip()
    
    platform_map = {
        "linkedin": Platform.LINKEDIN,
        "instagram": Platform.INSTAGRAM,
        "x": Platform.X,
        "twitter": Platform.X,  # Legacy alias
    }
    
    return platform_map.get(normalized, Platform.UNKNOWN)
