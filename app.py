from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import re
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import joblib
import os
import praw
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Global variables for model and preprocessing
sia = None
tfidf_vectorizer = None
logistic_model = None
stop_words = None
lemmatizer = None

def initialize_nltk():
    """Initialize NLTK resources"""
    global sia, stop_words, lemmatizer
    
    # Download required NLTK data
    nltk.download('vader_lexicon', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
    
    # Initialize analyzers
    sia = SentimentIntensityAnalyzer()
    stop_words = set(stopwords.words('english'))
    lemmatizer = WordNetLemmatizer()

def clean_text(text):
    """Clean and preprocess text"""
    if not isinstance(text, str):
        return ""
    
    # Remove URLs, mentions, hashtags, and special characters
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'#\w+', '', text)
    text = re.sub(r'[^A-Za-z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def normalize_text(text):
    """Normalize text by removing stopwords and lemmatizing"""
    if not isinstance(text, str):
        return ""
    
    tokens = text.lower().split()
    # Remove stopwords
    tokens = [w for w in tokens if w not in stop_words]
    # Lemmatize each token
    tokens = [lemmatizer.lemmatize(w) for w in tokens]
    return " ".join(tokens)

def get_sentiment_vader(text):
    """Get sentiment using VADER"""
    if not isinstance(text, str) or not text.strip():
        return "neutral"
    
    score = sia.polarity_scores(text)["compound"]
    if score > 0.05:
        return "positive"
    elif score < -0.05:
        return "negative"
    else:
        return "neutral"

def load_or_train_model():
    """Load existing model or train a new one"""
    global tfidf_vectorizer, logistic_model
    
    model_path = "models/sentiment_model.pkl"
    vectorizer_path = "models/tfidf_vectorizer.pkl"
    
    # Create models directory if it doesn't exist
    os.makedirs("models", exist_ok=True)
    
    if os.path.exists(model_path) and os.path.exists(vectorizer_path):
        # Load existing model
        try:
            logistic_model = joblib.load(model_path)
            tfidf_vectorizer = joblib.load(vectorizer_path)
            print("✅ Loaded existing model and vectorizer")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
    
    # Train new model if loading fails
    try:
        train_model()
        return True
    except Exception as e:
        print(f"❌ Error training model: {e}")
        return False

def train_model():
    """Train the sentiment analysis model"""
    global tfidf_vectorizer, logistic_model
    
    # Try to load existing data
    data_files = ["reddit_posts_labeled.xlsx", "reddit_posts_raw.xlsx"]
    df = None
    
    for file in data_files:
        if os.path.exists(file):
            try:
                df = pd.read_excel(file)
                print(f"✅ Loaded data from {file}")
                break
            except Exception as e:
                print(f"❌ Error loading {file}: {e}")
                continue
    
    if df is None:
        raise Exception("No training data found. Please run data collection first.")
    
    # Prepare data
    if 'sentiment' not in df.columns:
        # If no sentiment labels, use VADER to create them
        df['combined_text'] = (df['title'].fillna("") + " " + df.get('text', "").fillna("")).str.strip()
        df['sentiment'] = df['combined_text'].apply(get_sentiment_vader)
    
    # Clean and normalize text
    df['clean_text'] = df.get('combined_text', df.get('title', '')).apply(clean_text)
    df['normalized_text'] = df['clean_text'].apply(normalize_text)
    
    # Remove empty texts
    df = df[df['normalized_text'].str.len() > 0]
    
    if len(df) < 10:
        raise Exception("Not enough training data")
    
    # Vectorize text
    tfidf_vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words='english',
        ngram_range=(1, 2),
        min_df=2,
        max_features=1000
    )
    
    X = tfidf_vectorizer.fit_transform(df['normalized_text'])
    y = df['sentiment']
    
    # Train model
    logistic_model = LogisticRegression(random_state=42, max_iter=1000)
    logistic_model.fit(X, y)
    
    # Save model and vectorizer
    joblib.dump(logistic_model, "models/sentiment_model.pkl")
    joblib.dump(tfidf_vectorizer, "models/tfidf_vectorizer.pkl")
    
    print("✅ Model trained and saved successfully")
    print(f"📊 Training data: {len(df)} samples")
    print(f"📈 Sentiment distribution: {df['sentiment'].value_counts().to_dict()}")

def predict_sentiment(text):
    """Predict sentiment for given text"""
    if not text or not isinstance(text, str):
        return {"sentiment": "neutral", "confidence": 0.0, "method": "default"}
    
    # Clean and normalize text
    clean_txt = clean_text(text)
    normalized_txt = normalize_text(clean_txt)
    
    if not normalized_txt:
        return {"sentiment": "neutral", "confidence": 0.0, "method": "default"}
    
    # Try ML model first
    if logistic_model and tfidf_vectorizer:
        try:
            X = tfidf_vectorizer.transform([normalized_txt])
            prediction = logistic_model.predict(X)[0]
            probabilities = logistic_model.predict_proba(X)[0]
            confidence = max(probabilities)
            
            return {
                "sentiment": prediction,
                "confidence": float(confidence),
                "method": "ml_model"
            }
        except Exception as e:
            print(f"ML model prediction failed: {e}")
    
    # Fallback to VADER
    vader_sentiment = get_sentiment_vader(text)
    vader_scores = sia.polarity_scores(text)
    confidence = abs(vader_scores['compound'])
    
    return {
        "sentiment": vader_sentiment,
        "confidence": float(confidence),
        "method": "vader"
    }

# API Routes
@app.route('/', methods=['GET'])
def home():
    """Home endpoint"""
    return jsonify({
        "message": "Sentiment Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "POST /analyze": "Analyze sentiment of text",
            "POST /analyze-batch": "Analyze multiple texts",
            "GET /health": "Health check",
            "POST /collect-reddit": "Collect Reddit data",
            "POST /retrain": "Retrain the model"
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    model_status = "loaded" if logistic_model else "not_loaded"
    vectorizer_status = "loaded" if tfidf_vectorizer else "not_loaded"
    
    return jsonify({
        "status": "healthy",
        "model_status": model_status,
        "vectorizer_status": vectorizer_status,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/analyze', methods=['POST'])
def analyze_sentiment():
    """Analyze sentiment of a single text"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                "error": "Missing 'text' field in request body"
            }), 400
        
        text = data['text']
        result = predict_sentiment(text)
        
        return jsonify({
            "text": text,
            "result": result,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500

@app.route('/analyze-batch', methods=['POST'])
def analyze_batch():
    """Analyze sentiment of multiple texts"""
    try:
        data = request.get_json()
        
        if not data or 'texts' not in data:
            return jsonify({
                "error": "Missing 'texts' field in request body"
            }), 400
        
        texts = data['texts']
        if not isinstance(texts, list):
            return jsonify({
                "error": "'texts' must be a list"
            }), 400
        
        results = []
        for i, text in enumerate(texts):
            result = predict_sentiment(text)
            results.append({
                "index": i,
                "text": text,
                "result": result
            })
        
        return jsonify({
            "results": results,
            "count": len(results),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Batch analysis failed: {str(e)}"
        }), 500

@app.route('/collect-reddit', methods=['POST'])
def collect_reddit_data():
    """Collect Reddit data for training"""
    try:
        data = request.get_json() or {}
        
        # Default parameters
        subreddits = data.get('subreddits', ['technology', 'datascience'])
        limit_per_sub = data.get('limit', 50)
        
        # Reddit API credentials (you should use environment variables in production)
        CLIENT_ID = "BKwMXsx7lQtO_TWWT8IToA"
        CLIENT_SECRET = "FY1ZZSuHzGlAO9hW6O6s7S592I4DXA"
        USERNAME = "No_Stage6370"
        PASSWORD = "Anurag@5285"
        USER_AGENT = "sentiment-script by u/No_Stage6370"
        
        # Connect to Reddit
        reddit = praw.Reddit(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            username=USERNAME,
            password=PASSWORD,
            user_agent=USER_AGENT
        )
        
        # Collect posts
        posts = []
        for sub in subreddits:
            try:
                subreddit = reddit.subreddit(sub)
                for post in subreddit.hot(limit=limit_per_sub):
                    posts.append({
                        "post_id": post.id,
                        "subreddit": sub,
                        "title": post.title,
                        "text": getattr(post, "selftext", None),
                        "score": getattr(post, "score", None),
                        "created_utc": datetime.fromtimestamp(post.created_utc, tz=timezone.utc).isoformat(),
                        "url": getattr(post, "url", None),
                    })
            except Exception as e:
                print(f"Error accessing subreddit r/{sub}: {e}")
                continue
        
        if not posts:
            return jsonify({
                "error": "No posts collected"
            }), 400
        
        # Create DataFrame and add sentiment labels
        df = pd.DataFrame(posts)
        df['combined_text'] = (df['title'].fillna("") + " " + df.get('text', "").fillna("")).str.strip()
        df['sentiment'] = df['combined_text'].apply(get_sentiment_vader)
        df['clean_text'] = df['combined_text'].apply(clean_text)
        df['normalized_text'] = df['clean_text'].apply(normalize_text)
        
        # Save to Excel
        filename = f"reddit_posts_collected_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(filename, index=False)
        
        return jsonify({
            "message": f"Collected {len(posts)} posts",
            "filename": filename,
            "sentiment_distribution": df['sentiment'].value_counts().to_dict(),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Reddit collection failed: {str(e)}"
        }), 500

@app.route('/retrain', methods=['POST'])
def retrain_model():
    """Retrain the sentiment analysis model"""
    try:
        train_model()
        return jsonify({
            "message": "Model retrained successfully",
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            "error": f"Model retraining failed: {str(e)}"
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    print("🚀 Starting Sentiment Analysis API...")
    
    # Initialize NLTK
    print("📚 Initializing NLTK...")
    initialize_nltk()
    
    # Load or train model
    print("🤖 Loading/Training model...")
    if load_or_train_model():
        print("✅ Model ready!")
    else:
        print("⚠️ Model not available, using VADER fallback")
    
    print("🌐 Starting Flask server...")
    app.run(debug=True, host='0.0.0.0', port=5000)
