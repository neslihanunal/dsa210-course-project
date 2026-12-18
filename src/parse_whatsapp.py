"""
Parse my WhatsApp chat exports into daily message counts.

Input:
    data/raw/whatsapp/*.zip             one export per chat (each zip has a _chat.txt)
    data/raw/whatsapp/chat_labels.csv   my label for every chat (chat_id, category, chat_type)

Output:
    data/processed/whatsapp_daily.csv            one row per day, counts only (public)
    data/raw/whatsapp/whatsapp_daily_by_chat.csv one row per day and chat (private,
                                                 used later for robustness checks)

I only count messages that I sent, because I do not control how much other
people write. Names and message text never leave data/raw/.
"""

import glob
import os
import re
import zipfile

import pandas as pd

RAW_DIR = "data/raw/whatsapp"
OUTPUT_FILE = "data/processed/whatsapp_daily.csv"
BY_CHAT_FILE = f"{RAW_DIR}/whatsapp_daily_by_chat.csv"

# Every new message starts like "[12/10/2023, 22:38:38] Name: text".
# iPhone exports sometimes add an invisible character (\u200e) at the start.
# Lines that do not match are the 2nd, 3rd, ... lines of a long message, so I skip them.
MESSAGE_PATTERN = re.compile(r"^\u200e?\[(\d{2}/\d{2}/\d{4}, \d{2}:\d{2}:\d{2})\] ([^:]+): ")

HUMAN_CATEGORIES = ["social", "family", "task", "club", "service"]


def read_chat(zip_path):
    """Return a DataFrame with the timestamp and sender of every message in one chat."""
    with zipfile.ZipFile(zip_path) as z:
        text = z.read("_chat.txt").decode("utf-8", errors="replace")

    rows = []
    for line in text.splitlines():
        match = MESSAGE_PATTERN.match(line)
        if match:
            rows.append({"timestamp": match.group(1), "sender": match.group(2)})

    chat = pd.DataFrame(rows)
    chat["timestamp"] = pd.to_datetime(chat["timestamp"], format="%d/%m/%Y, %H:%M:%S")
    chat["sender"] = chat["sender"].str.strip("\u200e\u202a\u202c ")
    chat["filename"] = os.path.basename(zip_path)
    return chat


# 1. Read all chats into one table
zip_files = sorted(glob.glob(f"{RAW_DIR}/*.zip"))
messages = pd.concat([read_chat(path) for path in zip_files], ignore_index=True)
print(f"Read {len(messages)} messages from {len(zip_files)} chats")

# 2. Add my labels (chat_id, category, 1to1 or group)
labels = pd.read_csv(f"{RAW_DIR}/chat_labels.csv")
messages = messages.merge(labels[["filename", "chat_id", "category", "chat_type"]],
                          on="filename", how="left")
if messages["category"].isna().any():
    raise ValueError("Some chats have no label in chat_labels.csv")

# 3. Keep only my own messages.
#    I am the sender that appears in the most chats (I am in all of them).
chats_per_sender = messages.groupby("sender")["filename"].nunique()
me = chats_per_sender.idxmax()
print(f"My sender name appears in {chats_per_sender.max()} of {len(zip_files)} chats")
mine = messages[messages["sender"] == me].copy()
mine["date"] = mine["timestamp"].dt.date

# 4. Instinct (AI chatbot inside WhatsApp) is AI usage, not a person
instinct = mine[mine["category"] == "ai"]
human = mine[mine["category"].isin(HUMAN_CATEGORIES)]

# 5. Daily counts
daily = pd.crosstab(human["date"], human["category"])          # messages per category
daily = daily.reindex(columns=HUMAN_CATEGORIES, fill_value=0)
daily.columns = [f"wa_{c}_msgs" for c in daily.columns]
daily.insert(0, "wa_total_msgs", daily.sum(axis=1))

night = human[human["timestamp"].dt.hour < 6]                   # 00:00 - 05:59
daily["wa_night_msgs"] = night.groupby("date").size()

one_to_one = human[human["chat_type"] == "1to1"]
daily["wa_people_texted"] = one_to_one.groupby("date")["chat_id"].nunique()

daily["ai_instinct_msgs"] = instinct.groupby("date").size()

# 6. One row for every day, so a day without messages becomes 0 instead of missing
all_days = pd.date_range(min(mine["date"]), max(mine["date"]), freq="D").date
daily = daily.reindex(all_days).fillna(0).astype(int)
daily.index.name = "date"
daily.to_csv(OUTPUT_FILE)

# Private: my messages per day and chat (for robustness checks later)
mine.groupby(["date", "chat_id"]).size().rename("my_msgs").to_csv(BY_CHAT_FILE)

print(f"Saved {OUTPUT_FILE}: {len(daily)} days, "
      f"{daily['wa_total_msgs'].sum()} messages to people, "
      f"{daily['ai_instinct_msgs'].sum()} to Instinct")
