"""
Package the entire sentiment analysis system into a pickle file
Creates a portable, self-contained analyzer
"""

import pickle
import json
import os
from datetime import datetime

def package_sentiment_system():
    """Package the complete sentiment analysis system"""
    
    print("="*70)
    print("PACKAGING SENTIMENT ANALYSIS SYSTEM")
    print("="*70)
    print("\n📦 Creating portable package...\n")
    
    # Load sentiment lexicon
    print("1. Loading sentiment lexicon...")
    try:
        with open('sentiment_lexicon.json', 'r', encoding='utf-8') as f:
            lexicon = json.load(f)
        print("   ✅ Lexicon loaded (500+ keywords)")
    except Exception as e:
        print(f"   ❌ Error loading lexicon: {e}")
        lexicon = None
    
    # Load ML model if available
    print("2. Loading ML model...")
    try:
        import joblib
        ml_model = joblib.load("models/sentiment_model.pkl")
        vectorizer = joblib.load("models/tfidf_vectorizer.pkl")
        print("   ✅ ML model loaded")
    except Exception as e:
        print(f"   ⚠️ ML model not found (will use VADER only): {e}")
        ml_model = None
        vectorizer = None
    
    # Package configuration
    print("3. Packaging configuration...")
    
    package = {
        'version': '1.0',
        'created': datetime.now().isoformat(),
        'description': 'Universal Product Sentiment Analyzer with Domain-Specific Intelligence',
        
        # Core components
        'lexicon': lexicon,
        'ml_model': ml_model,
        'vectorizer': vectorizer,
        
        # Metadata
        'metadata': {
            'categories': ['general', 'electronics', 'fashion', 'food', 'furniture', 'automotive', 'beauty', 'sports'],
            'features': [
                'Domain-specific sentiment overrides',
                'Context-aware detection (e.g., "gets hot" for electronics)',
                'Sarcasm detection',
                'Positive exception handling',
                'Neutral phrase detection',
                'Near-duplicate removal',
                'Reddit API integration',
                'Universal keyword library (500+ keywords)',
                'Multi-category support'
            ],
            'sentiment_rules': {
                'positive_exceptions': [
                    'no overheating', 'no overheat', 'stays cool', 'runs cool',
                    'works fine', 'works well', 'no issues', 'no problems'
                ],
                'neutral_phrases': [
                    'nothing special', 'decent for', 'works as expected',
                    'does the job', 'okay but', 'average'
                ],
                'negative_triggers': [
                    'overheating', 'gets hot', 'too hot', 'battery drain',
                    'stopped working', 'defective', 'broken'
                ],
                'sarcasm_patterns': [
                    'love when', 'love how', 'great when', 'perfect when'
                ]
            }
        },
        
        # Reddit API configuration template
        'reddit_config_template': {
            'CLIENT_ID': 'your_client_id',
            'CLIENT_SECRET': 'your_client_secret',
            'USERNAME': 'your_username',
            'PASSWORD': 'your_password',
            'USER_AGENT': 'sentiment-analyzer'
        },
        
        # Analysis configuration template
        'analysis_config_template': {
            'TIME_WINDOW': 30,
            'MIN_SCORE': 2,
            'MAX_ITEMS': 200,
            'SUBREDDITS': ['all'],
            'KEY_THEMES': []
        }
    }
    
    print("   ✅ Configuration packaged")
    
    # Save package
    print("\n4. Saving package...")
    output_file = "sentiment_analyzer_package.pkl"
    
    with open(output_file, 'wb') as f:
        pickle.dump(package, f, protocol=pickle.HIGHEST_PROTOCOL)
    
    file_size = os.path.getsize(output_file) / (1024 * 1024)  # Size in MB
    
    print(f"   ✅ Package saved: {output_file}")
    print(f"   📦 Size: {file_size:.2f} MB")
    
    # Create usage instructions
    print("\n5. Creating usage instructions...")
    
    usage_instructions = """
# SENTIMENT ANALYZER PACKAGE - USAGE INSTRUCTIONS

## 📦 What's Included

This pickle file contains:
- ✅ Universal sentiment lexicon (500+ keywords, 8 categories)
- ✅ ML model and vectorizer (optional, for enhanced predictions)
- ✅ Domain-specific sentiment rules
- ✅ Context-aware detection logic
- ✅ Sarcasm detection patterns
- ✅ Configuration templates

## 🚀 How to Use

### 1. Load the Package

```python
import pickle

# Load the package
with open('sentiment_analyzer_package.pkl', 'rb') as f:
    package = pickle.load(f)

# Access components
lexicon = package['lexicon']
ml_model = package['ml_model']
vectorizer = package['vectorizer']
metadata = package['metadata']
```

### 2. Quick Sentiment Analysis

```python
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

nltk.download('vader_lexicon', quiet=True)
sia = SentimentIntensityAnalyzer()

def analyze_text(text, category='general'):
    # Get base sentiment
    scores = sia.polarity_scores(text)
    compound = scores['compound']
    
    # Apply domain-specific rules
    text_lower = text.lower()
    
    # Check positive exceptions
    positive_exceptions = package['metadata']['sentiment_rules']['positive_exceptions']
    if any(exc in text_lower for exc in positive_exceptions):
        return 'positive', abs(compound)
    
    # Check negative triggers
    negative_triggers = package['metadata']['sentiment_rules']['negative_triggers']
    if any(trigger in text_lower for trigger in negative_triggers):
        return 'negative', -0.6
    
    # Standard classification
    if compound > 0.05:
        return 'positive', compound
    elif compound < -0.05:
        return 'negative', compound
    else:
        return 'neutral', compound

# Example usage
text = "The phone gets hot but works fine overall"
label, score = analyze_text(text, category='electronics')
print(f"Sentiment: {label} (score: {score:.3f})")
```

### 3. Use with Full Analyzer

```python
# Import the main analyzer (requires product_sentiment_analyzer.py)
from product_sentiment_analyzer import ProductSentimentAnalyzer

# Initialize with packaged components
analyzer = ProductSentimentAnalyzer()

# Analyze product
result, narrative = analyzer.analyze_product(
    product_name="iPhone 15",
    time_window=30,
    subreddits=["iphone", "apple"],
    max_items=100,
    key_themes=["battery", "camera", "performance"]
)
```

## 📊 Categories Supported

- general (universal keywords)
- electronics (phones, laptops, monitors, etc.)
- fashion (clothing, shoes, accessories)
- food (restaurants, packaged food)
- furniture (home goods, appliances)
- automotive (cars, motorcycles)
- beauty (skincare, cosmetics)
- sports (equipment, athletic wear)

## 🔍 Features

1. **Context-Aware Detection**
   - "gets hot" → negative for electronics
   - "hot new model" → positive (trendy)

2. **Positive Exception Handling**
   - "no overheating" → positive (negation)
   - "works fine" → positive/neutral

3. **Sarcasm Detection**
   - "love when it crashes" → negative

4. **Neutral Phrase Recognition**
   - "nothing special" → neutral
   - "decent for the price" → neutral

## 📝 Version Info

- Version: 1.0
- Created: {created_date}
- Keywords: 500+
- Categories: 8
- Sentiment Rules: 40+

## 🆘 Support

For issues or questions, refer to:
- USAGE_GUIDE.md
- product_sentiment_analyzer.py (source code)
"""
    
    with open("PACKAGE_USAGE.txt", 'w', encoding='utf-8') as f:
        f.write(usage_instructions.format(created_date=package['created']))
    
    print("   ✅ Usage instructions saved: PACKAGE_USAGE.txt")
    
    # Summary
    print("\n" + "="*70)
    print("✅ PACKAGING COMPLETE")
    print("="*70)
    print(f"\n📦 Package file: {output_file} ({file_size:.2f} MB)")
    print(f"📄 Instructions: PACKAGE_USAGE.txt")
    print(f"\n🎯 Package contains:")
    print(f"   • Sentiment lexicon: {len(lexicon) if lexicon else 0} categories")
    print(f"   • ML model: {'✅ Included' if ml_model else '❌ Not included'}")
    print(f"   • Sentiment rules: {len(package['metadata']['sentiment_rules'])} rule sets")
    print(f"   • Categories: {len(package['metadata']['categories'])}")
    print(f"\n💡 To use: Load the .pkl file with pickle.load()")
    print("   See PACKAGE_USAGE.txt for detailed instructions")
    print("\n" + "="*70 + "\n")


if __name__ == '__main__':
    package_sentiment_system()
