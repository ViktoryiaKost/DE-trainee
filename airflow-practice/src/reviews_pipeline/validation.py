from collections.abc import Iterable

REQUIRED_SOURCE_COLUMNS = {
    "reviewId",
    "content",
    "score",
    "thumbsUpCount",
    "at",
    "repliedAt",
}


def validate_source_columns(columns: Iterable[str]) -> None:
    missing = REQUIRED_SOURCE_COLUMNS - set(columns)

    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"CSV is missing required columns: {names}")
