"""
Turn my iPhone Photos metadata into daily counts of photos I took.

Input:
    data/raw/photos/photos_metadata.json   exported with `osxphotos query --json`
                                           (contains locations and people, so private)

Output:
    data/processed/photos_daily.csv        one row per day, counts only (public)

Not everything in my Photos library was taken by me:
    - items from shared albums belong to my friends -> removed
    - pictures without camera information are saved images (from WhatsApp,
      the internet, ...) -> removed, except screenshots
So a "camera photo" is a photo taken with my iPhone camera, not from a shared album.
I only use the date and the type of each item, never locations or people.
"""

import json

import pandas as pd

INPUT_FILE = "data/raw/photos/photos_metadata.json"
OUTPUT_FILE = "data/processed/photos_daily.csv"
TIMEZONE = "Europe/Istanbul"

with open(INPUT_FILE, encoding="utf-8") as f:
    library = json.load(f)

# 1. Keep only the fields I need (date + type), nothing personal
rows = []
for item in library:
    exif = item.get("exif_info") or {}
    rows.append({
        "timestamp": item["date"],
        "is_photo": item["isphoto"],
        "is_video": item["ismovie"],
        "is_screenshot": item["screenshot"],
        "is_selfie": item["selfie"],
        "from_shared_album": item["shared"],
        "taken_with_iphone": str(exif.get("camera_make") or "").lower().startswith("apple"),
    })
items = pd.DataFrame(rows)
print(f"Library items: {len(items)}")

# 2. Remove friends' photos from shared albums
items = items[~items["from_shared_album"]]

# 3. Give every item one type
items["type"] = None
taken = items["taken_with_iphone"] & ~items["is_screenshot"]
items.loc[taken & items["is_photo"] & ~items["is_selfie"], "type"] = "camera_photos"
items.loc[taken & items["is_photo"] & items["is_selfie"], "type"] = "selfies"
items.loc[taken & items["is_video"], "type"] = "camera_videos"
items.loc[items["is_screenshot"], "type"] = "screenshots"
items = items.dropna(subset=["type"])        # saved images from other sources
print(items["type"].value_counts().to_string())

# 4. Date in Turkey time, then count per day and type
items["timestamp"] = pd.to_datetime(items["timestamp"], utc=True, format="ISO8601").dt.tz_convert(TIMEZONE)
items["date"] = items["timestamp"].dt.date
daily = pd.crosstab(items["date"], items["type"])
daily = daily.reindex(columns=["camera_photos", "selfies", "camera_videos", "screenshots"], fill_value=0)

# 5. One row for every day, so a day without photos becomes 0
all_days = pd.date_range(min(items["date"]), max(items["date"]), freq="D").date
daily = daily.reindex(all_days, fill_value=0)
daily.index.name = "date"
daily.to_csv(OUTPUT_FILE)

print(f"Saved {OUTPUT_FILE}: {len(daily)} days ({daily.index.min()} to {daily.index.max()})")
