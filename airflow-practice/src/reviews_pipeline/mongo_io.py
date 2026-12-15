from datetime import UTC, datetime


def prepare_document(record: dict) -> dict:
    document = record.copy()
    review_id = document["reviewId"].strip()

    if review_id in {"", "-"}:
        raise ValueError("Review has no reviewId")

    document["reviewId"] = review_id
    document["_id"] = review_id

    for field in ("score", "thumbsUpCount"):
        raw_value = document[field]

        if raw_value == "-":
            continue

        try:
            value = int(raw_value)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Review {review_id}: invalid {field}={raw_value!r}"
            ) from exc

        if field == "score" and not 1 <= value <= 5:
            raise ValueError(f"Review {review_id}: score must be between 1 and 5")

        if field == "thumbsUpCount" and value < 0:
            raise ValueError(f"Review {review_id}: thumbsUpCount must be non-negative")

        document[field] = value

    for field in ("created_date", "repliedAt"):
        if document[field] != "-":
            document[field] = datetime.strptime(
                document[field],
                "%Y-%m-%d %H:%M:%S",
            ).replace(tzinfo=UTC)

    return document
