# Product Sentiment Analyzer - Usage Guide

## 🎯 What This Does

This is a **complete product sentiment analysis system** with **domain-specific intelligence** that:
1. Collects Reddit posts/comments about any product
2. Analyzes sentiment with **context-aware detection** (e.g., "gets hot" = negative for electronics)
3. Detects **sarcasm** and applies sentiment overrides
4. Removes **near-duplicate** posts using text similarity
5. Generates actionable insights with "fix vs amplify" recommendations
6. Outputs structured JSON + executive narrative

### 🔥 Domain-Specific Features
- **Thermal Issues**: "overheating", "gets hot", "too hot" → automatically classified as **negative**
- **Context Awareness**: "hot new model" vs "phone gets hot" → correctly distinguished
- **Sarcasm Detection**: "love when my phone crashes" → detected as **negative**
- **Problem Leaning**: Ambiguous sentiment + problem words → leans **negative**
- **Hardware Issues**: "battery drain", "screen crack", "not working" → **negative**

## 🚀 Quick Start (3 Steps)

### Step 1: Edit Configuration
Edit `config.json` with your product details:

```json
{
  "PRODUCT_NAME": "Your Product Name",
  "TIME_WINDOW": 30,
  "SUBREDDITS": ["relevant", "subreddits"],
  "MIN_SCORE": 2,
  "MAX_ITEMS": 200,
  "KEY_THEMES": ["theme1", "theme2", "theme3"]
}
```

### Step 2: Run Analysis
```bash
python run_analysis.py
```

### Step 3: Check Results
Results saved in `results/` directory:
- JSON file with complete data
- Text file with executive summary

## 📋 Available Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `run_analysis.py` | **Main script** - Full Reddit analysis | `python run_analysis.py config.json` |
| `quick_demo.py` | Demo with sample data (no API) | `python quick_demo.py` |
| `test_analyzer.py` | Test basic functionality | `python test_analyzer.py` |
| `test_domain_sentiment.py` | **Test domain-specific features** | `python test_domain_sentiment.py` |
| `product_sentiment_analyzer.py` | Core library (import in your code) | See examples below |

## 🔧 Configuration Options

### Product Settings
- **PRODUCT_NAME**: Product to analyze (e.g., "iPhone 15", "Tesla Model 3")
- **TIME_WINDOW**: Days to look back (e.g., 30, 60, 90)

### Reddit Settings
- **SUBREDDITS**: List of subreddits or `["all"]` for site-wide search
- **MIN_SCORE**: Minimum upvotes (filters noise)
- **MAX_ITEMS**: Maximum posts/comments to collect

### Analysis Settings
- **KEY_THEMES**: List of themes to track (e.g., "battery life", "pricing")
- **EXCLUDE_TERMS**: Terms to exclude from search (optional)

## 📊 Output Format

### JSON Structure
```json
{
  "meta": {
    "product": "Product Name",
    "sample_size": 150,
    "subreddits": ["sub1", "sub2"]
  },
  "summary": {
    "overall_sentiment_distribution": {
      "positive": 92,
      "neutral": 31,
      "negative": 27
    },
    "avg_sentiment_score": 0.34,
    "top_phrases": {
      "positive": ["great battery", "amazing camera"],
      "negative": ["too expensive", "overheating issue"]
    },
    "themes": [
      {
        "name": "battery life",
        "volume": 45,
        "sentiment_mix": {"positive": 30, "neutral": 10, "negative": 5}
      }
    ],
    "actions": {
      "fix_first": ["Top 3 issues to address"],
      "amplify": ["Top 3 strengths to promote"]
    }
  },
  "quotes": [
    {
      "sentiment": "positive",
      "excerpt": "Quote text...",
      "permalink": "https://reddit.com/..."
    }
  ],
  "items_scored": [...]
}
```

### Executive Narrative
Concise ≤200 word summary with:
- Sample size and sources
- Overall sentiment percentages
- Key concerns to fix
- Key strengths to amplify
- Top themes discussed

## 💻 Programmatic Usage

```python
from product_sentiment_analyzer import ProductSentimentAnalyzer

# Initialize
analyzer = ProductSentimentAnalyzer()

# Run analysis
result, narrative = analyzer.analyze_product(
    product_name="MacBook Pro M3",
    time_window=30,
    subreddits=["apple", "macbook"],
    min_score=5,
    max_items=150,
    key_themes=["performance", "battery", "price"]
)

# Access results
print(f"Sentiment: {result['summary']['avg_sentiment_score']}")
print(f"Sample: {result['meta']['sample_size']} items")

# Get specific insights
positive_count = result['summary']['overall_sentiment_distribution']['positive']
themes = result['summary']['themes']
fixes = result['summary']['actions']['fix_first']
```

## 🎨 Example Use Cases

### 1. Product Launch Monitoring
```json
{
  "PRODUCT_NAME": "iPhone 15",
  "TIME_WINDOW": 7,
  "SUBREDDITS": ["apple", "iphone", "technology"],
  "KEY_THEMES": ["battery", "camera", "price", "design"]
}
```

### 2. Competitor Analysis
```json
{
  "PRODUCT_NAME": "Tesla Model 3 vs Model Y",
  "SUBREDDITS": ["teslamotors", "electricvehicles"],
  "KEY_THEMES": ["range", "price", "interior", "autopilot"]
}
```

### 3. Feature Feedback
```json
{
  "PRODUCT_NAME": "iOS 17",
  "SUBREDDITS": ["ios", "apple"],
  "KEY_THEMES": ["widgets", "lock screen", "battery drain", "bugs"]
}
```

## 🔍 Understanding the Analysis

### Sentiment Labels
- **Positive**: Compound score > 0.05
- **Neutral**: Compound score between -0.05 and 0.05
- **Negative**: Compound score < -0.05

### Intent Classification
- **Bug report**: "bug", "error", "crash", "broken"
- **Feature request**: "wish", "should add", "feature request"
- **Praise**: "love", "amazing", "excellent", "best"
- **Complaint**: "disappointed", "terrible", "worst"
- **Comparison**: "vs", "compared to", "better than"
- **Purchase intent**: "buy", "worth it", "recommend"
- **Usage tip**: "tip", "trick", "how to", "guide"

### Theme Detection
Themes are detected by keyword matching in text. You can customize themes in config.

## ⚠️ Important Notes

### Sample Size
- **<30 items**: Low confidence warning
- **30-100 items**: Moderate confidence
- **100+ items**: Good confidence

### Sarcasm Handling
The system is conservative and prefers neutral classification when uncertain about sarcasm.

### Rate Limits
Reddit API has rate limits. Large collections may take several minutes.

### Privacy
Usernames are automatically removed from quotes in the output.

## 🐛 Troubleshooting

### "No items collected"
- Verify product name spelling
- Try broader subreddits: `["all"]`
- Lower `MIN_SCORE` threshold
- Increase `TIME_WINDOW`

### "Low confidence warning"
- Increase `MAX_ITEMS`
- Expand `SUBREDDITS` list
- Reduce `MIN_SCORE`

### Reddit API errors
- Check internet connection
- Verify credentials in `product_sentiment_analyzer.py`
- Wait if rate limited (temporary)

## 📚 Files Overview

```
├── product_sentiment_analyzer.py  # Core analyzer class
├── run_analysis.py                # CLI interface
├── quick_demo.py                  # Demo with sample data
├── test_analyzer.py               # Basic tests
├── config.json                    # Your configuration
├── config_template.json           # Configuration template
├── PRODUCT_ANALYSIS_README.md     # Detailed documentation
├── USAGE_GUIDE.md                 # This file
└── results/                       # Output directory
    ├── sentiment_analysis_*.json  # Analysis results
    └── narrative_*.txt            # Executive summaries
```

## 🎓 Advanced Customization

### Add Custom Intent Patterns
Edit `infer_intent()` in `product_sentiment_analyzer.py`:

```python
def infer_intent(self, text):
    text_lower = text.lower()
    if 'your pattern' in text_lower:
        return "your custom intent"
    # ... existing patterns
```

### Adjust Sentiment Thresholds
Edit `get_sentiment()` to change thresholds:

```python
if compound > 0.1:  # More strict positive
    label = "positive"
```

### Add Custom Theme Detection
Edit `extract_themes()` for advanced matching:

```python
# Add synonym matching, regex patterns, etc.
```

## 📞 Support

For issues or questions:
1. Check `PRODUCT_ANALYSIS_README.md` for detailed docs
2. Run `python test_analyzer.py` to verify setup
3. Try `python quick_demo.py` for a working example

## 🎉 Quick Examples

### Example 1: Analyze a Product
```bash
# Edit config.json with your product
python run_analysis.py
```

### Example 2: Run Demo
```bash
python quick_demo.py
```

### Example 3: Test Setup
```bash
python test_analyzer.py
```

---

**Ready to analyze?** Edit `config.json` and run `python run_analysis.py`! 🚀
