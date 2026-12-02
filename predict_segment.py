"""Score a new customer with the saved segmentation model.

Usage (from the repository root):
    python predict_segment.py                      # scores the three demo customers
    python predict_segment.py 40 1 900 5 -9 10     # Recency Frequency Monetary AvgReview DaysVsPromise Installments
"""
import json
import sys

import joblib
import pandas as pd

FEATURES = ["Recency", "Frequency", "Monetary", "AvgReview", "DaysVsPromise", "Installments"]

model = joblib.load("models/olist_segmentation_pipeline.joblib")
meta = json.load(open("models/model_metadata.json"))
names = meta["segments"]

if len(sys.argv) == 7:
    customers = pd.DataFrame([dict(zip(FEATURES, map(float, sys.argv[1:])))])
    customers.insert(0, "name", "command-line customer")
else:
    customers = pd.read_csv("demo/demo_test_customers.csv")[["name"] + FEATURES]

customers["segment"] = [names[str(c)] for c in model.predict(customers[FEATURES])]
for _, row in customers.iterrows():
    print(f"\n{row['name']}")
    print("  inputs :", {f: row[f] for f in FEATURES})
    print("  segment:", row["segment"])
    print("  action :", meta["actions"][row["segment"]])
