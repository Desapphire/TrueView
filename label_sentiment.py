import pandas as pd
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

# Download VADER lexicon (only needed first time)
nltk.download("vader_lexicon")

# Load the collected Reddit data
try:
    df = pd.read_excel("reddit_posts_raw.xlsx")
except FileNotFoundError:
    print("Error: reddit_posts_raw.xlsx not found. Please run collect_reddit.py first.")
    exit(1)
except Exception as e:
    print(f"Error reading Excel file: {e}")
    exit(1)

# Initialize sentiment analyzer
sia = SentimentIntensityAnalyzer()

def get_sentiment(text):
    if not isinstance(text, str) or not text.strip():
        return "neutral"
    score = sia.polarity_scores(text)["compound"]
    if score > 0.05:
        return "positive"
    elif score < -0.05:
        return "negative"
    else:
        return "neutral"

# Combine title + text for better context
df["sentiment"] = (df["title"].fillna("") + " " + df["text"].fillna("")).apply(get_sentiment)

# Save labeled data to Excel
df.to_excel("reddit_posts_labeled.xlsx", index=False)

print("Sentiment counts:")
print(df["sentiment"].value_counts())
