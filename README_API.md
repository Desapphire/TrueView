# Sentiment Analysis API

A Flask-based REST API for sentiment analysis using machine learning models trained on Reddit data.

## Features

- **Sentiment Analysis**: Analyze text sentiment using both ML models and VADER
- **Batch Processing**: Analyze multiple texts at once
- **Reddit Integration**: Collect Reddit data for training
- **Model Management**: Train and retrain sentiment analysis models
- **RESTful API**: Clean, well-documented API endpoints

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Download NLTK Data** (first run only):
   ```python
   import nltk
   nltk.download('vader_lexicon')
   nltk.download('stopwords')
   nltk.download('wordnet')
   nltk.download('omw-1.4')
   ```

## Usage

### Starting the Server

```bash
python app.py
```

The server will start on `http://localhost:5000`

### API Endpoints

#### 1. Health Check
```http
GET /health
```

**Response**:
```json
{
  "status": "healthy",
  "model_status": "loaded",
  "vectorizer_status": "loaded",
  "timestamp": "2024-01-15T10:30:00"
}
```

#### 2. Analyze Single Text
```http
POST /analyze
Content-Type: application/json

{
  "text": "I love this product!"
}
```

**Response**:
```json
{
  "text": "I love this product!",
  "result": {
    "sentiment": "positive",
    "confidence": 0.85,
    "method": "ml_model"
  },
  "timestamp": "2024-01-15T10:30:00"
}
```

#### 3. Analyze Multiple Texts
```http
POST /analyze-batch
Content-Type: application/json

{
  "texts": [
    "I love this!",
    "This is terrible.",
    "It's okay."
  ]
}
```

**Response**:
```json
{
  "results": [
    {
      "index": 0,
      "text": "I love this!",
      "result": {
        "sentiment": "positive",
        "confidence": 0.9,
        "method": "ml_model"
      }
    }
  ],
  "count": 3,
  "timestamp": "2024-01-15T10:30:00"
}
```

#### 4. Collect Reddit Data
```http
POST /collect-reddit
Content-Type: application/json

{
  "subreddits": ["technology", "datascience"],
  "limit": 50
}
```

**Response**:
```json
{
  "message": "Collected 100 posts",
  "filename": "reddit_posts_collected_20240115_103000.xlsx",
  "sentiment_distribution": {
    "positive": 50,
    "negative": 30,
    "neutral": 20
  },
  "timestamp": "2024-01-15T10:30:00"
}
```

#### 5. Retrain Model
```http
POST /retrain
```

**Response**:
```json
{
  "message": "Model retrained successfully",
  "timestamp": "2024-01-15T10:30:00"
}
```

## Testing

Run the test script to verify all endpoints:

```bash
python test_api.py
```

## Model Architecture

The API uses a two-tier approach:

1. **Primary**: Logistic Regression with TF-IDF vectorization
2. **Fallback**: VADER sentiment analyzer

### Text Preprocessing Pipeline

1. **Cleaning**: Remove URLs, mentions, hashtags, special characters
2. **Normalization**: Remove stopwords, lemmatize tokens
3. **Vectorization**: TF-IDF with unigrams and bigrams
4. **Classification**: Logistic Regression

## File Structure

```
├── app.py                 # Main Flask application
├── test_api.py           # API testing script
├── requirements.txt      # Python dependencies
├── models/               # Trained model storage
│   ├── sentiment_model.pkl
│   └── tfidf_vectorizer.pkl
├── reddit_posts_*.xlsx   # Collected Reddit data
└── README_API.md         # This file
```

## Configuration

### Reddit API Credentials

The API includes hardcoded Reddit credentials for demonstration. In production, use environment variables:

```python
import os
CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
USERNAME = os.getenv("REDDIT_USERNAME")
PASSWORD = os.getenv("REDDIT_PASSWORD")
USER_AGENT = os.getenv("REDDIT_USER_AGENT")
```

### Model Parameters

- **TF-IDF**: `ngram_range=(1,2)`, `min_df=2`, `max_features=1000`
- **Logistic Regression**: `random_state=42`, `max_iter=1000`
- **VADER Thresholds**: `positive > 0.05`, `negative < -0.05`

## Error Handling

The API includes comprehensive error handling:

- **400**: Bad Request (missing fields, invalid data)
- **404**: Not Found (invalid endpoints)
- **500**: Internal Server Error (model failures, processing errors)

## Performance

- **Single Analysis**: ~50-100ms per text
- **Batch Analysis**: ~20-50ms per text (optimized)
- **Model Loading**: ~1-2 seconds (first request)
- **Training**: ~10-30 seconds (depending on data size)

## Production Deployment

For production deployment:

1. **Use Environment Variables**: Store sensitive credentials
2. **Add Authentication**: Implement API keys or OAuth
3. **Use WSGI Server**: Deploy with Gunicorn or uWSGI
4. **Add Logging**: Implement proper logging
5. **Add Monitoring**: Health checks and metrics
6. **Use HTTPS**: Secure communication
7. **Add Rate Limiting**: Prevent abuse

## Example Usage with curl

```bash
# Health check
curl http://localhost:5000/health

# Analyze text
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "I love this product!"}'

# Batch analysis
curl -X POST http://localhost:5000/analyze-batch \
  -H "Content-Type: application/json" \
  -d '{"texts": ["Great!", "Terrible!", "Okay."]}'
```

## Troubleshooting

### Common Issues

1. **Model not loading**: Check if training data exists
2. **NLTK errors**: Ensure NLTK data is downloaded
3. **Reddit API errors**: Verify credentials and rate limits
4. **Memory issues**: Reduce batch sizes or model complexity

### Debug Mode

Run with debug mode for detailed error messages:

```python
app.run(debug=True, host='0.0.0.0', port=5000)
```



