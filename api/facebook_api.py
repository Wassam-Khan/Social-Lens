# api/facebook_api.py
import json
from pathlib import Path
from datetime import datetime, timedelta

MOCK_PATH = Path("assets/facebook_mock.json")

def _load_mock():
    if MOCK_PATH.exists():
        with open(MOCK_PATH, "r") as f:
            return json.load(f)
    # fallback synthetic mock for Facebook page
    today = datetime.utcnow().date()
    posts = []
    for i in range(10):
        d = today - timedelta(days=i*4)
        posts.append({
            "id": f"fb_{i+1}",
            "message": f"Demo FB post #{i+1}",
            "created_time": d.isoformat(),
            "type": "status",
            "shares": 2 + i,
            "reactions": 50 + i * 6,
            "comments": 3 + i,
            "impressions": 800 + i * 45
        })
    return {
        "page": {
            "id": "demo_page_fb",
            "name": "Demo Facebook Page",
            "followers_count": 5200,
            "link": "https://facebook.com/demo_page"
        },
        "posts": posts,
        "insights": {
            "page_impressions": sum(p["impressions"] for p in posts) // len(posts),
            "page_engagement": round(sum(p["reactions"] + p["comments"] for p in posts) / len(posts), 2)
        }
    }

def get_page_profile(access_token=None, page_id=None):
    """
    Returns page-like dict: {id, name, followers_count, link}
    """
    data = _load_mock()
    return data["page"]

def get_page_posts(access_token=None, page_id=None, limit=25):
    """
    Returns list of page posts similar to Graph API /{page-id}/posts fields.
    """
    data = _load_mock()
    return data["posts"][:limit]

def get_post_insights(post_id, access_token=None, metrics=None):
    """
    Returns simple insights for a post_id. Mocked response includes impressions, reactions, comments, shares.
    """
    data = _load_mock()
    post = next((p for p in data["posts"] if p["id"] == post_id), None)
    if not post:
        return {}
    return {
        "id": post_id,
        "impressions": post.get("impressions", 0),
        "reactions": post.get("reactions", 0),
        "comments": post.get("comments", 0),
        "shares": post.get("shares", 0)
    }

def get_page_insights(access_token=None, page_id=None, period="7d"):
    """
    Returns higher-level page insights (mock).
    """
    data = _load_mock()
    return data["insights"]
