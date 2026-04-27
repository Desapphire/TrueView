import re
import numpy as np
from scipy.sparse import hstack, csr_matrix
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer

class NeutralFocusedFeatures(BaseEstimator, TransformerMixin):
    """
    Custom transformer to extract features focused on neutral sentiment.
    Calculates ratios and presence of specific keywords and linguistic patterns.
    """
    def __init__(self):
        self.neutral_keywords = [ 'okay', 'ok', 'fine', 'average', 'decent', 'alright', 'fair', 'moderate',
            'so-so', 'meh', 'acceptable', 'reasonable', 'adequate', 'tolerable',
            'middle', 'medium', 'standard', 'typical', 'usual', 'normal',
            'nothing special', 'not bad', 'not great', 'could be better',
            'could be worse', 'neither good nor bad' ]
        self.positive_keywords = [ 'great', 'excellent', 'amazing', 'fantastic', 'wonderful', 'awesome',
            'brilliant', 'perfect', 'love', 'loved', 'enjoy', 'best', 'favorite',
            'happy', 'pleased', 'satisfied', 'impressed', 'outstanding', 'superb' ]
        self.negative_keywords = [ 'terrible', 'awful', 'horrible', 'worst', 'hate', 'disgusting',
            'pathetic', 'disappointed', 'frustrated', 'angry', 'upset', 'sad',
            'waste', 'boring', 'stupid', 'useless', 'pointless', 'bad' ]

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        features = []
        for text in X:
            text_lower = str(text).lower()
            words = text_lower.split()
            neutral_count = sum(1 for keyword in self.neutral_keywords if keyword in text_lower)
            positive_count = sum(1 for keyword in self.positive_keywords if keyword in text_lower)
            negative_count = sum(1 for keyword in self.negative_keywords if keyword in text_lower)
            total = neutral_count + positive_count + negative_count
            if total > 0:
                neutral_ratio = neutral_count / total
                positive_ratio = positive_count / total
                negative_ratio = negative_count / total
            else:
                neutral_ratio = positive_ratio = negative_ratio = 0
            has_but_however = int(bool(re.search(r'\b(but|however|though|although)\b', text_lower)))
            has_not_great_not_bad = int('not great' in text_lower or 'not bad' in text_lower)
            moderate_length = int(20 <= len(words) <= 100)
            exclamation_ratio = text_lower.count('!') / max(len(text_lower), 1)
            question_ratio = text_lower.count('?') / max(len(text_lower), 1)
            feature_vector = [
                neutral_count, positive_count, negative_count,
                neutral_ratio, positive_ratio, negative_ratio,
                has_but_however, has_not_great_not_bad, moderate_length,
                exclamation_ratio, question_ratio,
                int(neutral_count > positive_count and neutral_count > negative_count),
                int(total == 0),
                int(abs(positive_count - negative_count) <= 1 and total > 0)
            ]
            features.append(feature_vector)
        return np.array(features)

class NeutralOptimizedVectorizer(BaseEstimator, TransformerMixin):
    """
    Combines TF-IDF vectorization with custom neutral-focused features.
    """
    def __init__(self):
        self.tfidf_ = TfidfVectorizer(
            max_features=8000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.8,
            stop_words='english',
            sublinear_tf=True
        )
        self.neutral_features_ = NeutralFocusedFeatures()

    def fit(self, X, y=None):
        self.tfidf_.fit(X)
        return self

    def transform(self, X):
        tfidf_features = self.tfidf_.transform(X)
        neutral_features = self.neutral_features_.transform(X)
        return hstack([tfidf_features, csr_matrix(neutral_features)], format="csr")
