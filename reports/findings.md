# Zippto Night Owl — Business Findings

## Executive Summary

Night delivery has meaningful customer demand, but current night operations
are loss-making on a contribution-per-order basis.

- Total delivered orders across 16 weeks: 316,981
- Night share since launch: 16.89%
- Day contribution per order: Rs 94.88
- Night contribution per order: Rs -24.36
- Night repeat rate: 85.72%
- Free-delivery experiment observed lift: 14.85%

## 1. Official Answers to the 12 Business Questions

### Q1. Delivered orders
316,981 delivered orders across all 16 weeks after cleaning.

### Q2. Net GMV by city since launch
Net GMV = delivered GMV plus linked negative refund GMV.

| Rank | City | Net GMV (INR) |
|---:|---|---:|
| 1 | Bengaluru | 32,123,771.74 |
| 2 | Mumbai | 29,164,027.49 |
| 3 | Gurugram | 17,017,372.66 |
| 4 | Hyderabad | 16,815,852.52 |

### Q3. Night order share
16.89% of delivered orders since launch were night orders.

Official night definition: orders placed from 00:00 through 04:59 IST.

### Q4. Average order value

| Period | Average GMV (INR) |
|---|---:|
| Day | 575.30 |
| Night | 475.08 |

### Q5. On-time delivery rate

| Period | On-time rate |
|---|---:|
| Day | 66.58% |
| Night | 80.31% |

Night orders had a higher on-time rate in this dataset.

### Q6. Contribution margin per delivered order

| Period | Contribution per order (INR) |
|---|---:|
| Day | 94.88 |
| Night | -24.36 |

Night contribution includes rider costs, packaging, refund gross-margin
adjustments, and night-enabled store costs, including store-nights with
zero orders.

### Q7. City with worst night contribution
Hyderabad had the most negative night contribution per order:
INR -54.67 per night order.

Other cities:
- Gurugram: INR -53.49
- Mumbai: INR -12.34
- Bengaluru: INR -4.69

### Q8. Night repeat rate
85.72% of customers with at least one night order placed two or more
delivered night orders.

### Q9. Refund rate

| Period | Refunded GMV / Delivered GMV |
|---|---:|
| Day | 1.81% |
| Night | 2.72% |

### Q10. Duplicate rows removed
3,702 duplicate order rows were removed during cleaning.

### Q11. Raw UTC-stamped timestamps
102,224 raw order rows had timestamps ending in Z, indicating UTC.

Legacy POS timestamps were converted to IST during cleaning.

### Q12. Free-delivery experiment

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Orders per assigned user | 0.65013 | 0.74671 |

Observed relative lift: +14.85%.

95% bootstrap confidence interval for relative lift:
+10.06% to +19.73%.

Welch t-statistic: 6.3914.
The difference is statistically significant at the 5% level.

See experiment_validation.md for assignment and validation limitations.

## 2. Key Business Interpretation

1. Night delivery has demonstrated demand, representing 16.89% of
   delivered orders since launch.
2. Night orders have a higher on-time rate than day orders.
3. Night average order value is lower than day average order value.
4. Night refund rate is higher than day refund rate.
5. Night contribution is negative after allocating the full night
   store operating cost.
6. Hyderabad and Gurugram have the weakest city-level night economics.
7. Repeat ordering is strong among customers who have tried night delivery.
8. The free-delivery group recorded higher night orders per assigned user.

## 3. Methodology and Definitions

- Night: order creation from 00:00 to 04:59 IST.
- Launch date: 28 September 2026.
- Since launch: original orders created on or after launch date.
- Delivered orders only are used for order-level operating metrics.
- Refunds are separate negative records linked to original orders.
- Refunds are attributed to the original order's city and time period.
- Net revenue uses the specified 22% gross margin on GMV after discounts,
  plus delivery fees.
- Rider costs use the hourly cost schedule.
- Packaging cost: INR 7 per delivered order.
- Night store cost: INR 2,300 per night per night-enabled store.
- 16 stores were night-enabled.
- The analysis covers 56 calendar nights from 28 September through
  22 November 2026.

## 4. Experiment Limitations

The two experiment groups were assigned on 28 September 2026.
Their city distributions were broadly similar.

Both groups had zero pre-launch night orders because night delivery
had not launched before assignment. This does not provide a useful
statistical baseline balance test.

The observed +14.85% lift is statistically significant, but similar
city mix alone does not prove random assignment or equal treatment
exposure. Until experiment design records confirm these conditions,
the result should be described as an observed treatment-group lift,
not definitive causal proof.

## 5. Source Files

- reports/analysis/official_12_answers.csv
- reports/analysis/official_net_gmv_by_city.csv
- reports/analysis/official_contribution_margin.csv
- reports/analysis/official_night_city_contribution.csv
- reports/analysis/official_experiment_results.csv
- reports/experiment_validation.md

## 6. AI Assistance and Human Verification

### Where AI helped
AI assistance was used during project development to support Python and Streamlit code review, dashboard presentation, documentation, and interpretation of business findings.

### How the work was checked
AI-assisted outputs were not treated as authoritative. Business metrics were checked against the cleaned datasets and generated analysis CSV files. Data-cleaning counts, contribution calculations, experiment statistics, and dashboard outputs were reviewed against the project code and source data.

### One limitation identified
During the final audit, a mismatch was identified in the night-order definition. The original business brief describes night hours as 00:00 to 04:00 IST, while the analysis code classifies the full 04:00 hour, through 04:59, as night. This requires confirmation against the intended business definition before the results can be considered fully aligned with the brief.

### Human judgment
AI assistance supported the work, but final decisions about metric definitions, financial interpretation, experiment limitations, and business recommendations require human review and validation.