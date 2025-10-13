"""
Fast Multi-Core Sentiment Analyzer
Uses parallel processing to analyze sentiment faster
"""

from product_sentiment_analyzer import ProductSentimentAnalyzer
from multiprocessing import Pool, cpu_count
from functools import partial
import json
from datetime import datetime
import os

class FastSentimentAnalyzer(ProductSentimentAnalyzer):
    """Enhanced analyzer with multi-core processing"""
    
    def __init__(self):
        super().__init__()
        self.num_cores = cpu_count()
        print(f"[INFO] Using {self.num_cores} CPU cores for parallel processing")
    
    def analyze_items_parallel(self, items, key_themes):
        """Analyze items using all CPU cores"""
        print(f"[PROCESSING] Analyzing {len(items)} items using {self.num_cores} cores...")
        
        if len(items) == 0:
            return []
        
        # Split items into chunks for parallel processing
        chunk_size = max(1, len(items) // self.num_cores)
        
        # Create partial function with fixed parameters
        analyze_func = partial(self._analyze_item_batch, key_themes=key_themes)
        
        # Split items into chunks
        item_chunks = [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]
        
        # Process in parallel
        with Pool(processes=self.num_cores) as pool:
            results = pool.map(analyze_func, item_chunks)
        
        # Flatten results
        analyzed_items = []
        for result_batch in results:
            analyzed_items.extend(result_batch)
        
        print(f"[SUCCESS] Analyzed {len(analyzed_items)} items")
        return analyzed_items
    
    def _analyze_item_batch(self, items, key_themes):
        """Analyze a batch of items (called by each process)"""
        analyzed = []
        
        for item in items:
            # Combine title and text
            combined_text = (item.get('title', '') + " " + item.get('text', '')).strip()
            
            # Clean text
            clean_text = self.clean_text(combined_text)
            
            if not clean_text:
                continue
            
            # Get sentiment
            sentiment_label, sentiment_score = self.get_sentiment(clean_text)
            
            # Infer intent
            intent = self.infer_intent(clean_text)
            
            # Extract themes
            themes = self.extract_themes(clean_text, key_themes)
            
            analyzed.append({
                "id": item['id'],
                "type": item['type'],
                "subreddit": item['subreddit'],
                "created_utc": item['created_utc'],
                "score": item['score'],
                "text": clean_text,
                "sentiment_label": sentiment_label,
                "sentiment_score": sentiment_score,
                "intent": intent,
                "themes": themes,
                "permalink": item['permalink']
            })
        
        return analyzed
    
    def analyze_product_fast(self, product_name, time_window=30, subreddits=None, 
                            min_score=2, max_items=200, exclude_terms=None, key_themes=None):
        """Fast product analysis using parallel processing"""
        
        if subreddits is None:
            subreddits = ["all"]
        if exclude_terms is None:
            exclude_terms = []
        if key_themes is None:
            key_themes = []
        
        print(f"\n[FAST MODE] Using {self.num_cores} cores")
        
        # Collect data (single-threaded, limited by Reddit API)
        items = self.collect_reddit_data(
            product_name, time_window, subreddits, 
            min_score, max_items, exclude_terms
        )
        
        if not items:
            print("[ERROR] No items collected")
            return None, None
        
        # Deduplicate (fast operation)
        items = self.deduplicate_items(items)
        print(f"[SUCCESS] {len(items)} unique items after deduplication")
        
        # Analyze using parallel processing (FAST!)
        analyzed_items = self.analyze_items_parallel(items, key_themes)
        
        if not analyzed_items:
            print("[ERROR] No items to analyze")
            return None, None
        
        # Generate metrics (single-threaded, but fast)
        result = self.aggregate_metrics(
            analyzed_items, product_name, time_window, subreddits, key_themes
        )
        
        # Generate narrative
        narrative = self.generate_narrative(result)
        
        return result, narrative


def analyze_fast(product_name, max_items=100, time_window=30):
    """Quick function to analyze a product using all CPU cores"""
    
    print("="*70)
    print(f"FAST MULTI-CORE ANALYSIS: {product_name}")
    print("="*70)
    
    # Initialize fast analyzer
    analyzer = FastSentimentAnalyzer()
    
    # Auto-detect settings
    product_lower = product_name.lower()
    
    if any(word in product_lower for word in ['phone', 'iphone', 'samsung', 'pixel', 's25', 's24']):
        subreddits = ['android', 'samsung', 'iphone', 'smartphones', 'technology']
        key_themes = ['battery life', 'camera', 'display', 'performance', 'price', 'build quality']
    elif any(word in product_lower for word in ['laptop', 'macbook', 'thinkpad']):
        subreddits = ['laptops', 'thinkpad', 'macbook', 'technology']
        key_themes = ['battery life', 'performance', 'keyboard', 'display', 'price']
    elif any(word in product_lower for word in ['monitor', 'display']):
        subreddits = ['monitors', 'buildapc', 'pcmasterrace']
        key_themes = ['display quality', 'refresh rate', 'response time', 'price']
    else:
        subreddits = ['all']
        key_themes = ['quality', 'price', 'performance']
    
    print(f"\nSubreddits: {', '.join(subreddits)}")
    print(f"Themes: {', '.join(key_themes)}")
    print(f"Max items: {max_items}")
    print(f"Time window: {time_window} days\n")
    
    # Run fast analysis
    start_time = datetime.now()
    
    result, narrative = analyzer.analyze_product_fast(
        product_name=product_name,
        time_window=time_window,
        subreddits=subreddits,
        min_score=2,
        max_items=max_items,
        key_themes=key_themes
    )
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    if not result:
        print("[ERROR] Analysis failed")
        return
    
    # Display results
    print("\n" + "="*70)
    print("[SUCCESS] ANALYSIS COMPLETE")
    print("="*70)
    print(f"Processing time: {duration:.2f} seconds")
    
    meta = result['meta']
    summary = result['summary']
    dist = summary['overall_sentiment_distribution']
    total = dist['positive'] + dist['neutral'] + dist['negative']
    
    print(f"\nAnalyzed: {meta['sample_size']} items")
    print(f"Sentiment:")
    print(f"   Positive: {dist['positive']} ({dist['positive']/total*100:.1f}%)")
    print(f"   Neutral:  {dist['neutral']} ({dist['neutral']/total*100:.1f}%)")
    print(f"   Negative: {dist['negative']} ({dist['negative']/total*100:.1f}%)")
    print(f"   Avg Score: {summary['avg_sentiment_score']:.3f}")
    
    if summary.get('themes'):
        print(f"\nTop Themes:")
        for theme in summary['themes'][:5]:
            print(f"   • {theme['name']}: {theme['volume']} mentions")
    
    print(f"\nExecutive Summary:")
    print("-"*70)
    print(narrative)
    print("-"*70)
    
    # Save results
    os.makedirs("results", exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    product_slug = product_name.replace(' ', '_').replace('/', '_')
    output_file = f"results/fast_analysis_{product_slug}_{timestamp}.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to: {output_file}")
    print(f"Speed: {meta['sample_size']/duration:.1f} items/second")
    print("\n" + "="*70 + "\n")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python fast_analyzer.py \"Product Name\" [max_items] [time_window]")
        print("\nExample:")
        print("  python fast_analyzer.py \"Samsung S25 Ultra\" 100 30")
        sys.exit(1)
    
    product = sys.argv[1]
    max_items = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    time_window = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    
    analyze_fast(product, max_items, time_window)
