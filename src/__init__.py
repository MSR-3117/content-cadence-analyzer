"""
Content Cadence Entropy Analyzer

A deterministic observability system that surfaces temporal rigidity,
variance collapse, and cadence predictability in posting behavior.

This system is descriptive only. It does not:
- Recommend posting times
- Optimize schedules
- Predict performance
- Analyze content
"""

__version__ = "0.1.0"

from .analyzer import CadenceAnalyzer, analyze

__all__ = ["CadenceAnalyzer", "analyze", "__version__"]
