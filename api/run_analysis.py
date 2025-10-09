"""
Product Sentiment Analysis CLI
Run sentiment analysis on Reddit data for any product
"""

import json
import sys
from datetime import datetime
from product_sentiment_analyzer import ProductSentimentAnalyzer


def load_config(config_file="config.json"):
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"[ERROR] Config file '{config_file}' not found.")
        print("[TIP] Create a config.json file based on config_template.json")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"[ERROR] Invalid JSON in config file: {e}")
        sys.exit(1)


def save_results(result, narrative, product_name):
    """Save results to files"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    product_slug = product_name.replace(' ', '_').replace('/', '_')
    
    # Save JSON
    json_file = f"results/sentiment_analysis_{product_slug}_{timestamp}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    # Save narrative
    txt_file = f"results/narrative_{product_slug}_{timestamp}.txt"
    with open(txt_file, 'w', encoding='utf-8') as f:
        f.write(narrative)
    
    return json_file, txt_file


def print_summary(result):
    """Print a quick summary to console"""
    meta = result['meta']
    summary = result['summary']
    
    print(f"\n{'='*70}")
    print(f"ANALYSIS SUMMARY: {meta['product']}")
    print(f"{'='*70}")
    
    print(f"\n[DATA] Sample: {meta['sample_size']} items from {', '.join(meta['subreddits'][:3])}")
    
    dist = summary['overall_sentiment_distribution']
    total = sum(dist.values())
    
    print(f"\n[SENTIMENT] Sentiment Distribution:")
    print(f"   [SUCCESS] Positive: {dist['positive']} ({dist['positive']/total*100:.1f}%)")
    print(f"    Neutral:  {dist['neutral']} ({dist['neutral']/total*100:.1f}%)")
    print(f"   [ERROR] Negative: {dist['negative']} ({dist['negative']/total*100:.1f}%)")
    print(f"   [METRIC] Avg Score: {summary['avg_sentiment_score']:.3f}")
    
    if summary['themes']:
        print(f"\n[THEME]  Top Themes:")
        for theme in summary['themes'][:5]:
            print(f"   • {theme['name']}: {theme['volume']} mentions")
    
    print(f"\n[FIX] Top Issues to Fix:")
    for i, issue in enumerate(summary['actions']['fix_first'][:3], 1):
        print(f"   {i}. {issue[:80]}...")
    
    print(f"\n[FEATURE] Top Strengths to Amplify:")
    for i, strength in enumerate(summary['actions']['amplify'][:3], 1):
        print(f"   {i}. {strength[:80]}...")
    
    print(f"\n{'='*70}\n")


def main():
    """Main CLI entry point"""
    import os
    
    # Create results directory
    os.makedirs("results", exist_ok=True)
    
    # Load configuration
    config_file = sys.argv[1] if len(sys.argv) > 1 else "config.json"
    print(f"[LIST] Loading configuration from: {config_file}")
    config = load_config(config_file)
    
    # Initialize analyzer
    analyzer = ProductSentimentAnalyzer()
    
    # Run analysis
    print(f"\n{'='*70}")
    print(f"[TARGET] Analyzing: {config['PRODUCT_NAME']}")
    print(f"{'='*70}\n")
    
    result, narrative = analyzer.analyze_product(
        product_name=config['PRODUCT_NAME'],
        time_window=config.get('TIME_WINDOW', 30),
        subreddits=config.get('SUBREDDITS', ['all']),
        min_score=config.get('MIN_SCORE', 1),
        max_items=config.get('MAX_ITEMS', 200),
        exclude_terms=config.get('EXCLUDE_TERMS', []),
        key_themes=config.get('KEY_THEMES', [])
    )
    
    if not result:
        print("[ERROR] Analysis failed - no data collected")
        sys.exit(1)
    
    # Save results
    json_file, txt_file = save_results(result, narrative, config['PRODUCT_NAME'])
    
    # Print summary
    print_summary(result)
    
    # Print narrative
    print("[SUMMARY] EXECUTIVE NARRATIVE:")
    print("-" * 70)
    print(narrative)
    print("-" * 70)
    
    print(f"\n[SUCCESS] Results saved:")
    print(f"   [FILE] JSON: {json_file}")
    print(f"   [FILE] Text: {txt_file}")
    print(f"\n[COMPLETE] Analysis complete!\n")


if __name__ == '__main__':
    main()
