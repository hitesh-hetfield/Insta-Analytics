import requests
import config

GRAPH_API = "https://graph.facebook.com/v21.0"


def exchange_for_long_lived_token(short_token: str) -> str:
    """Exchange a short-lived token for a 60-day long-lived token."""
    resp = requests.get(f"{GRAPH_API}/oauth/access_token", params={
        "grant_type": "fb_exchange_token",
        "client_id": config.META_APP_ID,
        "client_secret": config.META_APP_SECRET,
        "fb_exchange_token": short_token,
    })
    resp.raise_for_status()
    return resp.json()["access_token"]


def get_instagram_account_id() -> str:
    """Return the Instagram Business Account ID from env config."""
    return config.IG_BUSINESS_ACCOUNT_ID


def get_recent_posts_with_insights(ig_account_id: str, access_token: str, limit: int = 10) -> list[dict]:
    """Fetch the last N posts with their performance insights."""
    # 1. Get recent media
    resp = requests.get(f"{GRAPH_API}/{ig_account_id}/media", params={
        "fields": "id,caption,timestamp,media_type,permalink,thumbnail_url",
        "limit": limit,
        "access_token": access_token,
    })
    resp.raise_for_status()
    media_list = resp.json().get("data", [])

    if not media_list:
        raise ValueError("No posts found on this Instagram account.")

    # 2. Fetch insights for each post
    posts = []
    for post in media_list:
        insights = _get_post_insights(post["id"], post.get("media_type", ""), access_token)
        posts.append({
            "id": post["id"],
            "caption": post.get("caption", ""),
            "timestamp": post["timestamp"],
            "media_type": post["media_type"],
            "permalink": post["permalink"],
            "thumbnail_url": post.get("thumbnail_url"),
            **insights,
        })

    return posts


def _get_post_insights(media_id: str, media_type: str, access_token: str) -> dict:
    """Get views, reach, watch time, and follows for a single post."""
    is_reel = media_type in ("VIDEO", "REELS")

    metrics = (
        "plays,reach,ig_reels_aggregated_all_plays_count,follows"
        if is_reel
        else "impressions,reach,follows"
    )

    try:
        resp = requests.get(f"{GRAPH_API}/{media_id}/insights", params={
            "metric": metrics,
            "access_token": access_token,
        })
        resp.raise_for_status()
        data = resp.json().get("data", [])

        metric_map = {}
        for entry in data:
            values = entry.get("values", [{}])
            metric_map[entry["name"]] = values[0].get("value", 0) if values else 0

        return {
            "views": (
                metric_map.get("plays")
                or metric_map.get("ig_reels_aggregated_all_plays_count")
                or metric_map.get("impressions")
                or 0
            ),
            "reach": metric_map.get("reach", 0),
            "watch_time": metric_map.get("ig_reels_avg_watch_time", 0),
            "follows": metric_map.get("follows", 0),
        }
    except Exception as e:
        print(f"Warning: Could not fetch insights for {media_id}: {e}")
        return {"views": 0, "reach": 0, "watch_time": 0, "follows": 0}
