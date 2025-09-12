# Reddit Sentiment Analysis

## Project Overview

This project implements a comprehensive sentiment analysis system for social media data collection and processing. The system is designed to extract textual data from Reddit using the PRAW (Python Reddit API Wrapper) and prepare it for sentiment analysis workflows.

### Current Implementation

- **Data Collection**: Automated extraction of Reddit posts using the PRAW API
- **Data Storage**: Structured data persistence in Excel format for downstream processing
- **Modular Architecture**: Extensible framework for future sentiment analysis implementations

## Prerequisites

- Python 3.8 or higher
- Reddit API credentials (obtainable from [Reddit App Preferences](https://www.reddit.com/prefs/apps))

## Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   
   Create a `.env` file in the project root directory with the following Reddit API credentials:
   ```
   REDDIT_CLIENT_ID=your_client_id
   REDDIT_CLIENT_SECRET=your_client_secret
   REDDIT_USERNAME=your_username
   REDDIT_PASSWORD=your_password
   REDDIT_USER_AGENT=your_user_agent
   ```

## Usage

### Data Collection

Execute the data collection script to fetch Reddit posts:

```bash
python collect_reddit.py
```

**Output**: `reddit_posts_raw.xlsx` - Contains collected posts with metadata and textual content

### Sentiment Labeling (Optional)

Process the collected data for sentiment analysis:

```bash
python label_sentiment.py
```

**Output**: `reddit_posts_labeled.xlsx` - Contains posts with assigned sentiment labels

## Dependencies

| Category | Library | Purpose |
|----------|---------|---------|
| Data Collection | `praw` | Reddit API wrapper for data extraction |
| Excel I/O | `openpyxl` | Excel file read/write operations |
| Data Processing | `pandas`, `numpy` | Data manipulation and numerical computing |
| Visualization | `matplotlib`, `seaborn` | Data visualization and sentiment distribution analysis |

## Project Structure

```
project/
│
├── collect_reddit.py          # Reddit data collection script
├── label_sentiment.py         # Sentiment labeling implementation
├── requirements.txt           # Project dependencies
├── reddit_posts_raw.xlsx      # Raw dataset (generated)
├── reddit_posts_labeled.xlsx  # Labeled dataset (generated)
└── README.md                  # Project documentation
```

## Future Development

The project architecture supports the following planned enhancements:

- **Data Preprocessing**: Advanced text cleaning and normalization using pandas and numpy
- **Sentiment Analysis**: Implementation of NLP libraries (NLTK, VADER, spaCy) for automated sentiment labeling
- **Data Visualization**: Comprehensive sentiment distribution analysis using matplotlib and seaborn
- **Machine Learning**: Model training and evaluation for sentiment classification tasks
