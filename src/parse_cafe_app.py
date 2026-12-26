"""
Turn my café app account history into daily counts of purchases.

Input:
    data/raw/cafe_app/eslab_account_history.csv   transcribed from 50 app screenshots
                                                   (validated, see README section 4.5)

Output:
    data/processed/cafe_app_daily.csv             one row per day, counts only (public)

Only "spending" rows are purchases. Top-ups and reward points are not visits.
The app records a purchase no matter whose card loaded the balance, so it also
catches visits that my own bank statement misses.
"""

import pandas as pd

INPUT_FILE = "data/raw/cafe_app/eslab_account_history.csv"
OUTPUT_FILE = "data/processed/cafe_app_daily.csv"

history = pd.read_csv(INPUT_FILE)
purchases = history[history["transaction_type"] == "spending"].copy()
purchases["date"] = pd.to_datetime(purchases["date"]).dt.date
print(f"Purchases in the app: {len(purchases)}")

daily = purchases.groupby("date").size().rename("cafe_app_purchases").to_frame()

# Every day between the first and the last purchase, so a day without a purchase becomes 0.
# (Days before the app history starts stay missing when the sources are merged.)
all_days = pd.date_range(min(daily.index), max(daily.index), freq="D").date
daily = daily.reindex(all_days, fill_value=0)
daily.index.name = "date"
daily.to_csv(OUTPUT_FILE)

print(f"Saved {OUTPUT_FILE}: {len(daily)} days, {(daily['cafe_app_purchases'] > 0).sum()} days with a purchase")
