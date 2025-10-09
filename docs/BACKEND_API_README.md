# Backend API for Product Sentiment Analysis

## 🚀 Overview

Flask-based REST API that uses the pickle file for sentiment analysis and Reddit API for data collection.

## 📦 Features

- ✅ Uses `sentiment_analyzer_package.pkl` for fast sentiment analysis
- ✅ Fetches real-time data from Reddit API
- ✅ Auto-detects subreddits and themes based on product type
- ✅ Supports 8 product categories
- ✅ RESTful API with JSON responses
- ✅ CORS enabled for frontend integration

## 🔧 Installation

```bash
pip install flask flask-cors praw pandas nltk scikit-learn
```

## 🚀 Quick Start

### 1. Start the Backend Server

```bash
python backend_api.py
```

Server will start at: `http://localhost:5000`

### 2. Test the API

```bash
# In another terminal
python test_backend_api.py
```

## 📡 API Endpoints

### GET `/`
**API Information**

```bash
curl http://localhost:5000/
```

Response:
```json
{
  "name": "Product Sentiment Analysis API",
  "version": "1.0",
  "endpoints": {...}
}
```

### GET `/health`
**Health Check**

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "analyzer": "loaded",
  "package": "loaded"
}
```

### POST `/analyze-text`
**Analyze Sentiment of Text**

```bash
curl -X POST http://localhost:5000/analyze-text \
  -H "Content-Type: application/json" \
  -d '{"text": "This product is amazing!", "category": "electronics"}'
```

Request:
```json
{
  "text": "The phone gets hot but works fine",
  "category": "electronics"
}
```

Response:
```json
{
  "text": "The phone gets hot but works fine",
  "category": "electronics",
  "sentiment": {
    "label": "positive",
    "score": 0.456
  }
}
```

### POST `/quick-analyze`
**Quick Product Analysis (Auto-detect settings)**

```bash
curl -X POST http://localhost:5000/quick-analyze \
  -H "Content-Type: application/json" \
  -d '{"product_name": "iPhone 15", "max_items": 50}'
```

Request:
```json
{
  "product_name": "iPhone 15",
  "max_items": 50
}
```

Response:
```json
{
  "success": true,
  "product": "iPhone 15",
  "auto_detected": {
    "subreddits": ["android", "iphone", "smartphones"],
    "themes": ["battery life", "camera", "display"]
  },
  "summary": {
    "overall_sentiment_distribution": {
      "positive": 25,
      "neutral": 10,
      "negative": 15
    },
    "avg_sentiment_score": 0.345
  },
  "narrative": "..."
}
```

### POST `/analyze`
**Full Custom Analysis**

```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d @request.json
```

Request:
```json
{
  "product_name": "Tesla Model 3",
  "time_window": 30,
  "subreddits": ["teslamotors", "electricvehicles"],
  "min_score": 2,
  "max_items": 100,
  "exclude_terms": [],
  "key_themes": ["battery", "range", "autopilot", "price"]
}
```

Response:
```json
{
  "success": true,
  "product": "Tesla Model 3",
  "analysis": {
    "meta": {...},
    "summary": {...},
    "quotes": [...],
    "items_scored": [...]
  },
  "narrative": "Executive summary...",
  "saved_to": "results/api_analysis_Tesla_Model_3_20251009_141500.json"
}
```

### GET `/categories`
**List Supported Categories**

```bash
curl http://localhost:5000/categories
```

Response:
```json
{
  "categories": [
    {
      "name": "electronics",
      "positive_keywords": 38,
      "negative_keywords": 52,
      "total_keywords": 90
    },
    ...
  ],
  "total": 8
}
```

### GET `/package-info`
**Get Package Information**

```bash
curl http://localhost:5000/package-info
```

Response:
```json
{
  "version": "1.0",
  "created": "2025-10-09T14:08:13",
  "categories": ["general", "electronics", ...],
  "features": [...]
}
```

### GET `/themes?category=electronics`
**Get Themes for Category**

```bash
curl http://localhost:5000/themes?category=electronics
```

Response:
```json
{
  "category": "electronics",
  "themes": ["battery life", "performance", "display", "camera"]
}
```

## 💻 Python Client Example

```python
import requests

# Analyze text
response = requests.post('http://localhost:5000/analyze-text', json={
    "text": "Amazing product! No issues at all.",
    "category": "electronics"
})
result = response.json()
print(f"Sentiment: {result['sentiment']['label']}")

# Quick product analysis
response = requests.post('http://localhost:5000/quick-analyze', json={
    "product_name": "iPhone 15",
    "max_items": 50
})
result = response.json()
print(f"Average sentiment: {result['summary']['avg_sentiment_score']}")

# Full custom analysis
response = requests.post('http://localhost:5000/analyze', json={
    "product_name": "Ambrane 100W Charger",
    "time_window": 30,
    "subreddits": ["gadgets", "technology"],
    "max_items": 100,
    "key_themes": ["charging speed", "build quality", "overheating"]
})
result = response.json()
print(result['narrative'])
```

## 🌐 JavaScript/Frontend Example

```javascript
// Analyze text
fetch('http://localhost:5000/analyze-text', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    text: "Great product, works perfectly!",
    category: "electronics"
  })
})
.then(res => res.json())
.then(data => console.log(data.sentiment));

// Quick analyze
fetch('http://localhost:5000/quick-analyze', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    product_name: "iPhone 15",
    max_items: 50
  })
})
.then(res => res.json())
.then(data => console.log(data.summary));
```

## 📊 Response Format

All endpoints return JSON with appropriate HTTP status codes:

- `200` - Success
- `400` - Bad Request (missing parameters)
- `404` - Not Found (no data collected)
- `500` - Internal Server Error

## 🔒 Security Notes

- Reddit API credentials are stored in `product_sentiment_analyzer.py`
- CORS is enabled for all origins (configure for production)
- No authentication required (add for production)

## ⚙️ Configuration

### Change Port
Edit `backend_api.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### Enable Production Mode
```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

## 📝 Files

- `backend_api.py` - Main Flask API server
- `test_backend_api.py` - API test client
- `sentiment_analyzer_package.pkl` - Sentiment analysis package
- `product_sentiment_analyzer.py` - Core analyzer (Reddit integration)

## 🐛 Troubleshooting

### Server won't start
- Check if port 5000 is already in use
- Verify Flask is installed: `pip install flask flask-cors`

### "Package not loaded" error
- Ensure `sentiment_analyzer_package.pkl` exists
- Run `python package_system.py` to create it

### "No data collected" error
- Check internet connection
- Verify Reddit API credentials
- Try different subreddits or increase max_items

## 🚀 Deployment

### Local Development
```bash
python backend_api.py
```

### Production (with Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend_api:app
```

### Docker
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "backend_api.py"]
```

## 📈 Performance

- Text analysis: ~10ms per request
- Reddit data collection: 30-120 seconds (depends on max_items)
- Package loading: ~50ms on startup

## 🎯 Use Cases

1. **Product Dashboard** - Real-time sentiment monitoring
2. **Market Research** - Analyze competitor products
3. **Customer Feedback** - Aggregate Reddit opinions
4. **Trend Analysis** - Track sentiment over time
5. **API Integration** - Embed in existing systems

---

**Ready to use!** Start the server and begin analyzing products from Reddit! 🚀
