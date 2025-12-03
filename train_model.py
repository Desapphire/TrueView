from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
import pandas as pd
import joblib

from custom_features import NeutralOptimizedVectorizer

# Load dataset
df = pd.read_csv("your_dataset.csv")  # Replace with your CSV
X = df["text"]  # Adjust based on your column name
y = df["sentiment"]

# Optional: Handle class imbalance
from sklearn.utils.class_weight import compute_class_weight
import numpy as np

class_weights = compute_class_weight(class_weight="balanced", classes=np.unique(y), y=y)
class_weight_dict = dict(zip(np.unique(y), class_weights))

# Build pipeline
pipeline = Pipeline([
    ("vectorizer", NeutralOptimizedVectorizer()),
    ("classifier", LogisticRegression(
        C=1.0,
        max_iter=2000,
        class_weight=class_weight_dict,
        random_state=42,
        solver='liblinear'
    ))
])

# Train
pipeline.fit(X, y)

# Save model
joblib.dump(pipeline, "sentiment_model.joblib")
print("Model saved to sentiment_model.joblib ✅")
