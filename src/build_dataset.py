"""
Merge all daily sources and my life events into one table: one row per day.

Input (all in data/processed/, plus data/life_events.csv):
    ai_daily.csv, whatsapp_daily.csv, bank_daily.csv, photos_daily.csv,
    youtube_daily.csv, cafe_app_daily.csv, life_events.csv

Output:
    data/processed/daily_dataset.csv   the table every analysis notebook uses

Analysis window: 1 December 2024 to 30 November 2026 (730 days).
It starts when my bank statement starts and ends with my last exports, so
AI, WhatsApp, bank and YouTube data exist for every day in the window.
Photos are only used from 1 January 2025 (see README, Limitations), and the
café app only from its first purchase; earlier days are left missing.
"""

import pandas as pd

PROCESSED = "data/processed"
START, END = "2024-12-01", "2026-11-30"
PHOTOS_START = "2025-01-01"


def load(name):
    """Read one daily file with the date as index."""
    return pd.read_csv(f"{PROCESSED}/{name}", parse_dates=["date"], index_col="date")


# 1. One row per day in the analysis window, then join every source onto it
days = pd.DataFrame(index=pd.date_range(START, END, freq="D", name="date"))
data = (days
        .join(load("ai_daily.csv"))
        .join(load("whatsapp_daily.csv"))
        .join(load("bank_daily.csv"))
        .join(load("photos_daily.csv"))
        .join(load("youtube_daily.csv"))
        .join(load("cafe_app_daily.csv")))

# 2. Photos before 2025 are mostly deleted, so they are missing, not zero
photo_cols = ["camera_photos", "selfies", "camera_videos", "screenshots"]
data.loc[data.index < PHOTOS_START, photo_cols] = None

# 3. Total AI usage = ChatGPT + Claude + Instinct (the AI chatbot inside WhatsApp)
data = data.rename(columns={"ai_msgs": "ai_msgs_web"})
data["ai_msgs"] = data["chatgpt_msgs"] + data["claude_msgs"] + data["ai_instinct_msgs"]

# 4. Simple yes/no features of the day
data["out_day"] = (data["bank_out_purchases"] > 0).astype(int)
data["campus_day"] = (data["bank_campus_food"] > 0).astype(int)
data["delivery_day"] = (data["bank_delivery_online"] > 0).astype(int)
# a café day if the bank OR the café app shows a coffee purchase
data["cafe_day"] = ((data["bank_cafe"] > 0) | (data["cafe_app_purchases"].fillna(0) > 0)).astype(int)

# 5. Calendar features
data["weekday"] = data.index.day_of_week         # 0 = Monday ... 6 = Sunday
data["is_weekend"] = (data["weekday"] >= 5).astype(int)
data["month"] = data.index.to_period("M").astype(str)

# 6. Life events: a 0/1 column per event type, 1 on every day inside the event
events = pd.read_csv("data/life_events.csv", parse_dates=["start", "end"])
for event_type in events["type"].unique():
    data[event_type] = 0
    for _, event in events[events["type"] == event_type].iterrows():
        data.loc[event["start"]:event["end"], event_type] = 1

data.to_csv(f"{PROCESSED}/daily_dataset.csv")

print(f"Saved {PROCESSED}/daily_dataset.csv: {len(data)} days x {data.shape[1]} columns")
print(f"Window: {data.index.min().date()} to {data.index.max().date()}")
print("\nMissing values per column (only columns with any):")
print(data.isna().sum()[lambda s: s > 0].to_string())
