# Content Cadence Analyzer

A deterministic analytics tool for analyzing temporal metadata of content posting behavior. Surfaces metrics related to temporal rigidity, variance collapse, and cadence predictability.

## Overview

Content Cadence Analyzer is a **pure observability tool** — not a recommendation engine, optimizer, or AI system. It analyzes posting timestamps to compute statistical metrics that describe content publishing patterns.

## Features

- **Entropy Analysis**: Measures the predictability/randomness of posting intervals
- **Variance Tracking**: Detects variance collapse in posting cadence over time
- **Repetition Metrics**: Identifies repetitive temporal patterns
- **Trend Analysis**: Observes directional changes in posting behavior
- **Web Interface**: Interactive dashboard for visualizing metrics

## Installation

### Python Backend

```bash
pip install -r requirements.txt
```

### Web Interface

```bash
cd web
npm install
npm run dev
```

## Usage

```python
from src.analyzer import ContentAnalyzer

analyzer = ContentAnalyzer()
results = analyzer.analyze(timestamps)
```

See `examples/` for more usage patterns.

## Project Structure

```
├── src/              # Core Python analytics engine
│   ├── core/         # Metrics computation
│   ├── metrics/      # Individual metric implementations
│   └── analyzer.py   # Main analyzer interface
├── web/              # Next.js web interface
├── tests/            # Test suite
├── examples/         # Example usage
└── docs/             # Documentation (PLAN.md, ASSUMPTIONS.md, etc.)
```

## Documentation

- [PLAN.md](PLAN.md) - Project roadmap and architecture
- [ASSUMPTIONS.md](ASSUMPTIONS.md) - System assumptions and constraints
- [SECURITY.md](SECURITY.md) - Security considerations
- [PLAN_RISKS.md](PLAN_RISKS.md) - Risk assessment

## License

MIT
