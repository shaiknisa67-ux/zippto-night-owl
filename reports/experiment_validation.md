# Experiment Validation — Zippto Night Owl

## Assignment
- Total assigned users: 42,000
- Free-delivery group: 21,098
- Control group: 20,902
- Assignment date: 28 September 2026

## City balance
| City | Control | Free delivery |
|---|---:|---:|
| Bengaluru | 34.1% | 34.4% |
| Gurugram | 18.2% | 17.7% |
| Hyderabad | 17.8% | 17.7% |
| Mumbai | 29.9% | 30.3% |

City composition is broadly similar across both groups.

## Pre-launch baseline
Both groups had zero pre-launch night orders because night delivery had not yet launched. A statistical balance test is not informative because both groups have zero variance.

## Post-launch outcome
| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Night orders per assigned user | 0.65013 | 0.74671 |

- Absolute difference: +0.09658 orders per assigned user
- Relative lift: +14.85%
- 95% bootstrap confidence interval: +10.06% to +19.73%
- Welch t-statistic: 6.3914
- Statistically significant at the 5% level.

## Interpretation and limitations
The free-delivery group recorded a statistically significant higher number of night orders per assigned user.

The similar city mix is reassuring but does not prove random assignment. Pre-launch night-order balance cannot be tested because both groups had zero night orders.

Until randomization, eligibility, and consistent treatment exposure are confirmed, describe this as an observed treatment-group lift rather than definitive causal proof.

## Source files
- reports/analysis/experiment_user_level.csv
- reports/analysis/experiment_statistical_validation.csv
- reports/analysis/official_experiment_results.csv
