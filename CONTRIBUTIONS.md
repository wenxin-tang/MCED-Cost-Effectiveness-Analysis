# Individual Contribution — Xinyi Fan

**GitHub:** [XYFan1025](https://github.com/XYFan1025)

## Final Python files

- [cost.py](./cost.py) — screening, diagnostic workup, and treatment costs.
- [survival.py](./survival.py) — post-diagnosis survival.
- [health.py](./health.py) — life-years and quality-adjusted life-years.
- [cost_effectiveness.py](./cost_effectiveness.py) — incremental cost-effectiveness.

## Parameter loading and validation

I contributed the initial CSV parameter loader and input validation. The loader reads numeric model inputs and checks for missing required parameters, invalid probabilities, negative costs, and duplicate parameter names. This contribution was merged into `main` earlier in the project. [Pull Request #4](https://github.com/wenxin-tang/MCED-Cost-Effectiveness-Analysis/pull/4)

## Cost and health outcomes review

I reviewed four modules covering costs (`cost.py`), post-diagnosis survival (`survival.py`), life-years and quality-adjusted life-years (`health.py`), and incremental cost-effectiveness (`cost_effectiveness.py`). The linked commit groups the four files copied from `main` for easy reference. [Four-module commit](https://github.com/wenxin-tang/MCED-Cost-Effectiveness-Analysis/commit/a75a5ded39d300eaef4348fead6baa8fb19506e8)

## Full project and run instructions

[Team repository on `main`](https://github.com/wenxin-tang/MCED-Cost-Effectiveness-Analysis/tree/main)
