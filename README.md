
# 🌙 Zippto Night Owl
### Late-Night Delivery Business Intelligence & Analytics

An end-to-end business intelligence project analysing the financial performance, customer behaviour, city-level economics, and operational efficiency of late-night food delivery.

## 📌 Business Problem

Are late-night orders profitable?

This project evaluates whether late-night delivery operations create sustainable contribution margin and identifies opportunities to improve profitability without compromising customer experience.

## 🎯 Project Objectives

- Analyse revenue and Net GMV across cities.
- Compare day and night contribution margins.
- Evaluate city-level late-night profitability.
- Understand customer retention and refund behaviour.
- Assess free-delivery experiment results.
- Validate data quality and cleaning processes.
- Recommend actionable business decisions.

## 🛠️ Technology Stack

- Python
- Pandas
- Streamlit
- Plotly
- VS Code
- Git and GitHub

## 📊 Key Business Findings

| Metric | Result |
|---|---:|
| Delivered Orders | 316,981 |
| Night Order Share | 16.89% |
| Day Contribution / Order | ₹94.88 |
| Night Contribution / Order | -₹24.36 |
| Day Average Order Value | ₹575.30 |
| Night Average Order Value | ₹475.08 |
| Day On-Time Delivery | 66.58% |
| Night On-Time Delivery | 80.31% |
| Night Repeat Customer Rate | 85.72% |

## 🏙️ City-Level Night Economics

| City | Night Contribution / Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

Bengaluru is closest to night contribution break-even, while Hyderabad has the weakest night contribution per order.

## 🧪 Free-Delivery Experiment

The free-delivery group recorded an observed 14.85% higher number of night orders per assigned user compared with the control group.

This is an observed group difference. A causal interpretation requires confirmation of random assignment and consistent experiment exposure.

## 💡 Business Recommendations

1. **Improve Night Profitability:** Review rider costs, store operating costs, packaging and promotions.
2. **Prioritise City Economics:** Investigate Hyderabad and Gurugram first.
3. **Protect Customer Experience:** Maintain night delivery service quality while improving unit economics.
4. **Evaluate Promotions:** Measure incremental contribution margin, not just order growth.

## 📁 Project Structure

```text
zippto-night-owl/
│
├── app/
│   ├── Home.py
│   ├── pages/
│   │   ├── 1_Landing_Page.py
│   │   └── 2_Analytics_Dashboard.py
│   ├── dashboard_backup.py
│   └── dashboard_final_backup.py
│
├── data/
│   └── raw/
│
├── reports/
│   └── analysis/
│
├── .streamlit/
│   └── config.toml
│
└── README.md
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/shaiknisa67-ux/zippto-night-owl.git
```

### 2. Open the project folder

```bash
cd zippto-night-owl
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the dashboard

```bash
streamlit run app/Home.py
```

## 📅 Analysis Period

28 September 2026 – 22 November 2026

All order times are interpreted in Indian Standard Time (IST).

## 📌 Methodology Notes

- Night orders are orders placed between 00:00 and 04:59 IST.
- Since-launch analysis starts on 28 September 2026.
- Delivered orders are used for order economics.
- Refunds are treated as separate negative records linked to original orders.
- Contribution margin accounts for applicable discounts, rider costs, packaging and night store operating costs.
- Enabled store-night costs are included even when no orders occur.

## 👨‍💻 Project

**Zippto Night Owl — Business Intelligence Platform**

Built using Python, Streamlit, Pandas and Plotly.
