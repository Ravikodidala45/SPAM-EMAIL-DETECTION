import re
import nltk
import pandas as pd
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib
import os

nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)

stemmer = PorterStemmer()
stop_words = set(stopwords.words('english'))

def clean_text(text: str) -> str:
    """Clean and normalize raw message text."""
    text = str(text).lower()
    text = re.sub(r'http\S+|www\S+', '', text)       # remove URLs
    text = re.sub(r'\S+@\S+', '', text)               # remove emails
    text = re.sub(r'[^a-z\s]', '', text)              # remove special chars
    text = re.sub(r'\s+', ' ', text).strip()          # normalize whitespace
    tokens = text.split()
    tokens = [stemmer.stem(w) for w in tokens if w not in stop_words]
    return ' '.join(tokens)

def preprocess_dataframe(df: pd.DataFrame, text_col: str = 'text') -> pd.DataFrame:
    """Apply cleaning to an entire dataframe column."""
    df = df.copy()
    df['cleaned'] = df[text_col].apply(clean_text)
    return df

def build_vectorizer(texts, save_path: str = 'models/vectorizer.pkl'):
    """Fit a TF-IDF vectorizer and save it."""
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X = vectorizer.fit_transform(texts)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    joblib.dump(vectorizer, save_path)
    print(f"[preprocess] Vectorizer saved to {save_path}")
    return vectorizer, X

def load_vectorizer(path: str = 'models/vectorizer.pkl'):
    """Load a saved TF-IDF vectorizer."""
    return joblib.load(path)

def transform_text(text: str, vectorizer) -> any:
    """Clean and vectorize a single message."""
    cleaned = clean_text(text)
    return vectorizer.transform([cleaned])
