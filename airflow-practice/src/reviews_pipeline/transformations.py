import re
import unicodedata

import pandas as pd


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"[#*0-9]\ufe0f?\u20e3", " ", text)

    characters = []

    for char in text:
        if char in {"\ufe0e", "\ufe0f", "\u20e3"}:
            continue

        category = unicodedata.category(char)[0]

        if category in {"L", "M", "N", "P"} or char.isspace():
            characters.append(char)
        else:
            characters.append(" ")

    return re.sub(r"\s+", " ", "".join(characters)).strip()


def clean_content_column(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, int]:
    result = df.copy()
    result["content"] = result["content"].map(clean_text)

    changed_count = int((df["content"] != result["content"]).sum())

    return result, changed_count


def replace_missing_values(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, int]:
    missing_count = int(df.isna().sum().sum())
    result = df.fillna("-")

    return result, missing_count


def sort_reviews_by_date(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.Series]:
    result = df.rename(columns={"at": "created_date"})

    result["_sort_date"] = pd.to_datetime(
        result["created_date"].replace("-", pd.NA),
        format="%Y-%m-%d %H:%M:%S",
        errors="raise",
    )

    result = result.sort_values(
        by="_sort_date",
        ascending=True,
        na_position="last",
        kind="stable",
    )

    date_values = result.pop("_sort_date")

    return result, date_values
