# TrueView Sentiment Analysis - Usage Guide

## 🚀 Quick Start

### 1. Start the Backend Server
```bash
cd c:\Users\aksha\Sentiment_Analysis_on_social_media_data
python start_backend.py
```

**Expected Output:**
```
[SUCCESS] initialized analyzer (single-core mode for compatibility)
[SERVER] Backend API ready!
* Running on http://127.0.0.1:5000
```

### 2. Open the Frontend
```bash
cd Frontend
start dashboard.html
```
Or double-click `dashboard.html` in File Explorer.

---

## 📊 Features

### **1. Product Sentiment Search** 🔍
Search for any product and analyze Reddit discussions.

**How to Use:**
1. Enter product name in the search box (e.g., "iPhone 15", "Ryzen 5600X")
2. Click "Search Product" or press Enter
3. Confirm the analysis
4. Wait 30-60 seconds for Reddit data collection
5. View results on the results page

**Examples:**
- `iPhone 15`
- `AMD Ryzen 5 5600X`
- `Tesla Model 3`
- `PlayStation 5`
- `MacBook Pro M3`

**Tips:**
- Use shorter, common names (e.g., "iPhone 15" not "Apple iPhone 15 Pro Max 256GB...")
- Products must have Reddit discussions
- Analysis takes 30-60 seconds

---

### **2. Text Sentiment Analysis** 💬
Analyze sentiment of any text instantly.

**How to Use:**
1. Enter text in the textarea (up to 1000 characters)
2. Click "Analyze Sentiment"
3. View results with sentiment breakdown

**Examples:**
- `"I love this new feature! It's amazing and works perfectly."`
- `"This product is terrible. Worst purchase ever."`
- `"It's okay, nothing special but gets the job done."`

---

### **3. Dashboard Metrics** 📈
Real-time backend status and analysis statistics.

**Cards:**
- **Posts Analyzed** - Count from last product analysis
- **Positive Sentiment** - Percentage from last analysis
- **Backend Status** - Online/Offline indicator
- **Package Version** - Current analyzer version
- **Categories** - Available product categories
- **System Status** - Health check indicator

**Refresh:**
Click "Refresh" quick action to update all metrics.

---

## 🎯 Using the CLI Tool

For command-line interface:

```bash
python product_search_cli.py
```

**Features:**
- Interactive product search
- Real-time progress updates
- Detailed console output
- Same backend API as web interface

**Example Session:**
```
Welcome to the Product Search CLI!
Enter the product name you want to search for.

Enter product name (or 'exit' to quit): iPhone 15
======================================================================
[SEARCH] Searching for product: iPhone 15
======================================================================

[INFO] This may take 30-60 seconds to collect and analyze Reddit data...

======================================================================
[SUCCESS] ANALYSIS COMPLETE
======================================================================

[PRODUCT] iPhone 15

[SAMPLE SIZE] 98 items analyzed

[SENTIMENT DISTRIBUTION]
   Positive: 45 (45.9%)
   Neutral:  30 (30.6%)
   Negative: 23 (23.5%)
   Avg Score: 0.234

[TOP THEMES]
   - battery life: 23 mentions
   - camera: 18 mentions
   - price: 15 mentions

[EXECUTIVE SUMMARY]
----------------------------------------------------------------------
Analyzed 98 Reddit posts/comments from all over last 30 days.
Overall sentiment: 46% positive, 23% negative (avg score: 0.23).
...
----------------------------------------------------------------------

[SAVED TO] results/api_analysis_iPhone_15_20251010_102230.json
======================================================================
```

---

## 📁 Output Files

### Results Location
All analysis results are saved to:
```
c:\Users\aksha\Sentiment_Analysis_on_social_media_data\results\
```

### File Format
```
api_analysis_<product_name>_<timestamp>.json
```

**Example:**
```
api_analysis_iPhone_15_20251010_102230.json
```

### JSON Structure
```json
{
  "meta": {
    "product": "iPhone 15",
    "time_window": "last 30 days",
    "sample_size": 98,
    "subreddits": ["all"]
  },
  "summary": {
    "overall_sentiment_distribution": {
      "positive": 45,
      "neutral": 30,
      "negative": 23
    },
    "avg_sentiment_score": 0.234,
    "top_phrases": {
      "positive": ["great camera", "love battery"],
      "negative": ["too expensive", "overheating issues"]
    },
    "themes": [
      {
        "name": "battery life",
        "volume": 23,
        "sentiment_mix": {...}
      }
    ]
  },
  "quotes": [...],
  "items_scored": [...]
}
```

---

## 🔧 Configuration

### Backend Settings
Edit `api/backend_api.py`:
- Port: Default `5000`
- CORS: Enabled for all origins
- Multi-core: Disabled (Windows compatibility)

### Analysis Parameters
When calling the API:
```javascript
{
  "product_name": "iPhone 15",
  "max_items": 100,        // Max posts to collect
  "time_window": 30,       // Days to look back
  "subreddits": ["all"],   // Subreddits to search
  "min_score": 2,          // Minimum post score
  "key_themes": []         // Optional themes to track
}
```

---

## ❌ Troubleshooting

### Backend Won't Start
**Error:** `ModuleNotFoundError: No module named 'flask'`
**Solution:**
```bash
pip install flask flask-cors praw nltk scikit-learn pandas
```

### No Data Found
**Error:** "No data collected from Reddit"
**Solutions:**
- Use shorter product name
- Check if product has Reddit discussions
- Try different subreddits
- Increase `max_items` or `time_window`

### Frontend Can't Connect
**Error:** "Cannot connect to backend API"
**Solutions:**
- Make sure backend is running (`python start_backend.py`)
- Check backend is on `http://localhost:5000`
- Check browser console for CORS errors

### Analysis Takes Too Long
**Issue:** Analysis stuck or very slow
**Solutions:**
- Reduce `max_items` (default: 100)
- Check internet connection
- Reddit API might be slow
- Single-core mode is slower but stable

---

## 📊 API Endpoints

### GET /
API information and available endpoints

### GET /health
```json
{
  "status": "healthy",
  "analyzer": "loaded",
  "package": "loaded",
  "timestamp": "2025-10-10T10:22:00"
}
```

### GET /package-info
```json
{
  "version": "2.0",
  "categories": ["electronics", "smartphones", "laptops", ...],
  "features": {...}
}
```

### POST /analyze-text
**Request:**
```json
{
  "text": "I love this product!",
  "category": "general"
}
```

**Response:**
```json
{
  "sentiment": {
    "label": "positive",
    "score": 0.789
  },
  "timestamp": "2025-10-10T10:22:00"
}
```

### POST /analyze
**Request:**
```json
{
  "product_name": "iPhone 15",
  "max_items": 100,
  "time_window": 30,
  "subreddits": ["all"],
  "min_score": 2
}
```

**Response:**
```json
{
  "success": true,
  "product": "iPhone 15",
  "analysis": {...},
  "narrative": "...",
  "saved_to": "results/...",
  "timestamp": "2025-10-10T10:22:00"
}
```

---

## 🎓 Tips & Best Practices

### Product Names
✅ **Good:**
- iPhone 15
- Ryzen 5600X
- Tesla Model 3
- PlayStation 5

❌ **Bad:**
- Apple iPhone 15 Pro Max 256GB Space Black (100-100000065BOX)
- AMD Ryzen 5 5600X Desktop Processor 6 cores 12 Threads...

### Analysis Parameters
- **Small sample (50-100):** Fast, less accurate
- **Medium sample (100-200):** Balanced
- **Large sample (200+):** Slow, more accurate

### Subreddits
- `["all"]` - Search all of Reddit (recommended)
- `["apple", "iphone"]` - Specific communities
- `["technology", "gadgets"]` - Tech-focused

---

## 📞 Support

- **GitHub:** https://github.com/Desapphire/Sentiment_Analysis_on_social_media_data
- **Email:** support.trueview@gmail.com
- **Issues:** Report bugs on GitHub

---

**Happy Analyzing! 🎉**
