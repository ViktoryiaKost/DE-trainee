REPORT_QUERIES = {
    "01_top_comments.json": [
        {
            "$group": {
                "_id": "$content",
                "count": {"$sum": 1},
            }
        },
        {"$sort": {"count": -1, "_id": 1}},
        {"$limit": 5},
        {
            "$project": {
                "_id": 0,
                "content": "$_id",
                "count": 1,
            }
        },
    ],
    "02_short_comments.json": [
        {"$match": {"$expr": {"$lt": [{"$strLenCP": "$content"}, 5]}}},
        {"$sort": {"created_date": 1, "_id": 1}},
    ],
    "03_daily_ratings.json": [
        {
            "$match": {
                "created_date": {"$type": "date"},
                "score": {"$type": "number"},
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateTrunc": {
                        "date": "$created_date",
                        "unit": "day",
                        "timezone": "UTC",
                    }
                },
                "average_rating": {"$avg": "$score"},
                "ratings_count": {"$sum": 1},
            }
        },
        {"$sort": {"_id": 1}},
        {
            "$project": {
                "_id": 0,
                "day": "$_id",
                "average_rating": 1,
                "ratings_count": 1,
            }
        },
    ],
}
