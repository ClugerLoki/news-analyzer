from db.mongo_setup import get_db

def get_sentiment_distribution():
    """Get the distribution of sentiment scores across all comments"""
    try:
        db = get_db()
        pipeline = [
            {"$unwind": "$comments"},
            {"$group": {
                "_id": "$comments.sentiment",
                "count": {"$sum": 1}
            }},
            {"$sort": {"count": -1}}
        ]
        return list(db["articles"].aggregate(pipeline))
    except Exception as e:
        print(f"Error getting sentiment distribution: {e}")
        return []

def get_top_commented_articles(limit=5):
    """Get the top N articles with most comments"""
    try:
        db = get_db()
        pipeline = [
            {"$project": {
                "title": 1,
                "comment_count": {"$size": "$comments"}
            }},
            {"$sort": {"comment_count": -1}},
            {"$limit": limit}
        ]
        return list(db["articles"].aggregate(pipeline))
    except Exception as e:
        print(f"Error getting top commented articles: {e}")
        return []