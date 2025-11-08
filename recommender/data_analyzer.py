# recommender/data_analyzer.py
import pandas as pd
import numpy as np
from datetime import datetime

# -----------------------------
# HELPER FUNCTIONS
# -----------------------------

def _calculate_engagement_rate(df):
    """
    Engagement rate = (likes + comments) / reach * 100
    """
    if df.empty:
        return 0
    df["engagement_rate"] = ((df["likes"] + df["comments"]) / df["reach"]) * 100
    return round(df["engagement_rate"].mean(), 2)


def _calculate_growth(df):
    """
    Fake follower growth trend for mock visualization
    """
    if df.empty:
        return []
    growth = [1000 + i * 10 + np.random.randint(-10, 15) for i in range(len(df))]
    return growth


# -----------------------------
# INSTAGRAM ANALYZER
# -----------------------------

def analyze_instagram_data(profile, media, insights):
    """
    Returns a dict with computed metrics and ready DataFrames.
    """
    if not media:
        return {"summary": {}, "df": pd.DataFrame()}

    df = pd.DataFrame(media)
    # Normalize column names
    df = df.rename(columns={
        "likes": "like_count",
        "comments": "comments_count"
    })
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp")


    avg_likes = df["like_count"].mean()
    avg_comments = df["comments_count"].mean()
    avg_reach = df["reach"].mean()
    engagement_rate = _calculate_engagement_rate(
        df.rename(columns={"like_count": "likes", "comments_count": "comments"})
    )

    top_post = df.loc[df["like_count"].idxmax()]

    summary = {
        "username": profile.get("username", "Unknown"),
        "followers": profile.get("followers_count", 0),
        "following": profile.get("follows_count", 0),
        "total_posts": profile.get("media_count", len(df)),
        "avg_likes": round(avg_likes, 1),
        "avg_comments": round(avg_comments, 1),
        "avg_reach": round(avg_reach, 1),
        "engagement_rate": engagement_rate,
        "top_post_caption": top_post.get("caption", ""),
        "top_post_likes": top_post.get("like_count", 0),
        "growth_trend": _calculate_growth(df)
    }

    return {"summary": summary, "df": df}


# -----------------------------
# FACEBOOK ANALYZER
# -----------------------------

def analyze_facebook_data(page, posts, insights):
    """
    Returns a dict with computed metrics for Facebook mock data.
    """
    if not posts:
        return {"summary": {}, "df": pd.DataFrame()}

    df = pd.DataFrame(posts)
    df["created_time"] = pd.to_datetime(df["created_time"])
    df = df.sort_values("created_time")

    avg_reactions = df["reactions"].mean()
    avg_comments = df["comments"].mean()
    avg_shares = df["shares"].mean()
    avg_impressions = df["impressions"].mean()
    engagement_rate = round(
        ((df["reactions"] + df["comments"] + df["shares"]).mean() / df["impressions"].mean()) * 100, 2
    )

    top_post = df.loc[df["reactions"].idxmax()]

    summary = {
        "page_name": page.get("name", "Unknown"),
        "followers": page.get("followers_count", 0),
        "avg_reactions": round(avg_reactions, 1),
        "avg_comments": round(avg_comments, 1),
        "avg_shares": round(avg_shares, 1),
        "avg_impressions": round(avg_impressions, 1),
        "engagement_rate": engagement_rate,
        "top_post_message": top_post.get("message", ""),
        "top_post_reactions": top_post.get("reactions", 0),
        "growth_trend": _calculate_growth(df)
    }

    return {"summary": summary, "df": df}
