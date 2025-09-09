# Reddit Sentiment Analysis

This project analyzes sentiment in Reddit posts using NLTK's VADER sentiment analyzer.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with your Reddit API credentials:
```env
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USERNAME=your_username
REDDIT_PASSWORD=your_password
REDDIT_USER_AGENT=your_user_agent
```

## Usage

1. First, collect Reddit posts:
```bash
python collect_reddit.py
```

2. Then analyze sentiment:
```bash
python label_sentiment.py
```

The results will be saved in Excel files:
- `reddit_posts_raw.xlsx`: Contains the collected posts
- `reddit_posts_labeled.xlsx`: Contains the sentiment analysis results