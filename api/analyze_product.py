"""
Quick Product Analysis - No config file needed!
Analyze any product by passing parameters directly
"""

import sys
from datetime import datetime
from product_sentiment_analyzer import ProductSentimentAnalyzer
import json
import os

def analyze_product_quick(product_name, subreddits=None, max_items=50, time_window=30):
    """
    Quick analysis without config file
    
    Args:
        product_name: Name of the product to analyze
        subreddits: List of subreddits or None for auto-detect
        max_items: Maximum items to collect (default: 50)
        time_window: Days to look back (default: 30)
    """
    
    # Auto-detect subreddits based on product category
    if subreddits is None:
        product_lower = product_name.lower()
        
        if any(word in product_lower for word in ['phone', 'iphone', 'samsung', 'pixel']):
            subreddits = ['android', 'iphone', 'smartphones', 'technology']
        elif any(word in product_lower for word in ['laptop', 'macbook', 'thinkpad', 'dell']):
            subreddits = ['laptops', 'thinkpad', 'macbook', 'technology']
        elif any(word in product_lower for word in ['monitor', 'display', 'screen']):
            subreddits = ['monitors', 'buildapc', 'pcmasterrace']
        elif any(word in product_lower for word in ['charger', 'adapter', 'cable']):
            subreddits = ['gadgets', 'technology', 'electronics']
        elif any(word in product_lower for word in ['tesla', 'car', 'vehicle', 'ev']):
            subreddits = ['teslamotors', 'electricvehicles', 'cars']
        elif any(word in product_lower for word in ['headphone', 'earbuds', 'airpods']):
            subreddits = ['headphones', 'audiophile', 'technology']
        else:
            subreddits = ['all']  # Search all of Reddit
    
    # Auto-detect key themes based on product category
    product_lower = product_name.lower()
    
    if any(word in product_lower for word in ['phone', 'iphone', 'samsung', 'pixel']):
        key_themes = ['battery life', 'camera', 'display', 'performance', 'price', 'build quality', 'software']
    elif any(word in product_lower for word in ['laptop', 'macbook', 'thinkpad']):
        key_themes = ['battery life', 'performance', 'keyboard', 'display', 'build quality', 'price', 'portability']
    elif any(word in product_lower for word in ['monitor', 'display']):
        key_themes = ['display quality', 'refresh rate', 'response time', 'build quality', 'price', 'HDR']
    elif any(word in product_lower for word in ['charger', 'adapter']):
        key_themes = ['charging speed', 'build quality', 'overheating', 'reliability', 'price', 'compatibility']
    elif any(word in product_lower for word in ['tesla', 'car', 'vehicle', 'ev']):
        key_themes = ['battery life', 'range', 'charging', 'autopilot', 'price', 'build quality', 'performance']
    elif any(word in product_lower for word in ['headphone', 'earbuds']):
        key_themes = ['sound quality', 'battery life', 'comfort', 'build quality', 'price', 'noise cancellation']
    else:
        key_themes = ['quality', 'price', 'performance', 'reliability', 'design']
    
    print("="*70)
    print(f"[TARGET] ANALYZING: {product_name}")
    print("="*70)
    print(f"[LOCATION] Subreddits: {', '.join(subreddits)}")
    print(f"[DATA] Max items: {max_items}")
    print(f"[DATE] Time window: {time_window} days")
    print(f"[THEME]  Key themes: {', '.join(key_themes[:5])}...")
    print("="*70 + "\n")
    
    # Initialize analyzer
    analyzer = ProductSentimentAnalyzer()
    
    # Run analysis
    try:
        result, narrative = analyzer.analyze_product(
            product_name=product_name,
            time_window=time_window,
            subreddits=subreddits,
            min_score=2,
            max_items=max_items,
            exclude_terms=[],
            key_themes=key_themes
        )
        
        if not result:
            print("[ERROR] Analysis failed - no data collected")
            return
        
        # Save results
        os.makedirs("results", exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        product_slug = product_name.replace(' ', '_').replace('/', '_')
        
        json_file = f"results/analysis_{product_slug}_{timestamp}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        txt_file = f"results/narrative_{product_slug}_{timestamp}.txt"
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(narrative)
        
        # Print summary
        print("\n" + "="*70)
        print("[DATA] ANALYSIS COMPLETE")
        print("="*70)
        
        summary = result['summary']
        dist = summary['overall_sentiment_distribution']
        total = sum(dist.values())
        
        print(f"\n[SUCCESS] Analyzed {result['meta']['sample_size']} items")
        print(f"\n[SENTIMENT] Sentiment:")
        print(f"   Positive: {dist['positive']} ({dist['positive']/total*100:.1f}%)")
        print(f"   Neutral:  {dist['neutral']} ({dist['neutral']/total*100:.1f}%)")
        print(f"   Negative: {dist['negative']} ({dist['negative']/total*100:.1f}%)")
        print(f"   Avg Score: {summary['avg_sentiment_score']:.3f}")
        
        if summary['themes']:
            print(f"\n[THEME]  Top Themes:")
            for theme in summary['themes'][:5]:
                print(f"   • {theme['name']}: {theme['volume']} mentions")
        
        print(f"\n Results saved:")
        print(f"   • {json_file}")
        print(f"   • {txt_file}")
        
        print("\n" + "="*70)
        print("[SUMMARY] EXECUTIVE NARRATIVE")
        print("="*70)
        print(narrative)
        print("="*70 + "\n")
        
    except KeyboardInterrupt:
        print("\n\n[WARNING] Analysis interrupted by user (Ctrl+C)")
        print("Partial results may be incomplete.\n")
    except Exception as e:
        print(f"\n[ERROR] Error during analysis: {e}")


def main():
    """Main entry point with command-line arguments"""
    
    if len(sys.argv) < 2:
        print("="*70)
        print("QUICK PRODUCT SENTIMENT ANALYSIS")
        print("="*70)
        print("\nUsage:")
        print("  python analyze_product.py \"Product Name\" [max_items] [time_window]")
        print("\nExamples:")
        print("  python analyze_product.py \"iPhone 15\"")
        print("  python analyze_product.py \"Ambrane 100W Charger\" 100")
        print("  python analyze_product.py \"Tesla Model 3\" 150 30")
        print("\nParameters:")
        print("  Product Name  : Name of product to analyze (required)")
        print("  max_items     : Max posts to collect (default: 50)")
        print("  time_window   : Days to look back (default: 30)")
        print("\n[TIP] Subreddits and themes are auto-detected based on product type!")
        print("="*70 + "\n")
        sys.exit(1)
    
    product_name = sys.argv[1]
    max_items = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    time_window = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    
    analyze_product_quick(product_name, max_items=max_items, time_window=time_window)


if __name__ == '__main__':
    main()
