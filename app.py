from urllib.parse import urlencode
from flask import Flask, request, redirect, jsonify, send_from_directory
from flask_cors import CORS
import requests as http_requests

import config
from instagram import exchange_for_long_lived_token, get_recent_posts_with_insights
from analyze import analyze_and_recommend

app = Flask(__name__, static_folder="public", static_url_path="")
CORS(app)


# ── OAuth Step 1: Redirect user to Meta login ──
@app.route("/auth/login")
def auth_login():
    params = urlencode({
        "client_id": config.META_APP_ID,
        "redirect_uri": config.REDIRECT_URI,
        "scope": "instagram_basic,instagram_manage_insights,pages_show_list,pages_read_engagement",
        "response_type": "code",
    })
    return redirect(f"https://www.facebook.com/v21.0/dialog/oauth?{params}")


# ── OAuth Step 2: Handle callback, exchange code for token ──
@app.route("/auth/callback")
def auth_callback():
    code = request.args.get("code")
    if not code:
        return jsonify({"error": "No authorization code received"}), 400

    try:
        # Exchange code for short-lived token
        resp = http_requests.get("https://graph.facebook.com/v21.0/oauth/access_token", params={
            "client_id": config.META_APP_ID,
            "client_secret": config.META_APP_SECRET,
            "redirect_uri": config.REDIRECT_URI,
            "code": code,
        })
        resp.raise_for_status()
        short_token = resp.json()["access_token"]

        # Exchange for long-lived token (60 days)
        long_token = exchange_for_long_lived_token(short_token)

        # Redirect back to frontend with token
        return redirect(f"/?token={long_token}")

    except Exception as e:
        print(f"OAuth error: {e}")
        return jsonify({"error": "Authentication failed", "details": str(e)}), 500


# ── API: Fetch analytics + AI recommendation ──
@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    data = request.get_json()
    access_token = data.get("accessToken") if data else None

    if not access_token:
        return jsonify({"error": "accessToken is required"}), 400

    try:
        # 1. Use IG account ID from env config
        ig_account_id = config.IG_BUSINESS_ACCOUNT_ID

        # 2. Fetch last 10 posts with insights
        posts = get_recent_posts_with_insights(ig_account_id, access_token, limit=10)

        # 3. Send to Claude for analysis
        recommendation = analyze_and_recommend(posts)

        return jsonify({"posts": posts, "recommendation": recommendation})

    except Exception as e:
        print(f"Analysis error: {e}")
        return jsonify({"error": "Analysis failed", "details": str(e)}), 500


# ── Serve frontend ──
@app.route("/")
def index():
    return send_from_directory("public", "index.html")


if __name__ == "__main__":
    print(f"Instagram Analytics Agent running at http://localhost:5000")
    print(f"Login: http://localhost:5000/auth/login")
    app.run(debug=True, port=5000)
