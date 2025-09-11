import praw
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# --- Reddit API credentials from environment variables ---
CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
USERNAME = os.getenv("REDDIT_USERNAME")
PASSWORD = os.getenv("REDDIT_PASSWORD")
USER_AGENT = os.getenv("REDDIT_USER_AGENT")

# --- Connect to Reddit ---
# Verify that all required environment variables are present
if not all([CLIENT_ID, CLIENT_SECRET, USERNAME, PASSWORD, USER_AGENT]):
    raise ValueError("Missing required environment variables. Please check your .env file.")

try:
    reddit = praw.Reddit(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        username=USERNAME,
        password=PASSWORD,
        user_agent=USER_AGENT
    )
except Exception as e:
    print(f"Error connecting to Reddit: {e}")
    exit(1)

# --- Choose subreddit(s) ---
subreddits = ["technology", "datascience"]  
limit = 50  # number of posts per subreddit

posts_data = []

for sub in subreddits:
    try:
        subreddit = reddit.subreddit(sub)
        for post in subreddit.hot(limit=limit):
            try:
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
            except Exception as e:
                print(f"Error processing post in r/{sub}: {e}")
                continue
    except Exception as e:
        print(f"Error accessing subreddit r/{sub}: {e}")
        continue

df = pd.DataFrame(posts_data)


df.to_excel("reddit_posts_raw.xlsx", index=False)
print(f"Saved {len(df)} posts to reddit_posts_raw.xlsx")
