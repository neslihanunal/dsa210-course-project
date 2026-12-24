"""
Turn my YouTube watch history into daily counts.

Input:
    data/raw/youtube/Takeout/YouTube and YouTube Music/history/watch-history.json
    (Google Takeout, JSON format)

Output:
    data/processed/youtube_daily.csv   one row per day, counts only (public)

YouTube videos and YouTube Music plays are counted separately, because music
is mostly background listening while videos are actual screen time.

When my watch history was turned off, YouTube recorded nothing. Those days
are not "0 videos", they are missing. I treat every run of at least
MIN_GAP_DAYS days in a row with nothing recorded as missing (empty in the CSV).
"""

import json

import pandas as pd

INPUT_FILE = "data/raw/youtube/Takeout/YouTube and YouTube Music/history/watch-history.json"
OUTPUT_FILE = "data/processed/youtube_daily.csv"
TIMEZONE = "Europe/Istanbul"
MIN_GAP_DAYS = 7

with open(INPUT_FILE, encoding="utf-8") as f:
    history = json.load(f)

# 1. One row per watched item: time and whether it was YouTube or YouTube Music
items = pd.DataFrame({
    "timestamp": [item.get("time") for item in history],
    "service": [item.get("header") for item in history],
})
items = items.dropna()
items["timestamp"] = pd.to_datetime(items["timestamp"], utc=True, format="ISO8601").dt.tz_convert(TIMEZONE)
items["date"] = items["timestamp"].dt.date
print(items["service"].value_counts().to_string())

# 2. Count per day
daily = pd.crosstab(items["date"], items["service"])
daily = daily.reindex(columns=["YouTube", "YouTube Music"], fill_value=0)
daily.columns = ["youtube_videos", "youtube_music"]

# 3. One row for every day
all_days = pd.date_range(min(items["date"]), max(items["date"]), freq="D").date
daily = daily.reindex(all_days, fill_value=0)
daily.index.name = "date"

# 4. Long runs of days with nothing recorded = history was off -> missing
empty = (daily.sum(axis=1) == 0)
run_id = (empty != empty.shift()).cumsum()            # a new id every time empty/non-empty switches
run_length = empty.groupby(run_id).transform("size")
history_off = empty & (run_length >= MIN_GAP_DAYS)
daily = daily.astype("Int64")                       # integer column that can also hold "missing"
daily.loc[history_off, :] = pd.NA

for _, days in daily[history_off].groupby(run_id[history_off]):
    print(f"History off (missing): {days.index.min()} to {days.index.max()} ({len(days)} days)")

daily.to_csv(OUTPUT_FILE)
print(f"Saved {OUTPUT_FILE}: {len(daily)} days ({daily.index.min()} to {daily.index.max()})")
