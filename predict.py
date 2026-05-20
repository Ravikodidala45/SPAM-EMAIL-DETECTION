import joblib
from src.preprocess import transform_text, load_vectorizer

MODEL_PATH  = 'models/spam_model.pkl'
VECTOR_PATH = 'models/vectorizer.pkl'

_model      = None
_vectorizer = None

def _load():
    global _model, _vectorizer
    if _model is None:
        _model      = joblib.load(MODEL_PATH)
        _vectorizer = load_vectorizer(VECTOR_PATH)

def predict(text: str) -> dict:
    """
    Classify a single message.
    Returns  { 'label': 'spam'|'ham', 'is_spam': bool, 'confidence': float }
    """
    _load()
    X   = transform_text(text, _vectorizer)
    label_num = int(_model.predict(X)[0])

    # Confidence: probability if available, else binary
    confidence = None
    if hasattr(_model, 'predict_proba'):
        proba      = _model.predict_proba(X)[0]
        confidence = round(float(proba[label_num]), 4)

    return {
        'label'     : 'spam' if label_num == 1 else 'ham',
        'is_spam'   : bool(label_num),
        'confidence': confidence,
        'text'      : text[:80] + ('…' if len(text) > 80 else ''),
    }

def predict_batch(texts: list) -> list:
    """Classify a list of messages."""
    return [predict(t) for t in texts]

if __name__ == '__main__':
    samples = [
        "Congratulations! You've won a $1,000 gift card. Click here to claim now!",
        "Hey, are we still on for lunch tomorrow?",
        "URGENT: Your account has been compromised. Verify immediately.",
        "Can you send me the meeting notes from yesterday?",
    ]
    for s in samples:
        result = predict(s)
        tag = "🚨 SPAM" if result['is_spam'] else "✅ HAM"
        print(f"{tag}  [{result['confidence']}]  {result['text']}")
