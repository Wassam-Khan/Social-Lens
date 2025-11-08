# api/instagram_api.py
import json
from pathlib import Path
from datetime import datetime, timedelta

MOCK_PATH = Path("assets/mock_data.json")

def _load_mock():
    if MOCK_PATH.exists():
        with open(MOCK_PATH, "r") as f:
            return json.load(f)
    # fallback synthetic mock
    today = datetime.utcnow().date()
    posts = []
    for i in range(12):
        d = today - timedelta(days=i*3)
        posts.append({
            "id": f"ig_{i+1}",
            "caption": f"Demo caption #{i+1}",
            "media_type": "IMAGE" if i % 3 != 0 else "VIDEO",
            "media_url": f"https://example.com/media/ig_{i+1}.jpg",
            "timestamp": d.isoformat(),
            "like_count": 100 + i * 10,
            "comments_count": 5 + i,
            "impressions": 500 + i * 40,
            "reach": 450 + i * 35,
            "engagement": 105 + i * 11
        })
    return {
        "profile": {
            "id": "demo_user_ig",
            "username": "demouser_ig",
            "followers_count": 1420,
            "follows_count": 190,
            "media_count": len(posts),
            "biography": "Demo IG profile for SocialLens"
        },
        "media": posts,
        "insights": {
            "avg_engagement_rate": 4.3,
            "avg_reach": sum(p["reach"] for p in posts) // len(posts)
        }
    }

# Public functions that mimic Graph API wrapper signatures

def get_profile(access_token=None, user_id=None):
    """
    Returns profile-like dict:
    { "id": ..., "username": ..., "followers_count": ..., ... }
    """
    data = _load_mock()
    return data["profile"]

def get_recent_media(access_token=None, user_id=None, limit=20):
    """
    Returns a list of media objects similar to:
    [{
      "id": "...",
      "caption": "...",
      "media_type": "IMAGE",
      "timestamp": "YYYY-MM-DD",
      "like_count": 123,
      "comments_count": 12,
      "impressions": 345,
      "reach": 300
    }, ...]
    """
    data = _load_mock()
    return data["media"][:limit]

def get_media_insights(media_id, access_token=None, metrics=None):
    """
    Returns insights for a media id. Mock returns a dict with impressions, reach, saved, engagement.
    """
    data = _load_mock()
    media = next((m for m in data["media"] if m["id"] == media_id), None)
    if not media:
        return {}
    return {
        "id": media_id,
        "impressions": media.get("impressions", 0),
        "reach": media.get("reach", 0),
        "engagement": media.get("engagement", 0),
        "like_count": media.get("like_count", 0),
        "comments_count": media.get("comments_count", 0)
    }

def get_account_insights(access_token=None, user_id=None, period="7d"):
    """
    Returns higher-level account insights (mock).
    """
    print("⚙️ Mock file used:", MOCK_PATH.exists())
    data = _load_mock()
    return data["insights"]
