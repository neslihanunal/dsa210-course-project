"""
Parse my ChatGPT and Claude exports into daily counts of messages I sent to AI.

Input:
    data/raw/chatgpt/<export folder>/conversations-*.json   ChatGPT export (split into parts)
    data/raw/claude/conversations.json                      Claude export

Output:
    data/processed/ai_daily.csv   one row per day, counts only (public)

I count every message I sent (role "user" in ChatGPT, "human" in Claude),
including messages that only contain a file or an image. Claude also stores
automatic tool results as "human" messages; those are not typed by me, so I
drop them. Timestamps in both exports are in UTC, so I convert them to Turkey
time before counting per day. The text of my conversations is never saved.

Instinct (the AI chatbot inside WhatsApp) is counted in parse_whatsapp.py and
added to the total AI usage when all sources are merged.
"""

import glob
import json

import pandas as pd

CHATGPT_FILES = "data/raw/chatgpt/*/conversations-*.json"
CLAUDE_FILE = "data/raw/claude/conversations.json"
OUTPUT_FILE = "data/processed/ai_daily.csv"
TIMEZONE = "Europe/Istanbul"


def read_chatgpt():
    """Return a DataFrame with the time of every message I sent to ChatGPT."""
    rows = []
    for path in sorted(glob.glob(CHATGPT_FILES)):
        with open(path, encoding="utf-8") as f:
            conversations = json.load(f)
        # every conversation is a tree of messages ("mapping"), one node per message
        for conversation in conversations:
            for node in conversation["mapping"].values():
                message = node.get("message")
                if message and message["author"]["role"] == "user" and message.get("create_time"):
                    rows.append({"timestamp": message["create_time"]})

    chatgpt = pd.DataFrame(rows)
    chatgpt["timestamp"] = pd.to_datetime(chatgpt["timestamp"], unit="s", utc=True)
    chatgpt["tool"] = "chatgpt"
    return chatgpt


def is_only_tool_result(message):
    """True if a Claude 'human' message is just an automatic tool result."""
    blocks = message.get("content") or []
    return len(blocks) > 0 and all(block.get("type") == "tool_result" for block in blocks)


def read_claude():
    """Return a DataFrame with the time of every message I sent to Claude."""
    with open(CLAUDE_FILE, encoding="utf-8") as f:
        conversations = json.load(f)

    rows = []
    for conversation in conversations:
        for message in conversation["chat_messages"]:
            if message["sender"] == "human" and not is_only_tool_result(message):
                rows.append({"timestamp": message["created_at"]})

    claude = pd.DataFrame(rows)
    claude["timestamp"] = pd.to_datetime(claude["timestamp"], utc=True, format="ISO8601")
    claude["tool"] = "claude"
    return claude


# 1. Read both exports into one table of my messages
messages = pd.concat([read_chatgpt(), read_claude()], ignore_index=True)
print(messages["tool"].value_counts().to_string())

# 2. UTC -> Turkey time, then the day each message belongs to
messages["timestamp"] = messages["timestamp"].dt.tz_convert(TIMEZONE)
messages["date"] = messages["timestamp"].dt.date

# 3. Daily counts per tool
daily = pd.crosstab(messages["date"], messages["tool"])
daily = daily.reindex(columns=["chatgpt", "claude"], fill_value=0)
daily.columns = ["chatgpt_msgs", "claude_msgs"]
daily["ai_msgs"] = daily["chatgpt_msgs"] + daily["claude_msgs"]

night = messages[messages["timestamp"].dt.hour < 6]            # 00:00 - 05:59
daily["ai_night_msgs"] = night.groupby("date").size()

# 4. One row for every day, so a day without AI becomes 0 instead of missing
all_days = pd.date_range(min(messages["date"]), max(messages["date"]), freq="D").date
daily = daily.reindex(all_days).fillna(0).astype(int)
daily.index.name = "date"
daily = daily[["ai_msgs", "chatgpt_msgs", "claude_msgs", "ai_night_msgs"]]
daily.to_csv(OUTPUT_FILE)

first_claude = messages.loc[messages["tool"] == "claude", "date"].min()
print(f"Saved {OUTPUT_FILE}: {len(daily)} days ({daily.index.min()} to {daily.index.max()}), "
      f"{daily['ai_msgs'].sum()} messages to AI")
print(f"First Claude message: {first_claude}")
