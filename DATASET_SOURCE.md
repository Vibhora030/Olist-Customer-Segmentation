# Dataset Source Documentation

## Source
- **Name:** Brazilian E-Commerce Public Dataset by Olist
- **Publisher:** Olist (Brazilian marketplace integrator), released publicly in 2018
- **Primary copy used:** Olist's official GitHub repository, https://github.com/olist/work-at-olist-data (folder `datasets/`, commit `d9e4980`). **Licence: MIT.**
- **Same data on Kaggle:** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce (CC BY-NC-SA 4.0). We checked that the row counts of every table match the Kaggle version.
- **Date accessed:** 2 December 2026
- **Files used (in `data/raw/`, left unmodified):**

| File | Rows | What it holds |
|---|---|---|
| `olist_orders_dataset.csv` | 99,441 | one row per order: status, purchase / approval / carrier / delivery / estimated-delivery timestamps |
| `olist_order_items_dataset.csv` | 112,650 | one row per item in an order: product, seller, price, freight |
| `olist_order_payments_dataset.csv` | 103,886 | payment type, number of instalments, value (an order can have several payments) |
| `olist_order_reviews_dataset.csv` | 99,224 | review score (1–5), optional comment, dates |
| `olist_customers_dataset.csv` | 99,441 | `customer_id` (per order), `customer_unique_id` (per person), zip prefix, city, state |
| `olist_products_dataset.csv` | 32,951 | product category (Portuguese), dimensions, photos |
| `olist_sellers_dataset.csv` | 3,095 | seller location |
| `product_category_name_translation.csv` | 71 | Portuguese → English category names |

`olist_geolocation_dataset.csv` (1M rows of zip-code coordinates) is part of the release but was not needed and is not included here.

## Description
Real, anonymised orders placed on Brazilian marketplaces through Olist between **September 2016 and October 2018**. Company and partner names are replaced, and Olist describes the release as a sample of its data. Values are in Brazilian reais (R$).

## Data-quality issues found (Notebook Section 2)
- 1,234 cancelled or unavailable orders, plus 1,729 orders not yet delivered (shipped, invoiced, processing, created, approved).
- Missing values:
  - delivery date: 2,965 orders, mostly non-delivered
  - approval date: 160 orders
  - product category: 610 products
  - review title: 88% of reviews; review message: 59%
- 551 orders with more than one review, and 814 duplicated review IDs.
- 768 orders with no review; 1 order with no payment row; a few payments with 0 instalments.
- `customer_id` is generated per order; the real customer is `customer_unique_id` (96,096 people).
- Sparse months at both ends of the window: Sep–Dec 2016 and Sep–Oct 2018.

## Preprocessing applied before analysis
All steps are in `Olist_Customer_Segmentation.ipynb`, run in this order:

| Step | Rule | Orders removed | Orders remaining |
|---|---|---|---|
| 0 | Raw orders | – | 99,441 |
| 1 | Drop `canceled` and `unavailable` orders | 1,234 | 98,207 |
| 2 | Keep `delivered` orders only (drop unfinished ones) | 1,729 | 96,478 |
| 3 | Drop delivered orders with no delivery date | 8 | 96,470 |
| 4 | Drop orders with no item lines | 0 | 96,470 |
| 5 | Keep purchases from 1 Jan 2017 to 31 Aug 2018 (complete months) | 267 | **96,203** |

Then, to build the clean order table:
- **Order value** = sum of item prices + freight. We use this instead of the payment total because it reconciles for 99.7% of orders and it excludes instalment interest.
- **Reviews:** we keep the latest answered review per order. The 0.7% of orders with no review get the **median score (5)**, and a `review_missing` flag records which ones were imputed. We checked that these customers are spread across segments and are not concentrated in any one of them.
- **Category:** missing categories are labelled `unknown`; names are translated to English.
- **Instalments:** values of 0 are set to 1. The one order with no payment row gets 1 instalment.
- **Derived order fields:** `delivery_days` (purchase → delivery), `days_vs_promise` (delivery − estimated date) and `late` (`days_vs_promise` > 0).

**Customer-level features**, built per `customer_unique_id` with a snapshot date of 1 September 2018: Recency, Frequency, Monetary, AvgReview, DaysVsPromise, Installments, plus DeliveryDays, LateShare and FreightShare for profiling.

For modelling, Frequency and Monetary are log1p-transformed, DaysVsPromise is winsorised at its 1st and 99th percentiles (−34.2 and +18.9 days), and all features are standardised. The result is 93,096 customers, saved to `data/processed/customer_segments.csv`.

## Notes and caveats
- No cost, margin, marketing, browsing or competitor data, so "value" means revenue.
- Reviews are self-selected and mix product, seller and delivery quality.
- Revenue is concentrated in the South-East; São Paulo alone accounts for 37%.

## Citation (APA 7th)
Olist, & Sionek, A. (2018). *Brazilian e-commerce public dataset by Olist* [Data set]. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Olist. (2019). *work-at-olist-data* [Data set and repository]. GitHub. https://github.com/olist/work-at-olist-data
