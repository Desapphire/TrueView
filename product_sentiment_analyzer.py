import praw
import pandas as pd
import re
import json
from datetime import datetime, timezone, timedelta
from collections import Counter, defaultdict
from multiprocessing import Pool, cpu_count
from functools import partial
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import CountVectorizer
import joblib
import os
import warnings
from dotenv import load_dotenv
warnings.filterwarnings('ignore')

class ProductSentimentAnalyzer:
    """
    Reddit sentiment analysis assistant for consumer product feedback.
    
    Features:
    - Domain-specific sentiment analysis with context awareness
    - Handles electronics-specific terms (e.g., "gets hot" = negative)
    - Sarcasm detection
    - Near-duplicate detection
    - Theme extraction and aggregation
    - Analytical, objective tone with no hallucination
    """
    
    def __init__(self, use_multicore=True):
        """Initialize the sentiment analyzer with domain-specific rules"""
        print("[INIT] Initializing Product Sentiment Analyzer...")
        
        # Load environment variables
        load_dotenv()
        
        # Multi-core processing setup
        self.use_multicore = use_multicore
        self.num_cores = cpu_count() if use_multicore else 1
        if use_multicore:
            print(f"[INFO] Using {self.num_cores} CPU cores for parallel processing")
        
        # Download NLTK resources
        nltk.download('vader_lexicon', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        nltk.download('omw-1.4', quiet=True)
        nltk.download('punkt', quiet=True)
        
        self.sia = SentimentIntensityAnalyzer()
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        
        # Load sentiment lexicon
        self.lexicon = self._load_sentiment_lexicon()
        
        # Try to load ML model if available
        self.ml_model = None
        self.vectorizer = None
        try:
            self.ml_model = joblib.load("models/sentiment_model.pkl")
            self.vectorizer = joblib.load("models/tfidf_vectorizer.pkl")
            print("[SUCCESS] Loaded ML model")
        except:
            print("[WARNING] ML model not found, using VADER only")
    
    def _load_sentiment_lexicon(self):
        """Load the universal sentiment keyword library"""
        try:
            with open('sentiment_lexicon.json', 'r', encoding='utf-8') as f:
                lexicon = json.load(f)
            print("[SUCCESS] Loaded sentiment lexicon")
            return lexicon
        except FileNotFoundError:
            print("[WARNING] sentiment_lexicon.json not found, using basic rules only")
            return None
        except Exception as e:
            print(f"[WARNING] Error loading lexicon: {e}")
            return None
    
    def clean_text(self, text):
        """Clean and preprocess text - removes URLs, emojis, usernames, markdown"""
        if not isinstance(text, str):
            return ""
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        # Remove mentions
        text = re.sub(r'@\w+', '', text)
        text = re.sub(r'u/\w+', '', text)
        text = re.sub(r'r/\w+', '', text)
        # Remove markdown symbols (**, *, ~~, `, etc.)
        text = re.sub(r'\*\*|\*|~~|`', '', text)
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)  # [text](url) -> text
        # Remove emojis and special characters
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def get_sentiment(self, text, product_category="general"):
        """Get sentiment label and score with domain-specific overrides and lexicon"""
        if not isinstance(text, str) or not text.strip():
            return "neutral", 0.0
        
        text_lower = text.lower()
        
        # Load negative terms from lexicon if available
        if self.lexicon:
            # Get category-specific negative terms
            negative_terms = self.lexicon.get(product_category, {}).get('negative', [])
            negative_terms.extend(self.lexicon.get('general', {}).get('negative', []))
            
            # Get context-specific overrides
            domain_overrides = self.lexicon.get('domain_specific_overrides', {})
            
            # Get sarcasm patterns
            sarcasm_data = self.lexicon.get('sarcasm_patterns', {})
            sarcasm_patterns = sarcasm_data.get('positive_word_negative_context', [])
            negative_triggers = sarcasm_data.get('negative_triggers', [])
        else:
            # Fallback to hardcoded terms
            negative_terms = [
                'overheating', 'overheat', 'gets hot', 'too hot', 'getting hot',
                'thermal throttling', 'burning', 'temperature warning', 'heat issue',
                'phone is hot', 'device is hot', 'runs hot', 'heating up',
                'battery drain', 'drains fast', 'terrible battery', 'poor battery',
                'screen crack', 'broken screen', 'defective', 'stopped working',
                'not working', 'doesnt work', 'does not work', 'failed', 'failure'
            ]
            sarcasm_patterns = [
                'love when', 'love how', 'great when', 'amazing when',
                'perfect when', 'just what i wanted'
            ]
            negative_triggers = ['crash', 'break', 'fail', 'melt', 'burn', 'die', 'freeze']
            domain_overrides = {
                'hot': {
                    'positive_contexts': ['hot new', 'looks hot', 'hot deal', 'hot topic', 'hot model', 'hot design'],
                    'negative_contexts': ['gets hot', 'too hot', 'phone is hot', 'device is hot', 'runs hot']
                }
            }
        
        # POSITIVE EXCEPTIONS - Check first to avoid false negatives
        positive_exceptions = [
            'no overheating', 'no overheat', 'doesnt overheat', 'does not overheat',
            'stays cool', 'runs cool', 'no heat', 'no heating',
            'not hot', 'not too hot', 'not getting hot',
            'works fine', 'works well', 'works as expected', 'works perfectly',
            'no issues', 'no problems', 'no concerns'
        ]
        
        has_positive_exception = any(exc in text_lower for exc in positive_exceptions)
        
        # NEUTRAL PHRASES - Indicate acceptable/average performance
        neutral_phrases = [
            'nothing special', 'not bad', 'not great', 'just okay',
            'works as expected', 'does the job', 'decent for',
            'gets warm but', 'warm but', 'not too hot though',
            'acceptable', 'average', 'okay but'
        ]
        
        has_neutral_phrase = any(phrase in text_lower for phrase in neutral_phrases)
        
        # Check for domain-specific context overrides (e.g., "hot")
        # But skip if positive exception is present
        if not has_positive_exception:
            for term, contexts in domain_overrides.items():
                positive_contexts = contexts.get('positive_contexts', [])
                negative_contexts = contexts.get('negative_contexts', [])
                
                has_positive_context = any(ctx in text_lower for ctx in positive_contexts)
                has_negative_context = any(ctx in text_lower for ctx in negative_contexts)
                
                # Only apply negative override if truly negative context
                if has_negative_context and not has_positive_context:
                    # Check for mitigating language
                    mitigating = ['but', 'though', 'however', 'not too', 'just', 'slightly', 'a bit']
                    has_mitigating = any(word in text_lower for word in mitigating)
                    
                    if not has_mitigating:
                        return "negative", -0.6
        
        # Check for general negative terms (but respect positive exceptions)
        if not has_positive_exception:
            has_negative_term = any(term in text_lower for term in negative_terms)
            if has_negative_term:
                # Check if it's in a positive context
                all_positive_contexts = []
                for contexts in domain_overrides.values():
                    all_positive_contexts.extend(contexts.get('positive_contexts', []))
                
                has_positive_context = any(ctx in text_lower for ctx in all_positive_contexts)
                
                # Check for negation of negative terms
                negation_words = ['no ', 'not ', 'never ', 'without ', 'doesnt ', 'does not ']
                has_negation = any(neg in text_lower for neg in negation_words)
                
                if not has_positive_context and not has_negation:
                    return "negative", -0.6
        
        # Detect sarcasm patterns
        is_sarcastic = False
        for pattern in sarcasm_patterns:
            if pattern in text_lower:
                pattern_pos = text_lower.find(pattern)
                snippet = text_lower[pattern_pos:pattern_pos+100]
                if any(neg in snippet for neg in negative_triggers):
                    is_sarcastic = True
                    break
        
        if is_sarcastic:
            return "negative", -0.5
        
        # Use VADER for standard sentiment analysis
        scores = self.sia.polarity_scores(text)
        compound = scores['compound']
        
        # Lexicon-based keyword counting for confidence boost
        if self.lexicon:
            positive_keywords = self.lexicon.get(product_category, {}).get('positive', [])
            positive_keywords.extend(self.lexicon.get('general', {}).get('positive', []))
            negative_keywords = self.lexicon.get(product_category, {}).get('negative', [])
            negative_keywords.extend(self.lexicon.get('general', {}).get('negative', []))
            
            pos_count = sum(1 for word in positive_keywords if word in text_lower)
            neg_count = sum(1 for word in negative_keywords if word in text_lower)
            
            # Adjust compound score based on keyword counts
            if pos_count > neg_count and compound < 0.3:
                compound = min(compound + 0.1 * (pos_count - neg_count), 0.8)
            elif neg_count > pos_count and compound > -0.3:
                compound = max(compound - 0.1 * (neg_count - pos_count), -0.8)
        
        # Handle neutral phrases explicitly
        if has_neutral_phrase and -0.2 <= compound <= 0.2:
            # Force neutral for phrases like "nothing special", "decent for the price"
            return "neutral", 0.0
        
        # Check for ambiguous sentiment with problem mentions
        # But don't override if there's a positive exception
        if not has_positive_exception:
            problem_words = ['issue', 'problem', 'concern', 'worry', 'disappointed', 'frustrat']
            has_problem = any(word in text_lower for word in problem_words)
            
            if has_problem and -0.05 <= compound <= 0.15:
                compound = min(compound, -0.1)
        
        # Determine label with adjusted thresholds
        if compound > 0.05:
            label = "positive"
        elif compound < -0.05:
            label = "negative"
        else:
            label = "neutral"
        
        return label, compound
    
    def infer_intent(self, text):
        """Infer user intent from text"""
        text_lower = text.lower()
        
        # Intent patterns
        if any(word in text_lower for word in ['bug', 'error', 'broken', 'crash', 'issue', 'problem', 'not working']):
            return "bug report"
        elif any(word in text_lower for word in ['wish', 'would be nice', 'feature request', 'should add', 'need to add']):
            return "feature request"
        elif any(word in text_lower for word in ['love', 'amazing', 'excellent', 'perfect', 'best', 'great']):
            return "praise"
        elif any(word in text_lower for word in ['disappointed', 'terrible', 'worst', 'awful', 'hate', 'regret']):
            return "complaint"
        elif any(word in text_lower for word in ['vs', 'versus', 'compared to', 'better than', 'worse than']):
            return "comparison"
        elif any(word in text_lower for word in ['buy', 'purchase', 'worth it', 'should i get', 'recommend']):
            return "purchase intent"
        elif any(word in text_lower for word in ['tip', 'trick', 'how to', 'guide', 'tutorial', 'protip']):
            return "usage tip"
        else:
            return "other"
    
    def extract_themes(self, text, key_themes):
        """Extract themes from text"""
        text_lower = text.lower()
        found_themes = []
        
        for theme in key_themes:
            theme_lower = theme.lower()
            # Check for theme or related words
            if theme_lower in text_lower:
                found_themes.append(theme)
        
        return found_themes
    
    def collect_reddit_data(self, product_name, time_window_days, subreddits, 
                           min_score, max_items, exclude_terms):
        """Collect Reddit posts and comments about a product"""
        print(f"[FETCH] Collecting Reddit data for '{product_name}'...")
        
        # Reddit API credentials from environment variables
        CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
        CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
        USERNAME = os.getenv("REDDIT_USERNAME")
        PASSWORD = os.getenv("REDDIT_PASSWORD")
        USER_AGENT = os.getenv("REDDIT_USER_AGENT", "product-sentiment-analyzer by u/No_Stage6370")
        
        if not all([CLIENT_ID, CLIENT_SECRET, USERNAME, PASSWORD]):
            print("[ERROR] Missing Reddit API credentials in environment variables")
            return []
        
        reddit = praw.Reddit(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            username=USERNAME,
            password=PASSWORD,
            user_agent=USER_AGENT
        )
        
        # Calculate time threshold
        time_threshold = datetime.now(timezone.utc) - timedelta(days=time_window_days)
        
        items = []
        search_query = product_name
        
        # Add exclusions to query
        if exclude_terms:
            for term in exclude_terms:
                search_query += f" NOT {term}"
        
        # Search in specified subreddits
        if "all" in subreddits:
            subreddit_obj = reddit.subreddit("all")
        else:
            subreddit_obj = reddit.subreddit("+".join(subreddits))
        
        try:
            # Search posts
            for post in subreddit_obj.search(search_query, limit=max_items, time_filter="month"):
                post_time = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)
                
                if post_time < time_threshold:
                    continue
                
                if post.score < min_score:
                    continue
                
                items.append({
                    "id": post.id,
                    "type": "post",
                    "subreddit": post.subreddit.display_name,
                    "title": post.title,
                    "text": getattr(post, "selftext", ""),
                    "score": post.score,
                    "created_utc": post_time.isoformat(),
                    "permalink": f"https://reddit.com{post.permalink}"
                })
                
                # Collect top comments from each post
                try:
                    post.comments.replace_more(limit=0)
                    for comment in post.comments.list()[:5]:  # Top 5 comments per post
                        comment_time = datetime.fromtimestamp(comment.created_utc, tz=timezone.utc)
                        
                        if comment_time < time_threshold:
                            continue
                        
                        if comment.score < min_score:
                            continue
                        
                        items.append({
                            "id": comment.id,
                            "type": "comment",
                            "subreddit": post.subreddit.display_name,
                            "title": "",
                            "text": comment.body,
                            "score": comment.score,
                            "created_utc": comment_time.isoformat(),
                            "permalink": f"https://reddit.com{comment.permalink}"
                        })
                except:
                    pass
                
                if len(items) >= max_items:
                    break
        
        except Exception as e:
            print(f"[ERROR] Error collecting data: {e}")
        
        print(f"[SUCCESS] Collected {len(items)} items")
        return items
    
    def deduplicate_items(self, items):
        """Remove duplicate and near-identical items"""
        seen_ids = set()
        seen_texts = []
        unique_items = []
        
        for item in items:
            # Check for exact ID duplicates
            if item['id'] in seen_ids:
                continue
            
            # Create normalized text for similarity check
            combined_text = (item.get('title', '') + " " + item.get('text', '')).strip().lower()
            combined_text = re.sub(r'\s+', ' ', combined_text)  # Normalize whitespace
            
            # Check for near-identical text (simple approach)
            is_duplicate = False
            for seen_text in seen_texts:
                # Calculate simple similarity (Jaccard similarity of words)
                words1 = set(combined_text.split())
                words2 = set(seen_text.split())
                
                if len(words1) == 0 or len(words2) == 0:
                    continue
                
                intersection = len(words1.intersection(words2))
                union = len(words1.union(words2))
                similarity = intersection / union if union > 0 else 0
                
                # If >85% similar, consider it a duplicate
                if similarity > 0.85:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_ids.add(item['id'])
                seen_texts.append(combined_text)
                unique_items.append(item)
        
        return unique_items
    
    def _analyze_item_batch(self, items, key_themes):
        """Analyze a batch of items (used for parallel processing)"""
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
    
    def analyze_items(self, items, key_themes):
        """Analyze sentiment, intent, and themes for each item (with optional multi-core)"""
        if self.use_multicore and len(items) > 10:
            print(f"[PROCESSING] Analyzing {len(items)} items using {self.num_cores} cores...")
            
            # Split items into chunks for parallel processing
            chunk_size = max(1, len(items) // self.num_cores)
            item_chunks = [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]
            
            # Create partial function with fixed parameters
            analyze_func = partial(self._analyze_item_batch, key_themes=key_themes)
            
            # Process in parallel
            with Pool(processes=self.num_cores) as pool:
                results = pool.map(analyze_func, item_chunks)
            
            # Flatten results
            analyzed_items = []
            for result_batch in results:
                analyzed_items.extend(result_batch)
            
            print(f"[SUCCESS] Analyzed {len(analyzed_items)} items")
            return analyzed_items
        else:
            # Single-core processing
            print("[SEARCH] Analyzing items...")
            return self._analyze_item_batch(items, key_themes)
    
    def extract_key_phrases(self, items, sentiment_label, top_n=10):
        """Extract top n-grams for a sentiment"""
        texts = [item['text'] for item in items if item['sentiment_label'] == sentiment_label]
        
        if not texts:
            return []
        
        try:
            vectorizer = CountVectorizer(
                ngram_range=(2, 3),
                max_features=top_n,
                stop_words='english'
            )
            X = vectorizer.fit_transform(texts)
            phrases = vectorizer.get_feature_names_out()
            return list(phrases)
        except:
            return []
    
    def aggregate_metrics(self, items, product_name, time_window, subreddits, key_themes):
        """Generate aggregate metrics and insights"""
        print("[DATA] Generating metrics...")
        
        if len(items) < 30:
            print("[WARNING] WARNING: Low sample size (<30 items). Results may have low confidence.")
        
        # Overall sentiment distribution
        sentiment_dist = Counter([item['sentiment_label'] for item in items])
        
        # Average sentiment score (weighted by upvotes)
        total_weighted_score = sum(item['sentiment_score'] * item['score'] for item in items)
        total_score = sum(item['score'] for item in items)
        avg_sentiment = total_weighted_score / total_score if total_score > 0 else 0
        
        # Top phrases per sentiment
        top_phrases = {
            "positive": self.extract_key_phrases(items, "positive"),
            "neutral": self.extract_key_phrases(items, "neutral"),
            "negative": self.extract_key_phrases(items, "negative")
        }
        
        # Theme breakdown
        theme_data = defaultdict(lambda: {"volume": 0, "sentiments": []})
        for item in items:
            for theme in item['themes']:
                theme_data[theme]["volume"] += 1
                theme_data[theme]["sentiments"].append(item['sentiment_label'])
        
        themes = []
        for theme_name, data in theme_data.items():
            sentiment_mix = Counter(data['sentiments'])
            themes.append({
                "name": theme_name,
                "volume": data['volume'],
                "sentiment_mix": {
                    "positive": sentiment_mix.get("positive", 0),
                    "neutral": sentiment_mix.get("neutral", 0),
                    "negative": sentiment_mix.get("negative", 0)
                },
                "insights": []
            })
        
        # Sort themes by volume
        themes.sort(key=lambda x: x['volume'], reverse=True)
        
        # Trend by day
        daily_data = defaultdict(lambda: {"count": 0, "scores": []})
        for item in items:
            date = item['created_utc'][:10]  # Extract YYYY-MM-DD
            daily_data[date]["count"] += 1
            daily_data[date]["scores"].append(item['sentiment_score'])
        
        trend_by_day = []
        for date, data in sorted(daily_data.items()):
            avg_sent = sum(data['scores']) / len(data['scores']) if data['scores'] else 0
            trend_by_day.append({
                "date": date,
                "count": data['count'],
                "avg_sentiment": round(avg_sent, 3)
            })
        
        # Top negatives and positives
        negative_items = [item for item in items if item['sentiment_label'] == "negative"]
        positive_items = [item for item in items if item['sentiment_label'] == "positive"]
        
        negative_items.sort(key=lambda x: x['sentiment_score'])
        positive_items.sort(key=lambda x: x['sentiment_score'], reverse=True)
        
        fix_first = [item['text'][:100] + "..." for item in negative_items[:3]]
        amplify = [item['text'][:100] + "..." for item in positive_items[:3]]
        
        # Representative quotes
        quotes = []
        for sentiment in ["positive", "negative", "neutral"]:
            sentiment_items = [item for item in items if item['sentiment_label'] == sentiment]
            sentiment_items.sort(key=lambda x: x['score'], reverse=True)
            
            for item in sentiment_items[:3]:
                excerpt = item['text'][:200]
                if len(item['text']) > 200:
                    excerpt += "..."
                quotes.append({
                    "sentiment": sentiment,
                    "excerpt": excerpt,
                    "permalink": item['permalink']
                })
        
        # Build final JSON
        result = {
            "meta": {
                "product": product_name,
                "time_window": f"last {time_window} days",
                "sample_size": len(items),
                "subreddits": subreddits
            },
            "summary": {
                "overall_sentiment_distribution": {
                    "positive": sentiment_dist.get("positive", 0),
                    "neutral": sentiment_dist.get("neutral", 0),
                    "negative": sentiment_dist.get("negative", 0)
                },
                "avg_sentiment_score": round(avg_sentiment, 3),
                "top_phrases": top_phrases,
                "themes": themes,
                "trend_by_day": trend_by_day,
                "actions": {
                    "fix_first": fix_first,
                    "amplify": amplify
                }
            },
            "quotes": quotes,
            "items_scored": [
                {
                    "id": item['id'],
                    "type": item['type'],
                    "subreddit": item['subreddit'],
                    "created_utc": item['created_utc'],
                    "score": item['score'],
                    "sentiment_label": item['sentiment_label'],
                    "sentiment_score": round(item['sentiment_score'], 3),
                    "intent": item['intent'],
                    "themes": item['themes'],
                    "permalink": item['permalink']
                }
                for item in items
            ]
        }
        
        return result
    
    def generate_narrative(self, result):
        """Generate executive narrative"""
        meta = result['meta']
        summary = result['summary']
        
        total = sum(summary['overall_sentiment_distribution'].values())
        pos_pct = (summary['overall_sentiment_distribution']['positive'] / total * 100) if total > 0 else 0
        neg_pct = (summary['overall_sentiment_distribution']['negative'] / total * 100) if total > 0 else 0
        
        narrative = f"""
EXECUTIVE SUMMARY: {meta['product']}

Analyzed {meta['sample_size']} Reddit posts/comments from {', '.join(meta['subreddits'][:3])} over {meta['time_window']}.

Overall sentiment: {pos_pct:.0f}% positive, {neg_pct:.0f}% negative (avg score: {summary['avg_sentiment_score']:.2f}).

Top concerns to address: {', '.join([f.split('...')[0][:50] for f in summary['actions']['fix_first'][:2]])}.

Key strengths to amplify: {', '.join([a.split('...')[0][:50] for a in summary['actions']['amplify'][:2]])}.

{f"Most discussed themes: {', '.join([t['name'] for t in summary['themes'][:3]])}." if summary['themes'] else ""}

{"[WARNING] Note: Sample size is small (<30 items), confidence is limited." if meta['sample_size'] < 30 else ""}
"""
        return narrative.strip()
    
    def analyze_product(self, product_name, time_window=30, subreddits=None, 
                       min_score=1, max_items=200, exclude_terms=None, key_themes=None):
        """Main analysis pipeline"""
        if subreddits is None:
            subreddits = ["all"]
        if exclude_terms is None:
            exclude_terms = []
        if key_themes is None:
            key_themes = []
        
        # Collect data
        items = self.collect_reddit_data(
            product_name, time_window, subreddits, 
            min_score, max_items, exclude_terms
        )
        
        if not items:
            print("[ERROR] No items collected")
            return None
        
        # Deduplicate
        items = self.deduplicate_items(items)
        print(f"[SUCCESS] {len(items)} unique items after deduplication")
        
        # Analyze
        analyzed_items = self.analyze_items(items, key_themes)
        
        if not analyzed_items:
            print("[ERROR] No items to analyze")
            return None
        
        # Generate metrics
        result = self.aggregate_metrics(
            analyzed_items, product_name, time_window, subreddits, key_themes
        )
        
        # Generate narrative
        narrative = self.generate_narrative(result)
        
        return result, narrative


def main():
    """Example usage"""
    analyzer = ProductSentimentAnalyzer()
    
    # Example configuration
    PRODUCT_NAME = "iPhone 15"
    TIME_WINDOW = 30
    SUBREDDITS = ["apple", "iphone", "technology"]
    MIN_SCORE = 2
    MAX_ITEMS = 100
    EXCLUDE_TERMS = []
    KEY_THEMES = ["battery life", "camera", "price", "design", "performance", "display"]
    
    print(f"\n{'='*60}")
    print(f"Product Sentiment Analysis: {PRODUCT_NAME}")
    print(f"{'='*60}\n")
    
    result, narrative = analyzer.analyze_product(
        product_name=PRODUCT_NAME,
        time_window=TIME_WINDOW,
        subreddits=SUBREDDITS,
        min_score=MIN_SCORE,
        max_items=MAX_ITEMS,
        exclude_terms=EXCLUDE_TERMS,
        key_themes=KEY_THEMES
    )
    
    if result:
        # Save JSON
        output_file = f"sentiment_analysis_{PRODUCT_NAME.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n[SUCCESS] Results saved to: {output_file}")
        
        # Print narrative
        print(f"\n{'='*60}")
        print(narrative)
        print(f"{'='*60}\n")


if __name__ == '__main__':
    main()
