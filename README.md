# Replication: Cost-Effectiveness of Diabetic Retinopathy Screening in India

## Overview
This repository is an **educational replication** of the cost-effectiveness
analysis (CEA) by Purohit et al. (2025), which evaluated annual diabetic
retinopathy (DR) screening strategies at primary health centres (PHCs) in
India under the Ayushman Bharat programme.

> Purohit N, Gupta PC, Buttan S, Chauhan AS, Choudhury RK, Gupta V, Kotwal A,
> Prinja S. Optimizing Diabetic Retinopathy Screening at Primary Health
> Centres in India: A Cost-Effectiveness Analysis. **PharmacoEconomics-Open.
> 2025;9(4):627-638.** doi:10.1007/s41669-025-00572-4 (open access)
>
> Original open-access Excel model: https://osf.io/ps6br/

This is **not** the authors' official code. It is an independent, simplified
reimplementation built for learning health economic modeling.

## Study Question (original paper)
Which model of annual population-based DR screening at PHCs - face-to-face,
tele-supported, or AI-supported, and in which target group - is
cost-effective compared with usual care in India?

## Original Paper's Methods
- Decision tree + Markov model built in MS Excel
- Cohort: 1,000 diabetic patients aged 45 years; 1-year cycles; lifetime horizon
- Perspective: abridged societal; 3% annual discounting
- WTP threshold: 1x GDP per capita (INR 171,498 / US$2,182)
- Parameters from SN-DREAMS, UKPDS, SRS life tables, National Health System
  Cost Database of India, and primary EQ-5D-5L utility data (n=300)

## This Replication
A **simplified 4-state Markov cohort model** in Python:

```
no DR --> vision-threatening DR (VTDR) --> blindness --> death (absorbing)
```

- **Strategies compared**: usual care (10% opportunistic diagnosis) vs
  annual tele-supported screening in diabetics with >=5 years disease
  duration (the paper's most cost-effective strategy)
- **Treatment fraction** (decision-tree part, simplified):
  - Usual care: 10% x (1-44% loss to dx) x (1-27.5% loss to tx) = ~4.7%
  - Tele-screening: 75% coverage x 90% sensitivity x (1-44%) x (1-27.5%) = ~31.5%
- Progression to blindness: 20%/yr untreated vs 2%/yr treated (aggregated;
  see Limitations)
- Discounting 3%; all parameters in `data/inputs.csv` with sources

## Replication Results vs. Published Values

| Outcome | Published (Purohit et al. 2025) | This replication | Agreement |
|---|---|---|---|
| Usual care: QALYs per person | 11.799 | 12.19 | ~3% high |
| Usual care: cost per person | US$105 | US$115 | ~10% high |
| Tele >=5y: QALYs per person | 12.075 | 12.24 | ~1% high |
| Tele >=5y: cost per person | US$227 | US$174 | ~23% low |
| ICER (tele >=5y vs usual care) | US$730/QALY | US$1,204/QALY | Same order; both < WTP |
| Blindness years averted | 0.105-0.145 | 0.135 | Within range |
| Conclusion | Cost-effective (< US$2,182/QALY) | Cost-effective | **Matches** |

The replication reproduces the paper's **directional conclusion**: annual
tele-supported DR screening is cost-effective at India's GDP-per-capita
threshold, driven by blindness averted through early treatment.

## Why the numbers differ
- **Aggregated states**: the original model tracks NPDR, PDR, and macular
  edema separately with state-specific utilities and treatments; this
  replication collapses them into a single VTDR state.
- **Progression rate calibration**: the published 9%/yr untreated
  progression applies to STDR only; the aggregated DR state here requires a
  higher effective rate (20%) to reproduce population-level blindness.
- **Simplified costs**: treatment costs (PRP, anti-VEGF, vitrectomy) are
  collapsed into flat annual state costs rather than procedure-level costing.
- **No PSA**: the original ran 999 Monte Carlo simulations; this
  replication is deterministic (base case only).

## Repository Structure
```
cea-replication-dr-screening/
├── README.md
├── code/
│   └── cea_model.py        # Simplified Markov replication (Python)
├── data/
│   └── inputs.csv          # All parameters with sources
└── results/
    └── replication_results.csv
```

## How to Run
Requires Python 3.8+ with pandas and numpy:
```
pip install pandas numpy
python code/cea_model.py
```

## Limitations
- Simplified model structure (4 states vs the original's ~6+ states with
  decision tree)
- Deterministic base case only - no probabilistic sensitivity analysis
- Utilities and some costs are calibrated aggregates, not the paper's
  original state-specific values
- Results are approximate and intended for educational purposes; policy
  conclusions should rely on the original publication

## Learning Outcomes
Building this replication demonstrates: Markov cohort tracing in Python,
discounting of costs and QALYs, ICER computation, calibration against
published results, and honest reporting of replication discrepancies.

## References
1. Purohit N, et al. PharmacoEconomics-Open. 2025;9(4):627-638.
   (Original study and open-access model at osf.io/ps6br)
2. ISPOR/CHEERS 2022 reporting guidelines.
3. Indian reference case for economic evaluations (Prinja et al.).

## Contact
Shreya Narayan - [add email / ORCID]
