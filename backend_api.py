"""
Backend API for Product Sentiment Analysis
Uses pickle file for sentiment analysis and Reddit API for data collection
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import os
from datetime import datetime
from product_sentiment_analyzer import ProductSentimentAnalyzer

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Global variables
analyzer = None
package = None

def initialize_system():
    """Initialize the sentiment analysis system"""
    global analyzer, package
    
    print("🚀 Initializing Backend API...")
    
    # Load pickle package
    try:
        with open('sentiment_analyzer_package.pkl', 'rb') as f:
            package = pickle.load(f)
        print("✅ Loaded sentiment package")
    except Exception as e:
        print(f"⚠️ Could not load package: {e}")
        package = None
    
    # Initialize analyzer
    try:
        analyzer = ProductSentimentAnalyzer()
        print("✅ Initialized sentiment analyzer")
    except Exception as e:
        print(f"❌ Error initializing analyzer: {e}")
        analyzer = None
    
    print("🌐 Backend API ready!\n")


@app.route('/', methods=['GET'])
def home():
    """API home endpoint"""
    return jsonify({
        "name": "Product Sentiment Analysis API",
        "version": "1.0",
        "description": "Analyze product sentiment from Reddit data",
        "endpoints": {
            "GET /": "API information",
            "GET /health": "Health check",
            "POST /analyze": "Analyze product sentiment from Reddit",
            "POST /analyze-text": "Analyze sentiment of provided text",
            "GET /package-info": "Get package information",
            "GET /categories": "Get supported categories",
            "GET /themes": "Get available themes by category"
        },
        "status": "online"
    })


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "analyzer": "loaded" if analyzer else "not_loaded",
        "package": "loaded" if package else "not_loaded",
        "timestamp": datetime.now().isoformat()
    })


@app.route('/package-info', methods=['GET'])
def package_info():
    """Get information about the loaded package"""
    if not package:
        return jsonify({"error": "Package not loaded"}), 500
    
    return jsonify({
        "version": package.get('version'),
        "created": package.get('created'),
        "description": package.get('description'),
        "categories": package['metadata']['categories'],
        "features": package['metadata']['features'],
        "sentiment_rules": {
            "positive_exceptions": len(package['metadata']['sentiment_rules']['positive_exceptions']),
            "neutral_phrases": len(package['metadata']['sentiment_rules']['neutral_phrases']),
            "negative_triggers": len(package['metadata']['sentiment_rules']['negative_triggers']),
            "sarcasm_patterns": len(package['metadata']['sentiment_rules']['sarcasm_patterns'])
        }
    })


@app.route('/categories', methods=['GET'])
def get_categories():
    """Get list of supported product categories"""
    if not package:
        return jsonify({"error": "Package not loaded"}), 500
    
    categories = []
    for cat in package['metadata']['categories']:
        if cat in package['lexicon']:
            pos_count = len(package['lexicon'][cat].get('positive', []))
            neg_count = len(package['lexicon'][cat].get('negative', []))
            categories.append({
                "name": cat,
                "positive_keywords": pos_count,
                "negative_keywords": neg_count,
                "total_keywords": pos_count + neg_count
            })
    
    return jsonify({
        "categories": categories,
        "total": len(categories)
    })


@app.route('/themes', methods=['GET'])
def get_themes():
    """Get available themes by category"""
    category = request.args.get('category', 'general')
    
    themes = {
        'electronics': ['battery life', 'performance', 'display', 'camera', 'build quality', 'price', 'overheating'],
        'fashion': ['comfort', 'fit', 'quality', 'style', 'price', 'durability'],
        'food': ['taste', 'quality', 'freshness', 'price', 'packaging'],
        'furniture': ['comfort', 'build quality', 'assembly', 'price', 'design'],
        'automotive': ['performance', 'reliability', 'fuel efficiency', 'comfort', 'price'],
        'beauty': ['effectiveness', 'quality', 'price', 'ingredients', 'packaging'],
        'sports': ['durability', 'comfort', 'performance', 'quality', 'price'],
        'general': ['quality', 'price', 'performance', 'reliability', 'design']
    }
    
    return jsonify({
        "category": category,
        "themes": themes.get(category, themes['general'])
    })


@app.route('/analyze-text', methods=['POST'])
def analyze_text():
    """Analyze sentiment of provided text"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field"}), 400
        
        text = data['text']
        category = data.get('category', 'general')
        
        if not analyzer:
            return jsonify({"error": "Analyzer not initialized"}), 500
        
        # Analyze sentiment
        label, score = analyzer.get_sentiment(text, product_category=category)
        
        return jsonify({
            "text": text,
            "category": category,
            "sentiment": {
                "label": label,
                "score": round(score, 3)
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/analyze', methods=['POST'])
def analyze_product():
    """Analyze product sentiment from Reddit data"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or 'product_name' not in data:
            return jsonify({"error": "Missing 'product_name' field"}), 400
        
        product_name = data['product_name']
        time_window = data.get('time_window', 30)
        subreddits = data.get('subreddits', ['all'])
        min_score = data.get('min_score', 2)
        max_items = data.get('max_items', 50)
        exclude_terms = data.get('exclude_terms', [])
        key_themes = data.get('key_themes', [])
        
        if not analyzer:
            return jsonify({"error": "Analyzer not initialized"}), 500
        
        print(f"\n📊 API Request: Analyzing '{product_name}'...")
        
        # Run analysis
        result, narrative = analyzer.analyze_product(
            product_name=product_name,
            time_window=time_window,
            subreddits=subreddits,
            min_score=min_score,
            max_items=max_items,
            exclude_terms=exclude_terms,
            key_themes=key_themes
        )
        
        if not result:
            return jsonify({"error": "No data collected from Reddit"}), 404
        
        # Save results
        os.makedirs("results", exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        product_slug = product_name.replace(' ', '_').replace('/', '_')
        
        import json
        json_file = f"results/api_analysis_{product_slug}_{timestamp}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Analysis complete. Results saved to {json_file}")
        
        # Return results
        return jsonify({
            "success": True,
            "product": product_name,
            "analysis": result,
            "narrative": narrative,
            "saved_to": json_file,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/quick-analyze', methods=['POST'])
def quick_analyze():
    """Quick analysis with auto-detected settings"""
    try:
        data = request.get_json()
        
        if not data or 'product_name' not in data:
            return jsonify({"error": "Missing 'product_name' field"}), 400
        
        product_name = data['product_name']
        max_items = data.get('max_items', 50)
        
        # Auto-detect category and settings
        product_lower = product_name.lower()
        
        # Auto-detect subreddits
        if any(word in product_lower for word in ['phone', 'iphone', 'samsung', 'pixel']):
            subreddits = ['android', 'iphone', 'smartphones']
            key_themes = ['battery life', 'camera', 'display', 'performance', 'price']
        elif any(word in product_lower for word in ['laptop', 'macbook', 'thinkpad']):
            subreddits = ['laptops', 'thinkpad', 'macbook']
            key_themes = ['battery life', 'performance', 'keyboard', 'display', 'price']
        elif any(word in product_lower for word in ['monitor', 'display']):
            subreddits = ['monitors', 'buildapc']
            key_themes = ['display quality', 'refresh rate', 'response time', 'price']
        elif any(word in product_lower for word in ['charger', 'adapter']):
            subreddits = ['gadgets', 'technology']
            key_themes = ['charging speed', 'build quality', 'overheating', 'price']
        elif any(word in product_lower for word in ['tesla', 'car', 'vehicle']):
            subreddits = ['teslamotors', 'electricvehicles', 'cars']
            key_themes = ['battery life', 'range', 'autopilot', 'price', 'performance']
        else:
            subreddits = ['all']
            key_themes = ['quality', 'price', 'performance']
        
        print(f"\n⚡ Quick Analysis: '{product_name}'")
        print(f"   Subreddits: {subreddits}")
        print(f"   Themes: {key_themes}")
        
        # Run analysis
        result, narrative = analyzer.analyze_product(
            product_name=product_name,
            time_window=30,
            subreddits=subreddits,
            min_score=2,
            max_items=max_items,
            exclude_terms=[],
            key_themes=key_themes
        )
        
        if not result:
            return jsonify({"error": "No data collected from Reddit"}), 404
        
        return jsonify({
            "success": True,
            "product": product_name,
            "auto_detected": {
                "subreddits": subreddits,
                "themes": key_themes
            },
            "summary": result['summary'],
            "narrative": narrative,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    # Initialize system
    initialize_system()
    
    # Run Flask app
    print("="*70)
    print("🚀 STARTING BACKEND API SERVER")
    print("="*70)
    print("\n📍 Server: http://localhost:5000")
    print("📖 Docs: http://localhost:5000/")
    print("\n💡 Available endpoints:")
    print("   GET  /              - API information")
    print("   GET  /health        - Health check")
    print("   POST /analyze       - Full product analysis")
    print("   POST /quick-analyze - Quick analysis (auto-detect)")
    print("   POST /analyze-text  - Analyze text sentiment")
    print("   GET  /categories    - List categories")
    print("   GET  /package-info  - Package information")
    print("\n" + "="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
