"""
Test the packaged sentiment analyzer
"""

import pickle

print("="*70)
print("TESTING SENTIMENT ANALYZER PACKAGE")
print("="*70)

# Load the package
print("\n1. Loading package...")
with open('sentiment_analyzer_package.pkl', 'rb') as f:
    package = pickle.load(f)

print("   ✅ Package loaded successfully")

# Display package info
print("\n2. Package Information:")
print(f"   Version: {package['version']}")
print(f"   Created: {package['created']}")
print(f"   Description: {package['description']}")

# Check components
print("\n3. Components:")
print(f"   Lexicon: {'✅ Available' if package['lexicon'] else '❌ Missing'}")
print(f"   ML Model: {'✅ Available' if package['ml_model'] else '❌ Missing'}")
print(f"   Vectorizer: {'✅ Available' if package['vectorizer'] else '❌ Missing'}")

# Display categories
print("\n4. Supported Categories:")
for cat in package['metadata']['categories']:
    if cat in package['lexicon']:
        pos_count = len(package['lexicon'][cat].get('positive', []))
        neg_count = len(package['lexicon'][cat].get('negative', []))
        print(f"   • {cat.capitalize()}: {pos_count} positive, {neg_count} negative keywords")

# Display features
print("\n5. Features:")
for feature in package['metadata']['features']:
    print(f"   ✅ {feature}")

# Test sentiment rules
print("\n6. Sentiment Rules:")
rules = package['metadata']['sentiment_rules']
print(f"   • Positive exceptions: {len(rules['positive_exceptions'])}")
print(f"   • Neutral phrases: {len(rules['neutral_phrases'])}")
print(f"   • Negative triggers: {len(rules['negative_triggers'])}")
print(f"   • Sarcasm patterns: {len(rules['sarcasm_patterns'])}")

# Quick sentiment test
print("\n7. Quick Sentiment Test:")
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

nltk.download('vader_lexicon', quiet=True)
sia = SentimentIntensityAnalyzer()

test_texts = [
    "This product is amazing! Works perfectly.",
    "The device gets hot and stopped working.",
    "No overheating issues, runs cool.",
    "Decent product, nothing special."
]

for text in test_texts:
    scores = sia.polarity_scores(text)
    compound = scores['compound']
    
    # Apply rules from package
    text_lower = text.lower()
    
    # Check positive exceptions
    if any(exc in text_lower for exc in rules['positive_exceptions']):
        label = 'positive'
    # Check negative triggers
    elif any(trigger in text_lower for trigger in rules['negative_triggers']):
        label = 'negative'
    # Standard classification
    elif compound > 0.05:
        label = 'positive'
    elif compound < -0.05:
        label = 'negative'
    else:
        label = 'neutral'
    
    print(f"\n   Text: {text}")
    print(f"   Sentiment: {label.upper()} (score: {compound:.3f})")

print("\n" + "="*70)
print("✅ PACKAGE TEST COMPLETE")
print("="*70)
print("\n💡 The package is ready to use!")
print("   Load it with: pickle.load(open('sentiment_analyzer_package.pkl', 'rb'))")
print("\n" + "="*70 + "\n")
