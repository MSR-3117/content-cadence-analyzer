"""
Sample analysis demonstrating the Content Cadence Entropy Analyzer.

This example generates synthetic posting data and runs a full analysis
to demonstrate the output format and metric calculations.
"""

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import random
import json

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from models.types import PostTimestamp, Platform
from core.validator import validate_batch
from core.metrics import calculate_all_metrics
from core.trends import analyze_trends


def generate_sample_data(
    num_posts: int = 100,
    days_span: int = 90,
    pattern: str = "mixed"
) -> list[dict]:
    """
    Generate synthetic posting data.
    
    Args:
        num_posts: Number of posts to generate
        days_span: Time span in days
        pattern: "rigid" (fixed times), "variable" (random), or "mixed"
    
    Returns:
        List of post records
    """
    base_date = datetime(2025, 10, 1, tzinfo=timezone.utc)
    records = []
    
    # Seed for reproducibility
    random.seed(42)
    
    for i in range(num_posts):
        # Spread posts across the time span
        day_offset = random.randint(0, days_span)
        
        if pattern == "rigid":
            # Fixed posting times: 9am, 12pm, 5pm
            hour = random.choice([9, 12, 17])
            minute = 0
        elif pattern == "variable":
            # Random times
            hour = random.randint(0, 23)
            minute = random.randint(0, 59)
        else:  # mixed
            # Some rigid, some variable
            if i % 3 == 0:  # Every 3rd post is rigid
                hour = random.choice([9, 12, 17])
                minute = 0
            else:
                hour = random.randint(6, 22)
                minute = random.randint(0, 59)
        
        timestamp = base_date + timedelta(
            days=day_offset,
            hours=hour,
            minutes=minute
        )
        
        records.append({
            "timestamp": timestamp,
            "platform": "instagram",
            "account_id": "demo_account"
        })
    
    return records


def format_metric(result) -> str:
    """Format a MetricResult for display."""
    if result.suppressed:
        return f"  [SUPPRESSED] {result.warning}"
    
    value_str = f"{result.value:.3f}" if isinstance(result.value, float) else str(result.value)
    lines = [
        f"  Value: {value_str} {result.unit}",
        f"  Sample size: {result.sample_size}",
    ]
    if result.warning:
        lines.append(f"  ⚠️ {result.warning}")
    return "\n".join(lines)


def main():
    """Run sample analysis."""
    print("=" * 70)
    print("Content Cadence Entropy Analyzer - Sample Analysis")
    print("=" * 70)
    print()
    
    # Generate sample data
    print("Generating 100 sample posts over 90 days (mixed pattern)...")
    records = generate_sample_data(num_posts=100, days_span=90, pattern="mixed")
    
    # Validate input
    print("Validating input...")
    valid_posts, errors = validate_batch(records)
    
    if errors:
        print(f"\n⚠️  {len(errors)} validation errors encountered")
    
    print(f"✓ {len(valid_posts)} valid posts")
    print()
    
    # Calculate metrics
    print("-" * 70)
    print("CORE METRICS (Phase 1)")
    print("-" * 70)
    
    metrics = calculate_all_metrics(valid_posts)
    
    print("\n📊 Hour Entropy:")
    print(format_metric(metrics["hour_entropy"]))
    
    print("\n📊 Day Entropy:")
    print(format_metric(metrics["day_entropy"]))
    
    print("\n📊 Interval Variance:")
    print(format_metric(metrics["interval_variance"]))
    
    print("\n📊 Repetition Density:")
    print(format_metric(metrics["repetition_density"]))
    print()
    
    # Trend analysis
    print("-" * 70)
    print("TREND ANALYSIS (Phase 2)")
    print("-" * 70)
    
    trends = analyze_trends(valid_posts, window_days=30, step_days=7)
    
    print(f"\n📈 Hour Entropy Trend: {len(trends['hour_entropy_trend'])} windows")
    if trends['hour_entropy_trend']:
        first = trends['hour_entropy_trend'][0]
        last = trends['hour_entropy_trend'][-1]
        print(f"  First window: {first.value:.3f} ({first.sample_size} posts)")
        print(f"  Last window: {last.value:.3f} ({last.sample_size} posts)")
    
    print(f"\n📈 Day Entropy Trend: {len(trends['day_entropy_trend'])} windows")
    
    print(f"\n📈 Variance Trend: {len(trends['variance_trend'])} windows")
    
    # Cadence shifts
    if trends['hour_entropy_shifts']:
        print(f"\n⏰ Hour Entropy Shifts Detected: {len(trends['hour_entropy_shifts'])}")
        for shift in trends['hour_entropy_shifts'][:3]:
            print(f"  • {shift['direction']}: {shift['previous_value']:.3f} → {shift['current_value']:.3f} ({shift['relative_change']*100:.1f}%)")
    print()
    
    # JSON output example
    print("-" * 70)
    print("JSON OUTPUT SAMPLE")
    print("-" * 70)
    
    # Build structured output
    output = {
        "metadata": {
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
            "platform": "instagram",
            "account_id": "demo_account",
            "post_count": len(valid_posts),
        },
        "metrics": {
            name: {
                "value": result.value,
                "unit": result.unit,
                "sample_size": result.sample_size,
                "suppressed": result.suppressed,
                "warning": result.warning,
            }
            for name, result in metrics.items()
        },
        "trends": {
            "window_config": trends["window_config"],
            "hour_entropy_windows": len(trends["hour_entropy_trend"]),
            "variance_windows": len(trends["variance_trend"]),
            "detected_shifts": {
                "hour_entropy": len(trends["hour_entropy_shifts"]),
                "day_entropy": len(trends["day_entropy_shifts"]),
                "variance": len(trends["variance_shifts"]),
            }
        }
    }
    
    print(json.dumps(output, indent=2, default=str))


if __name__ == "__main__":
    main()
