# recommender/campaign_recommender.py
from datetime import datetime
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import pandas as pd

def _rule_based_suggestions(summary, df, platform="instagram"):
    """
    Rule-based heuristic suggestions based on summary metrics and content mix.
    Returns a list of dicts: {title, reason, action}
    """
    suggestions = []
    eng = summary.get("engagement_rate", 0)
    followers = summary.get("followers", 0)
    avg_likes = summary.get("avg_likes", 0) if "avg_likes" in summary else summary.get("avg_reactions", 0)
    total_posts = summary.get("total_posts", len(df)) if "total_posts" in summary else len(df)

    # 1. High engagement -> propose brand collab
    if eng >= 3.5 and followers >= 1000:
        suggestions.append({
            "title": "Approach mid-tier brands for paid collaborations",
            "reason": f"Engagement rate is {eng}%, followers ~{followers}. Brands favor engaged audiences.",
            "action": "Pitch local lifestyle or niche brands that match your top content themes."
        })

    # 2. Low engagement, high reach -> drive CTA
    if eng < 2.0 and summary.get("avg_reach", 0) >= 800:
        suggestions.append({
            "title": "Experiment with stronger CTAs in captions and Stories",
            "reason": f"Low engagement ({eng}%) but decent reach → audiences see content but aren't acting.",
            "action": "Add direct CTAs (save, comment with emoji, swipe-up / link) and test link stickers in Stories."
        })

    # 3. Many videos -> focus on short-form (Reels/Shorts)
    if not df.empty and "media_type" in df.columns:
        vid_share = (df["media_type"] == "VIDEO").mean()
        if vid_share >= 0.3:
            suggestions.append({
                "title": "Double down on short-form video (Reels / Short clips)",
                "reason": f"{int(vid_share*100)}% of recent posts are videos and they tend to get more reach.",
                "action": "Create 15–30s vertical highlights from longer content and reuse as Reels."
            })

    # 4. Low posting frequency -> content calendar
    if total_posts <= 8:
        suggestions.append({
            "title": "Establish a consistent content calendar",
            "reason": f"Only ~{total_posts} recent posts detected. Consistency helps reach & discovery.",
            "action": "Aim for 3–4 posts/week + 2–3 Stories to increase top-of-feed visibility."
        })

    # 5. Top post replication
    top_title = "Top-performing content replication"
    top_reason = f"Top post got {summary.get('top_post_likes', summary.get('top_post_reactions', 'N/A'))} engagements."
    top_action = "Analyze that post's format/hashtags/time and create 2 similar variations."
    suggestions.append({"title": top_title, "reason": top_reason, "action": top_action})

    return suggestions


def suggest_campaigns(summary, df, platform="instagram"):
    """
    Public function: returns rule-based suggestions and a short prioritized list.
    """
    rules = _rule_based_suggestions(summary, df, platform=platform)

    # lightweight ranking: favor suggestions that match strong signals
    # If engagement is high, boost collab suggestion score
    final = []
    for s in rules:
        score = 1.0
        if "collaborations" in s["title"].lower() or "collab" in s["title"].lower():
            if summary.get("engagement_rate", 0) >= 3.5:
                score += 1.0
        if "content calendar" in s["title"].lower():
            score += 0.2
        final.append({**s, "score": round(score, 2)})

    # sort by score desc
    final = sorted(final, key=lambda x: x["score"], reverse=True)
    return final


# -----------------------------
# Lightweight trend predictor
# -----------------------------
def trend_predictor(df, target="like_count", periods=7):
    """
    Fits a simple LinearRegression on time -> target and predicts `periods` future steps.
    df: DataFrame must contain a datetime-like column (timestamp or created_time).
    target: column to predict (e.g., 'like_count' or 'reactions')
    returns: dict with {predictions: [float], future_dates: [str], r2: float, model_info}
    """
    if df.empty or target not in df.columns:
        return {"predictions": [], "future_dates": [], "r2": None, "model_info": "insufficient data"}

    # pick datetime col
    time_col = "timestamp" if "timestamp" in df.columns else ("created_time" if "created_time" in df.columns else None)
    if time_col is None:
        return {"predictions": [], "future_dates": [], "r2": None, "model_info": "no datetime column"}

    # Prepare data
    data = df[[time_col, target]].dropna().copy()
    data[time_col] = pd.to_datetime(data[time_col])
    data = data.sort_values(time_col)

    # Convert dates to ordinal (integer) for regression
    X = data[time_col].map(datetime.toordinal).values.reshape(-1, 1)
    y = data[target].values.reshape(-1, 1)

    # require minimum samples
    if len(X) < 4:
        # fallback: use mean as flat prediction
        mean_val = float(np.mean(y))
        future_dates = [(data[time_col].max() + pd.Timedelta(days=i+1)).date().isoformat() for i in range(periods)]
        return {"predictions": [mean_val]*periods, "future_dates": future_dates, "r2": None, "model_info": "fallback_mean"}

    # train/test split to compute r2
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    model = LinearRegression()
    model.fit(X_train, y_train)
    y_pred_test = model.predict(X_test)
    r2 = float(r2_score(y_test, y_pred_test)) if len(y_test) >= 1 else None

    # predict future ordinals
    last_date = data[time_col].max()
    future_ordinals = np.array([(last_date + pd.Timedelta(days=i+1)).to_pydatetime().toordinal() for i in range(periods)]).reshape(-1, 1)
    preds = model.predict(future_ordinals).flatten().tolist()
    future_dates = [(last_date + pd.Timedelta(days=i+1)).date().isoformat() for i in range(periods)]

    return {
        "predictions": [float(round(p, 2)) for p in preds],
        "future_dates": future_dates,
        "r2": round(r2, 3) if r2 is not None else None,
        "model_info": "linear_regression"
    }
