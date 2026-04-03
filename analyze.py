import json
from datetime import datetime
from groq import Groq
import config


client = Groq(api_key=config.GROQ_API_KEY)


def analyze_and_recommend(posts: list[dict]) -> dict:
    """Send post analytics to Groq and get content recommendations."""
    posts_table = "\n\n".join(
        f'{i+1}. [{p["media_type"]}] "{p["caption"][:120]}{"…" if len(p["caption"]) > 120 else ""}"\n'
        f'   Views: {p["views"]:,} | Reach: {p["reach"]:,} | '
        f'Watch Time: {p["watch_time"]}s | New Follows: {p["follows"]}\n'
        f'   Posted: {datetime.fromisoformat(p["timestamp"]).strftime("%b %d, %Y")} | {p["permalink"]}'
        for i, p in enumerate(posts)
    )

    prompt = f"""You are an elite Instagram growth strategist. Analyze these {len(posts)} recent Instagram posts and their performance metrics, then generate a specific content recommendation optimized for follower growth.

## Post Data
{posts_table}

## Your Task

1. **Analysis**: Identify which posts drove the most follower discovery (high reach-to-follow conversion). Look at the ratio of follows/reach — that's the "discovery-to-follow" rate. Also consider which content formats, topics, and caption styles performed best.

2. **Top Performers**: Call out the top 2-3 posts and explain WHY they converted viewers into followers.

3. **Next Video Script**: Based on patterns from the best-performing content, generate:
   - **Hook** (first 1-3 seconds / first line): A specific, attention-grabbing hook that stops the scroll. Reference the actual content themes that worked.
   - **Body** (main content): The core value delivery — structured talking points or scene directions. Be specific, not generic.
   - **CTA** (call to action): A follow-optimized CTA that gives viewers a reason to follow for more.

4. **Reasoning**: Explain the data-driven reasoning behind your recommendations.

Respond in this exact JSON format:
{{
  "analysis": "...",
  "top_performers": "...",
  "hook": "...",
  "body": "...",
  "cta": "...",
  "reasoning": "..."
}}

Return ONLY valid JSON, no markdown fences."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )
    text = response.choices[0].message.content.strip()

    # Strip markdown fences if the model wraps the response
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("```", 1)[0].strip()

    return json.loads(text)
