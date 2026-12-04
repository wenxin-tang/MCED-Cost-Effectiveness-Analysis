# Cost-Effectiveness Analysis of Multi-Cancer Early Detection (MCED)

## Overview

This project develops a Python-based cohort simulation model to evaluate the cost-effectiveness of multi-cancer early detection (MCED) screening in addition to usual care.

The project approximately reconstructs the economic model described by Kansal et al. (2024) and extends it to investigate how baseline cancer risk influences the cost-effectiveness of MCED screening.

## Research Question

**How does baseline cancer risk influence the cost-effectiveness of MCED screening?**

## Model Features

- Cohort-based cancer incidence and mortality simulation
- Cancer-specific stage-shift and time-shift modeling
- MCED interception and true-positive estimation
- Overdiagnosis modeling
- Screening, diagnostic workup, and treatment cost estimation
- Life years and quality-adjusted life years
- Incremental cost-effectiveness analysis
- Baseline cancer risk scenario analysis
- Bisection-based cost-effectiveness threshold estimation

## Key Results

### Base-case Analysis

| Outcome | Usual Care | MCED + Usual Care |
|---|---:|---:|
| Discounted cost per person | $85,168.79 | $92,371.16 |
| Discounted life years | 18.84 | 18.99 |
| Discounted QALYs | 15.26 | 15.37 |

| Incremental Outcome | Result |
|---|---:|
| Incremental cost | $7,202.36 |
| Incremental LY | 0.1453 |
| Incremental QALY | 0.1113 |
| ICER | $64,697.67/QALY |

### Baseline Cancer Risk Analysis

![ICER by baseline cancer risk](docs/figures/risk_icer.png)

The simulation evaluates eight hypothetical cancer incidence scenarios ranging from 0.5 to 3.0 times the baseline incidence rates.

Under the current model assumptions, increasing baseline cancer incidence reduces incremental healthcare costs and increases incremental QALYs.

MCED screening becomes dominant in the 2.5-fold and 3.0-fold risk scenarios.

### Estimated Critical Risk Thresholds

| Economic Threshold | Estimated Risk Multiplier |
|---|---:|
| $150,000/QALY | 0.604 |
| $100,000/QALY | 0.785 |
| $50,000/QALY | 1.131 |
| Cost-saving boundary | 2.084 |

These thresholds represent conditional model-based estimates rather than clinically validated screening eligibility criteria.

## Installation

```bash
git clone https://github.com/wenxin-tang/MCED-Cost-Effectiveness-Analysis.git
cd MCED-Cost-Effectiveness-Analysis

python3 -m venv .venv
source .venv/bin/activate

python -m pip install matplotlib pytest
```

## Usage

Run the base-case simulation:

```bash
python main.py
```

Run the baseline cancer risk analysis:

```bash
python risk_analysis.py
```

Run all tests:

```bash
python -m pytest tests/ -v
```

## Testing and Computational Performance

- 23 unit tests passed.
- 20 integration tests passed.
- Eight risk scenarios evaluated.
- Four critical risk thresholds estimated.
- Average simulation time: approximately 2.72 seconds per risk scenario.
- Eight risk scenarios: approximately 21.74 seconds.
- Complete risk analysis runtime: approximately 144 seconds.

## Documentation

See the [Full Project Documentation](docs/documentation.md) for:

- Model assumptions and mathematical formulations
- Input data and parameter sources
- Computational implementation
- Economic and health outcomes
- Baseline cancer risk analysis
- Testing and computational complexity
- Implementation limitations and references

## Limitations

This project is an approximate reconstruction of published MCED economic models rather than an exact reproduction.

The risk analysis applies uniform incidence multipliers while holding other model parameters constant. Risk-specific competing mortality, cancer progression, and comorbidities are not explicitly modeled.

The results are intended for academic and computational research and should not be interpreted as clinical screening recommendations.