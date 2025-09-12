# Reddit Sentiment Analysis

📌 Project Overview
This project focuses on fetching social media data from Reddit and preparing it for sentiment analysis. The current stage covers:

Data collection from Reddit using the PRAW API

Saving data in Excel format for further processing

Future-ready setup for data processing, visualization, and analysis

⚙️ Setup
Install dependencies Make sure you have Python 3.8+ installed, then run:

bash
pip install -r requirements.txt
Create a .env file with your Reddit API credentials:

env
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USERNAME=your_username
REDDIT_PASSWORD=your_password
REDDIT_USER_AGENT=your_user_agent
You can create these credentials by registering an app at: https://www.reddit.com/prefs/apps

🚀 Usage
Collect Reddit posts Run:

bash
python collect_reddit.py
This will create:

reddit_posts_raw.xlsx → Contains collected posts with text and metadata

(Optional – if sentiment labeling script is added)

bash
python label_sentiment.py
This will create:

reddit_posts_labeled.xlsx → Contains posts with sentiment labels

📦 Dependencies
From requirements.txt:

Category Library Purpose
Data Collection praw Reddit API wrapper for fetching posts
Excel I/O openpyxl Read/write Excel files
Future Use – Data Processing pandas, numpy Data manipulation and numerical computing
Future Use – Visualization matplotlib, seaborn Data and sentiment visualization
📂 Project Structure
Code
project/
│
├── collect_reddit.py # Script to fetch Reddit posts
├── requirements.txt # Project dependencies
├── reddit_posts_raw.xlsx # Output dataset (generated after running script)
├── label_sentiment.py # (Optional) Sentiment labeling script
└── README.md # Project documentation
🛠 Future Enhancements
Data Cleaning & Preprocessing using pandas and numpy

Sentiment Labeling using NLP libraries (e.g., NLTK, VADER, spaCy)

Visualization of sentiment distribution with matplotlib and seaborn

Model Training for sentiment classification
