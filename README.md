# Who Comes Back? Customer Segmentation of a Brazilian Online Marketplace

Data Science & AI, Assignment 2 (Group Portfolio), **Option C: Identifying Patterns in Global E-Commerce Sales**

**Team:** Vibhor Agarwal (BMT28096) · Ansh Narayan Gupta (BMT28010)

## Overview
We take the public **Olist Brazilian E-Commerce** dataset: about 100k orders placed between 2016 and 2018, spread over 8 linked tables. We clean it, build one row per real customer, and segment customers with **K-Means**.

Classic RFM (Recency, Frequency, Monetary) struggles here because **97% of customers bought only once**. So we add three customer-experience variables that this dataset records and most retail datasets do not:
- average **review score**
- **days delivered before or after the promised date**
- number of **payment instalments**

The result is five segments, each tied to a different business action.

## Main results
| Item | Value |
|---|---|
| Raw orders → clean delivered orders | 99,441 → 96,203 (Jan 2017 to Aug 2018) |
| Real customers (`customer_unique_id`) | 93,096 |
| Revenue covered (items + freight) | R$15.38M |
| Customers who ever bought twice | 3.0% |
| Late deliveries | 8.1% of orders; 67% of orders more than 7 days late are rated 1★ |
| Final model | 6 features → log/clip → StandardScaler → K-Means, k = 5 |
| Silhouette (k = 5) | 0.23 (moderate; RFM-only scores 0.35–0.37 but cannot see service failures) |
| Stability | mean ARI 0.99 over 10 seeds; 0.99 on 80% bootstrap samples; 0.96 without top-1% spenders |

| Segment | % customers | % revenue | What defines it | Action |
|---|---|---|---|---|
| Big-Ticket Instalment Buyers | 15% | 34% | median spend R$236, 8 instalments | Protect: interest-free instalments, delivery promise |
| Recent Happy One-Timers | 40% | 28% | bought about 4 months ago, 4.65★ | Convert: second-purchase offer within 30–60 days |
| Dormant Happy One-Timers | 29% | 20% | satisfied, but over a year ago | Reactivate cheaply (owned channels only) |
| Let-Down Customers | 13% | 13% | 1.5★, 38% of orders late | Recover: apology + voucher; fix late routes |
| Repeat Loyalists | 3% | 6% | 2+ orders, about 2x spend | Reward, and find look-alikes |

These are **descriptive** patterns in one marketplace's 2017–2018 data. They are not causal claims, and revenue is not profit.

## Repository layout
```
.
├── README.md
├── DATASET_SOURCE.md                    data source, licence, access date, preprocessing steps
├── requirements.txt
├── Olist_Customer_Segmentation.ipynb    full workflow, all outputs saved
├── predict_segment.py                   score a new customer from the command line
├── data/
│   ├── raw/                             the 8 Olist CSV files used (unmodified)
│   └── processed/customer_segments.csv  one row per customer: features + segment
├── models/
│   ├── olist_segmentation_pipeline.joblib   trained scikit-learn Pipeline (best model)
│   ├── segment_names.json               cluster number -> segment name
│   └── model_metadata.json              features, k, seed, clip limits, actions, versions
├── figures/                             the 12 charts produced by the notebook (PNG)
└── demo/demo_test_customers.csv         three test customers and their predicted segments
```

## How to run
1. Install Python 3.11 or later, then run `pip install -r requirements.txt`.
2. The raw CSVs are already in `data/raw/`. To re-download them, see `DATASET_SOURCE.md`.
3. From the repository root, run `jupyter notebook Olist_Customer_Segmentation.ipynb` and choose *Run All* (about 1 minute).
   Alternatively, run `jupyter nbconvert --to notebook --execute --inplace Olist_Customer_Segmentation.ipynb`.
   This rebuilds every figure, the model and the processed customer table. The random seed is 42 throughout.

The saved notebook already shows all its outputs, so you can read it without running anything.

## Score a new customer
```bash
python predict_segment.py                         # the three demo customers
python predict_segment.py 40 1 900 5 -9 10        # Recency Frequency Monetary AvgReview DaysVsPromise Installments
```
Or in Python:
```python
import joblib, json, pandas as pd
model = joblib.load("models/olist_segmentation_pipeline.joblib")
names = json.load(open("models/segment_names.json"))
c = pd.DataFrame([{"Recency": 60, "Frequency": 1, "Monetary": 120, "AvgReview": 1, "DaysVsPromise": 12, "Installments": 2}])
print(names[str(model.predict(c)[0])])   # -> Let-Down Customers
```
Feature units: Recency = days since last order (as of 1 Sep 2018); Monetary = R$ (items + freight); DaysVsPromise = days delivered after (+) or before (−) the promised date.
The model was saved with scikit-learn 1.9.1. Use the same version to avoid warnings.

## Method in short
Audit → order-level cleaning waterfall (cancellations, unfinished orders, missing dates, edge months) → one clean order table (latest review per order, median imputation of 0.7% missing reviews with a flag, `unknown` category) → EDA → customer features keyed on `customer_unique_id` → log1p + winsorising + standardising → compare K-Means on RFM vs. RFM + experience over k = 2–8 (elbow, silhouette, Davies–Bouldin) → k = 5 → name segments from profiles → stability checks (seeds, bootstrap, outliers, GMM) → repeat-rate analysis by first-order experience → export the pipeline.

## Limitations
- The 20-month window is short, and almost no repeat buying is visible.
- There is no margin, cost or marketing data, so "value" means revenue.
- There is no browsing data and no data on purchases made outside Olist.
- Reviews are self-selected.
- The public file is an anonymised sample.
- The clusters are moderately separated and describe behaviour without explaining it.

## Data and licence
Olist, & Sionek, A. (2018). *Brazilian e-commerce public dataset by Olist* [Data set]. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce. The files used are from Olist's official GitHub repository (MIT licence): https://github.com/olist/work-at-olist-data

The code was written for coursework. Please cite the dataset if you reuse it.
