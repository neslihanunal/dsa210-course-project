"""
Turn my bank statement into daily counts of card payments per group.

Input:
    data/raw/bank/*.xlsx               statement exported from internet banking
    data/raw/bank/merchant_rules.csv   my keyword -> group rules (private, has shop names)

Output:
    data/processed/bank_daily.csv      one row per day, counts per group (public)

Only outgoing payments are used. Transfers and fees are excluded because they
say nothing about where I was. Amounts, balances and shop names stay in data/raw/.

Groups:
    cafe, campus_food, food_out, groceries, shopping, transport -> I was out
    delivery_online                                              -> I ordered from home
    ai_subscription                                              -> AI subscriptions
    other                                                        -> matched no rule
"""

import glob
import re

import pandas as pd

RAW_DIR = "data/raw/bank"
OUTPUT_FILE = "data/processed/bank_daily.csv"

OUT_GROUPS = ["cafe", "campus_food", "food_out", "groceries", "shopping", "transport"]
OTHER_GROUPS = ["delivery_online", "ai_subscription", "other"]


def clean_description(text):
    """Upper case, Turkish letters to English ones, remove the 3-digit code at the start."""
    text = str(text).upper()
    for tr, en in zip("İŞĞÜÖÇ", "ISGUOC"):
        text = text.replace(tr, en)
    # the statement starts many descriptions with a branch code like "012 "
    return re.sub(r"^\d{3}\s+", "", text)


def find_group(description, rules):
    """Return the group of the first rule whose keyword appears in the description."""
    for group, keyword in zip(rules["group"], rules["keyword"]):
        if keyword in description:
            return group
    return "other"


def read_statement(path):
    """Read one statement file. The real table starts at the row that says 'Tarih'."""
    raw = pd.read_excel(path, header=None)
    header_row = raw.index[raw[0] == "Tarih"][0]
    table = raw.iloc[header_row + 1:, :5]
    table.columns = ["date", "time", "amount", "balance", "description"]
    return table.dropna(subset=["date", "amount"])


# 1. Read the statement(s) and keep only outgoing payments
payments = pd.concat([read_statement(path) for path in sorted(glob.glob(f"{RAW_DIR}/*.xlsx"))])
payments = payments[payments["amount"].astype(float) < 0].copy()
payments["timestamp"] = pd.to_datetime(payments["date"] + " " + payments["time"],
                                       format="%d.%m.%Y %H:%M")
payments["description"] = payments["description"].apply(clean_description)

# If two statement files overlap, the same payment would appear twice.
# The running balance is included, because two real payments can have the same
# time, shop and amount (e.g. two coffees), but never the same balance after them.
payments = payments.drop_duplicates(subset=["timestamp", "description", "amount", "balance"])

# 2. Give every payment a group (rules are checked in file order)
rules = pd.read_csv(f"{RAW_DIR}/merchant_rules.csv", keep_default_na=False)
payments["group"] = payments["description"].apply(find_group, rules=rules)
payments = payments[payments["group"] != "excluded"]
print(payments["group"].value_counts().to_string())

# 3. Count payments per day and group
payments["date"] = payments["timestamp"].dt.date
daily = pd.crosstab(payments["date"], payments["group"])
daily = daily.reindex(columns=OUT_GROUPS + OTHER_GROUPS, fill_value=0)
daily.columns = [f"bank_{g}" for g in daily.columns]
daily.insert(0, "bank_out_purchases", daily[[f"bank_{g}" for g in OUT_GROUPS]].sum(axis=1))

# 4. One row for every day, so a day without payments becomes 0
all_days = pd.date_range(min(payments["date"]), max(payments["date"]), freq="D").date
daily = daily.reindex(all_days, fill_value=0)
daily.index.name = "date"
daily.to_csv(OUTPUT_FILE)

print(f"Saved {OUTPUT_FILE}: {len(daily)} days, "
      f"{(daily['bank_out_purchases'] > 0).sum()} days with at least one purchase out")
