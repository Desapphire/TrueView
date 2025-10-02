# Reddit Sentiment Classification & Analysis

This project builds and evaluates a **comprehensive sentiment analysis system** for Reddit social media data. It includes data collection, preprocessing, machine learning model training, and a web interface for real-time sentiment prediction using **scikit-learn** and **Flask**.

---

## 🌟 Features

- **Data Collection**: Automated extraction of Reddit posts using PRAW API
- **Text Preprocessing**: Advanced cleaning and normalization of Reddit text data
- **Machine Learning**: TF-IDF Vectorization with Logistic Regression classifier
- **Model Training**: Hyperparameter tuning using `RandomizedSearchCV`
- **Web Interface**: Interactive TrueView sentiment analysis interface
- **Model Persistence**: Saves trained models as `.pkl` files for deployment
- **Real-time Prediction**: Flask web app for live sentiment analysis

---

## 📂 Project Structure

```
reddit python/
├── app.py                     # Flask web application
├── collect_reddit.py          # Reddit data collection script
├── label_sentiment.py         # Sentiment labeling implementation
├── index.html                 # Original web interface
├── index2.html               # TrueView web interface
├── style.css                 # TrueView custom styles
├── styles.css                # Original styles
├── requirements.txt          # Project dependencies
├── reddit_posts_raw.xlsx     # Raw dataset (generated)
├── reddit_posts_labeled.xlsx # Labeled dataset (generated)
├── TfidVectorizer.ipynb      # TF-IDF analysis notebook
├── model/
│   ├── sentiment_model.pkl   # Trained ML model
│   └── vectorizer.pkl        # TF-IDF vectorizer
├── preprocessing/
│   └── Data_clean.ipynb      # Data cleaning notebook
├── Normalization/
│   └── reddit_pipeline_clean_cells.ipynb
└── README.md                 # Project documentation
```

---

## ⚙️ Requirements

Install all dependencies:

```bash
pip install -r requirements.txt
```

**Required Libraries:**
```bash
pip install numpy pandas scikit-learn scipy joblib
pip install praw openpyxl matplotlib seaborn
pip install flask nltk vader-sentiment
```

---

## 🚀 Quick Start

### 1. Data Collection

Configure Reddit API credentials in `.env`:
```env
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USERNAME=your_username
REDDIT_PASSWORD=your_password
REDDIT_USER_AGENT=your_user_agent
```

Collect Reddit data:
```bash
python collect_reddit.py
```

### 2. Model Training

Open and run the training notebook:
```bash
jupyter notebook TfidVectorizer.ipynb
```

Or train programmatically:
```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Load dataset
df = pd.read_csv("Reddit_Data.csv")  # or use reddit_posts_labeled.xlsx

# Create pipeline
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(max_features=5000, stop_words='english')),
    ('clf', LogisticRegression(max_iter=1000))
])

# Train model
X_train, X_test, y_train, y_test = train_test_split(
    df['clean_comment'], df['category'], test_size=0.2, random_state=42
)
pipeline.fit(X_train, y_train)

# Save model
import joblib
joblib.dump(pipeline, "model/sentiment_model.pkl")
```

### 3. Web Application

Run the Flask app:
```bash
python app.py
```

Visit `http://localhost:5000` for the TrueView interface.

---

## 📊 Dataset Format

**Expected CSV Structure:**
- `clean_comment` → Preprocessed Reddit text
- `category` → Sentiment labels (0=Negative, 1=Neutral, 2=Positive)

**Excel Output Structure:**
- `reddit_posts_raw.xlsx` → Raw collected data
- `reddit_posts_labeled.xlsx` → Processed with sentiment labels

---

## 🔧 Model Performance

**Hyperparameter Tuning:**
```python
from sklearn.model_selection import RandomizedSearchCV

param_dist = {
    'clf__C': [0.1, 1, 3.14, 10],
    'clf__penalty': ['l1', 'l2'],
    'tfidf__max_features': [1000, 5000, 10000]
}

rs = RandomizedSearchCV(
    pipeline, param_dist, cv=5, 
    scoring='f1_macro', n_iter=20, random_state=42
)
rs.fit(X_train, y_train)
```

**Expected Performance:**
```
Best Parameters: {'clf__C': 3.14, 'clf__penalty': 'l2'}
Best CV F1 Score: 0.82

Classification Report:
              precision    recall  f1-score   support
0 (Negative)     0.81       0.83      0.82        500
1 (Neutral)      0.79       0.77      0.78        400
2 (Positive)    0.85       0.86      0.85        600
```

---

## 💻 Web Interface Usage

1. **TrueView Interface** (`index2.html`):
   - Clean, modern design with glassmorphism effects
   - Real-time sentiment prediction
   - Progress bar animations
   - Dark/Light mode toggle

2. **API Endpoints**:
   ```python
   POST /predict
   {
       "text": "Your text here"
   }
   
   Response:
   {
       "sentiment": "positive",
       "confidence": 0.85,
       "scores": {
           "negative": 0.05,
           "neutral": 0.10,
           "positive": 0.85
       }
   }
   ```

---

## 📈 Loading Saved Model

```python
import joblib
import pickle

# Load the complete pipeline
model = joblib.load("model/sentiment_model.pkl")

# Or load components separately
with open("model/vectorizer.pkl", "rb") as f:
    vectorizer = pickle.load(f)

# Make predictions
prediction = model.predict(["This is an amazing product!"])
probabilities = model.predict_proba(["This is an amazing product!"])

print(f"Prediction: {prediction[0]}")
print(f"Confidence: {max(probabilities[0]):.2f}")
```

---

## 🔮 Future Improvements

- **Advanced Models**: Integration with BERT, RoBERTa, or GPT-based models
- **Real-time Processing**: Streaming sentiment analysis for live Reddit feeds
- **Multi-platform**: Extend to Twitter, Facebook, and other social platforms
- **Deployment**: Docker containerization and cloud deployment (AWS/Azure)
- **Analytics Dashboard**: Comprehensive sentiment trends visualization
- **API Rate Limiting**: Enhanced Flask app with authentication and rate limiting

---

## 🛠️ Development Setup

```bash
# Clone repository
git clone https://github.com/Desapphire/Sentiment_Analysis_on_social_media_data.git

# Create virtual environment
python -m venv sentiment_env
source sentiment_env/bin/activate  # On Windows: sentiment_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up Reddit API credentials
cp .env.example .env
# Edit .env with your credentials

# Run development server
python app.py
```

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
