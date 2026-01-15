#!/usr/bin/env python3
"""
Content Cadence Entropy Analyzer - CLI Entry Point

A deterministic analytics system that surfaces temporal rigidity,
variance collapse, and cadence predictability in posting behavior.

This is an observability tool, not a recommendation engine.
"""

import argparse
import json
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from core.validator import validate_batch
from output.reporter import generate_report, report_to_json, print_summary


def load_input_file(filepath: str) -> list[dict]:
    """
    Load timestamp data from a JSON file.
    
    Expected format:
    [
        {
            "timestamp": "2024-01-15T10:30:00Z",
            "platform": "linkedin",
            "account_id": "optional",
            "campaign_id": "optional"
        },
        ...
    ]
    """
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    if not isinstance(data, list):
        raise ValueError("Input file must contain a JSON array of records")
    
    return data


def main():
    parser = argparse.ArgumentParser(
        description="Content Cadence Entropy Analyzer - Temporal posting pattern analysis",
        epilog="This tool provides descriptive metrics only. No recommendations are made."
    )
    
    parser.add_argument(
        "input",
        help="Path to JSON file containing timestamp records"
    )
    
    parser.add_argument(
        "-o", "--output",
        help="Output file path (default: stdout)"
    )
    
    parser.add_argument(
        "--format",
        choices=["json", "summary"],
        default="json",
        help="Output format (default: json)"
    )
    
    parser.add_argument(
        "--window-days",
        type=int,
        default=30,
        help="Window size for trend analysis in days (default: 30)"
    )
    
    parser.add_argument(
        "--step-days",
        type=int,
        default=7,
        help="Step size for trend analysis in days (default: 7)"
    )
    
    parser.add_argument(
        "--account",
        help="Filter by account ID"
    )
    
    parser.add_argument(
        "--platform",
        choices=["linkedin", "instagram", "x"],
        help="Filter by platform"
    )
    
    args = parser.parse_args()
    
    # Load input data
    try:
        records = load_input_file(args.input)
    except FileNotFoundError:
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in input file: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Validate input
    valid_posts, errors = validate_batch(records)
    
    if errors:
        print(f"Warning: {len(errors)} validation errors:", file=sys.stderr)
        for error in errors[:5]:  # Show first 5 errors
            print(f"  - {error.field}: {error.message}", file=sys.stderr)
        if len(errors) > 5:
            print(f"  ... and {len(errors) - 5} more errors", file=sys.stderr)
    
    # Filter by account if specified
    if args.account:
        valid_posts = [p for p in valid_posts if p.account_id == args.account]
    
    # Filter by platform if specified
    if args.platform:
        from models.types import Platform
        platform_map = {"linkedin": Platform.LINKEDIN, "instagram": Platform.INSTAGRAM, "x": Platform.X}
        target_platform = platform_map.get(args.platform)
        valid_posts = [p for p in valid_posts if p.platform == target_platform]
    
    # Generate report
    report = generate_report(
        posts=valid_posts,
        account_id=args.account,
        window_days=args.window_days,
        step_days=args.step_days
    )
    
    # Format output
    if args.format == "json":
        output = report_to_json(report)
    else:
        output = print_summary(report)
    
    # Write output
    if args.output:
        with open(args.output, 'w') as f:
            f.write(output)
        print(f"Report written to: {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
