import praw
import pandas as pd
from datetime import datetime, timezone

# --- Reddit API credentials ---
CLIENT_ID = "BKwMXsx7lQtO_TWWT8IToA"
CLIENT_SECRET = "FY1ZZSuHzGlAO9hW6O6s7S592I4DXA"
USERNAME = "No_Stage6370"
PASSWORD = "Anurag@5285"
USER_AGENT = "sentiment-script by u/No_Stage6370"

# --- Connect to Reddit ---
reddit = praw.Reddit(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    username=USERNAME,
    password=PASSWORD,
    user_agent=USER_AGENT
)

# --- Choose subreddit(s) ---
subreddits = ["technology", "datascience"]  
limit = 50  # number of posts per subreddit

posts_data = []

for sub in subreddits:
    for post in reddit.subreddit(sub).hot(limit=limit):
        posts_data.append({
            "post_id": post.id,
            "subreddit": sub,
            "title": post.title,
            "text": post.selftext,
            "score": post.score,
            "created_utc": datetime.fromtimestamp(post.created_utc, tz=timezone.utc).isoformat(),
            "url": post.url,
            "sentiment": None  
        })

df = pd.DataFrame(posts_data)


df.to_excel("reddit_posts_raw.xlsx", index=False)
print(f"Saved {len(df)} posts to reddit_posts_raw.xlsx")
