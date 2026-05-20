import pandas as pd
import joblib
import os
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from src.preprocess import preprocess_dataframe, build_vectorizer

DATA_PATH   = 'data/raw/spam.csv'
MODEL_PATH  = 'models/spam_model.pkl'
VECTOR_PATH = 'models/vectorizer.pkl'

def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    """Load and normalise the spam dataset."""
    df = pd.read_csv(path, encoding='latin-1')

    # Support common column name variants
    if 'v1' in df.columns and 'v2' in df.columns:
        df = df[['v1', 'v2']].rename(columns={'v1': 'label', 'v2': 'text'})
    elif 'label' not in df.columns or 'text' not in df.columns:
        raise ValueError("Dataset must have 'label'/'text' or 'v1'/'v2' columns.")

    df['label_num'] = df['label'].map({'ham': 0, 'spam': 1})
    print(f"[train] Loaded {len(df)} records  |  spam={df['label_num'].sum()}  ham={(df['label_num']==0).sum()}")
    return df

def train(model_type: str = 'nb'):
    """Train a spam classifier and save the model + vectorizer."""
    df = load_data()
    df = preprocess_dataframe(df, text_col='text')

    vectorizer, X = build_vectorizer(df['cleaned'], save_path=VECTOR_PATH)
    y = df['label_num']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    if model_type == 'svm':
        model = LinearSVC(max_iter=2000)
        print("[train] Using LinearSVC")
    else:
        model = MultinomialNB()
        print("[train] Using Multinomial Naive Bayes")

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(f"\n[train] Accuracy : {accuracy_score(y_test, y_pred):.4f}")
    print(classification_report(y_test, y_pred, target_names=['ham', 'spam']))

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"[train] Model saved → {MODEL_PATH}")
    return model

if __name__ == '__main__':
    train(model_type='nb')
