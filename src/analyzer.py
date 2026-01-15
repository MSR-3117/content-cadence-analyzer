"""
Main analyzer for the Content Cadence Entropy Analyzer.

Orchestrates input validation and metric calculation.
Produces structured, descriptive reports.
"""

from datetime import datetime
from typing import Optional

from .core.validator import validate_batch, ValidationError
from .report_generator import generate_report, to_json


class CadenceAnalyzer:
    """
    Main entry point for cadence entropy analysis.
    
    This analyzer:
    - Validates input timestamps
    - Computes all metrics
    - Produces structured reports
    
    It does NOT:
    - Make recommendations
    - Label results as good/bad
    - Predict performance
    """
    
    def __init__(self, window_size: int = 30):
        """
        Initialize analyzer.
        
        Args:
            window_size: Number of posts for rolling window analysis
        """
        self.window_size = window_size
    
    def analyze(
        self,
        records: list[dict],
        platform: Optional[str] = None,
        account_id: Optional[str] = None
    ) -> dict:
        """
        Analyze a batch of post records.
        
        Args:
            records: List of records with format:
                {
                    "timestamp": datetime or ISO string,
                    "platform": str,
                    "account_id": str (optional),
                    "campaign_id": str (optional)
                }
            platform: Override platform for all records
            account_id: Override account_id for all records
        
        Returns:
            Analysis report dictionary
        
        Raises:
            ValueError: If no valid records after validation
        """
        # Validate input
        valid_posts, errors = validate_batch(records)
        
        if not valid_posts:
            return {
                "error": "No valid timestamps after validation",
                "validation_errors": [
                    {"field": e.field, "message": e.message, "value": e.value}
                    for e in errors
                ]
            }
        
        # Extract timestamps
        timestamps = [post.timestamp for post in valid_posts]
        
        # Use platform from first post if not overridden
        if platform is None and valid_posts:
            platform = valid_posts[0].platform.value
        
        # Use account_id from first post if not overridden
        if account_id is None and valid_posts:
            account_id = valid_posts[0].account_id
        
        # Generate report
        report = generate_report(
            timestamps=timestamps,
            platform=platform,
            account_id=account_id,
            window_size=self.window_size
        )
        
        # Include validation errors as warnings
        if errors:
            report["warnings"].extend([
                f"Validation: {e.field} - {e.message}"
                for e in errors[:5]  # Limit to first 5
            ])
            if len(errors) > 5:
                report["warnings"].append(
                    f"... and {len(errors) - 5} more validation errors"
                )
        
        return report
    
    def analyze_timestamps(
        self,
        timestamps: list[datetime],
        platform: Optional[str] = None,
        account_id: Optional[str] = None
    ) -> dict:
        """
        Analyze a list of validated timestamps directly.
        
        Args:
            timestamps: List of datetime objects (already validated)
            platform: Platform identifier
            account_id: Account identifier
        
        Returns:
            Analysis report dictionary
        """
        if not timestamps:
            return {
                "error": "No timestamps provided"
            }
        
        return generate_report(
            timestamps=timestamps,
            platform=platform,
            account_id=account_id,
            window_size=self.window_size
        )
    
    def to_json(self, report: dict, indent: int = 2) -> str:
        """Serialize report to JSON string."""
        return to_json(report, indent=indent)


def analyze(records: list[dict], **kwargs) -> dict:
    """
    Convenience function for one-off analysis.
    
    Args:
        records: List of post records
        **kwargs: Passed to CadenceAnalyzer.analyze()
    
    Returns:
        Analysis report dictionary
    """
    analyzer = CadenceAnalyzer()
    return analyzer.analyze(records, **kwargs)
