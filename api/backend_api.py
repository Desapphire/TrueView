from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import os
from datetime import datetime
from multiprocessing import cpu_count

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Global variables
analyzer = None
package = None
num_cores = cpu_count()

def initialize_system():
    """Initialize the sentiment analysis system from pickle file only"""
    global analyzer, package
    
    print("[INIT] Initializing Backend API...")
    print(f"[INFO] System has {num_cores} CPU cores available")
    
    # Load complete pickle package
    try:
        package_path = os.path.join(os.path.dirname(__file__), '..', 'core_system', 'sentiment_analyzer_complete.pkl')
        with open(package_path, 'rb') as f:
            package = pickle.load(f)
        print(f"[SUCCESS] Loaded complete package v{package['version']}")
        
        # Set embedded lexicon in globals (if available)
        if 'lexicon' in package:
            globals()['embedded_lexicon'] = package['lexicon']
        
        # Execute analyzer code from package
        exec(package['analyzer_code'], globals())
        print("[SUCCESS] Executed analyzer code from package")
        
        # Create analyzer instance WITHOUT multi-core (Windows multiprocessing issue with exec)
        analyzer = ProductSentimentAnalyzer(use_multicore=False)
        print(f"[SUCCESS] initialized analyzer (single-core mode for compatibility)")
        
    except Exception as e:
        print(f"[ERROR] Failed to load package: {e}")
        import traceback
        traceback.print_exc()
        package = None
    
    print("[SERVER] Backend API ready!\n")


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
    try:
        if not package:
            return jsonify({
                "error": "Package not loaded",
                "debug_info": {
                    "package_loaded": False,
                    "analyzer_loaded": analyzer is not None
                }
            }), 500
        
        return jsonify({
            "version": package.get('version'),
            "created": package.get('created'),
            "description": package.get('description'),
            "categories": package.get('metadata', {}).get('categories', []),
            "features": package.get('config', {}).get('features', {}),
            "sentiment_rules": {
                "positive_exceptions": len(package.get('metadata', {}).get('sentiment_rules', {}).get('positive_exceptions', [])),
                "neutral_phrases": len(package.get('metadata', {}).get('sentiment_rules', {}).get('neutral_phrases', [])),
                "negative_triggers": len(package.get('metadata', {}).get('sentiment_rules', {}).get('negative_triggers', [])),
                "sarcasm_patterns": len(package.get('metadata', {}).get('sentiment_rules', {}).get('sarcasm_patterns', []))
            },
            "debug_info": {
                "package_loaded": True,
                "analyzer_loaded": analyzer is not None,
                "package_keys": list(package.keys()) if package else []
            }
        })
    except Exception as e:
        import traceback
        return jsonify({
            "error": f"Error retrieving package info: {str(e)}",
            "traceback": traceback.format_exc(),
            "debug_info": {
                "package_loaded": package is not None,
                "analyzer_loaded": analyzer is not None
            }
        }), 500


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
        
        print(f"\n[DATA] API Request: Analyzing '{product_name}'...")
        
        # Run analysis with multi-core processing
        analysis_result = analyzer.analyze_product(
            product_name=product_name,
            time_window=time_window,
            subreddits=subreddits,
            min_score=min_score,
            max_items=max_items,
            exclude_terms=exclude_terms,
            key_themes=key_themes
        )
        
        # Handle None return (no data collected)
        if analysis_result is None:
            return jsonify({"error": "No data collected from Reddit"}), 404
        
        result, narrative = analysis_result
        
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
        
        print(f"[SUCCESS] Analysis complete. Results saved to {json_file}")
        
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
        print(f"[ERROR] {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/results', methods=['GET'])
def list_results():
    """List all saved analysis results"""
    try:
        results_dir = os.path.join(os.path.dirname(__file__), 'results')
        
        if not os.path.exists(results_dir):
            return jsonify({"results": []}), 200
        
        files = []
        for filename in os.listdir(results_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(results_dir, filename)
                stat = os.stat(filepath)
                files.append({
                    "filename": filename,
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "url": f"/results/{filename}"
                })
        
        # Sort by modified time (newest first)
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return jsonify({
            "count": len(files),
            "results": files
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/results/<filename>', methods=['GET'])
def get_result(filename):
    """Get a specific analysis result by filename"""
    try:
        import json
        
        results_dir = os.path.join(os.path.dirname(__file__), 'results')
        filepath = os.path.join(results_dir, filename)
        
        if not os.path.exists(filepath):
            return jsonify({"error": "File not found"}), 404
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Add success flag if not present
        if 'success' not in data:
            data['success'] = True
        
        return jsonify(data), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/results/latest', methods=['GET'])
def get_latest_result():
    """Get the most recent analysis result"""
    try:
        import json
        
        results_dir = os.path.join(os.path.dirname(__file__), 'results')
        
        if not os.path.exists(results_dir):
            return jsonify({"error": "No results found"}), 404
        
        # Get all JSON files
        files = [f for f in os.listdir(results_dir) if f.endswith('.json')]
        
        if not files:
            return jsonify({"error": "No results found"}), 404
        
        # Get the most recent file
        latest_file = max(files, key=lambda f: os.path.getmtime(os.path.join(results_dir, f)))
        filepath = os.path.join(results_dir, latest_file)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Add success flag and filename
        if 'success' not in data:
            data['success'] = True
        data['filename'] = latest_file
        
        return jsonify(data), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    # Initialize the system before running
    initialize_system()
    
    # Run the Flask app
    app.run(host='127.0.0.1', port=5000, debug=True)
