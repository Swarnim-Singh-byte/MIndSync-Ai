# ============================================================
# MINDSYNC AI — File 1: Train Your Text Mood Classifier
# Run this ONCE to train and save your model
# Command: python scripts/1_train_model.py
# ============================================================

import os
import numpy as np
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

os.makedirs("models", exist_ok=True)
os.makedirs("data", exist_ok=True)

print("Loading GoEmotions dataset...")
print("(First run downloads ~50MB — normal, wait for it)\n")

try:
    from datasets import load_dataset
    ds = load_dataset("google-research-datasets/go_emotions", "simplified")
    use_real_data = True
    print("✓ Real dataset loaded\n")
except Exception as e:
    print(f"Dataset load failed: {e}")
    print("Falling back to synthetic training data...\n")
    use_real_data = False

# ── Map GoEmotions labels → your 5 mood categories ──────────
EMOTION_MAP = {
    "joy":           "happy",
    "amusement":     "happy",
    "excitement":    "happy",
    "optimism":      "happy",
    "love":          "happy",
    "pride":         "happy",
    "relief":        "happy",
    "admiration":    "happy",
    "gratitude":     "happy",
    "approval":      "focused",
    "neutral":       "focused",
    "realization":   "focused",
    "curiosity":     "focused",
    "surprise":      "focused",
    "sadness":       "sad",
    "grief":         "sad",
    "disappointment":"sad",
    "remorse":       "sad",
    "embarrassment": "sad",
    "anger":         "frustrated",
    "annoyance":     "frustrated",
    "disapproval":   "frustrated",
    "disgust":       "frustrated",
    "confusion":     "frustrated",
    "nervousness":   "anxious",
    "fear":          "anxious",
}

def map_labels(label_ids, label_names):
    for lid in label_ids:
        name = label_names[lid]
        if name in EMOTION_MAP:
            return EMOTION_MAP[name]
    return "focused"

# ── Build training data ──────────────────────────────────────
if use_real_data:
    label_names = ds["train"].features["labels"].feature.names
    texts, labels = [], []
    for row in ds["train"]:
        if row["labels"]:
            mood = map_labels(row["labels"], label_names)
            texts.append(row["text"])
            labels.append(mood)
    print(f"✓ Loaded {len(texts)} real samples")
else:
    # Synthetic fallback — good enough to demonstrate the concept
    texts = [
        # happy
        "I finally understood this! This is amazing!",
        "Yes! I got it right, let's keep going!",
        "This is so cool, I love learning about this",
        "I'm excited to study today, feeling great",
        "I aced that quiz, so happy right now!",
        # sad
        "I don't understand anything, feeling really down",
        "I've been studying for hours and nothing is working",
        "I feel so stupid, everyone else gets it but me",
        "I'm so tired and sad, can't focus at all",
        "What's the point, I'm never going to get this",
        # frustrated
        "This is so confusing, I don't get it at all",
        "Why is this so hard, nothing makes sense",
        "I've read this 5 times and still don't understand",
        "This explanation is terrible, totally lost",
        "Ugh, this is making me so angry",
        # anxious
        "I have an exam tomorrow and I'm freaking out",
        "I'm so nervous I can't even think straight",
        "What if I fail? I'm scared about the test",
        "My mind is blank, I'm panicking right now",
        "I'm worried I haven't studied enough",
        # focused
        "Okay let's go through this step by step",
        "I want to understand the details of this topic",
        "Can you explain the next part?",
        "Let me take notes on this",
        "I'm ready to study, what should I do first?",
    ] * 40  # repeat to get decent training size
    labels = (
        ["happy"] * 5 + ["sad"] * 5 +
        ["frustrated"] * 5 + ["anxious"] * 5 + ["focused"] * 5
    ) * 40
    print(f"✓ Generated {len(texts)} synthetic samples")

# ── Train the model ──────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    texts, labels, test_size=0.2, random_state=42, stratify=labels
)

print("\nTraining your mood classifier...")

pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=8000,
        ngram_range=(1, 2),   # unigrams + bigrams
        sublinear_tf=True
    )),
    ("clf", LogisticRegression(
        max_iter=1000,
        C=1.0,
        class_weight="balanced"
    ))
])

pipeline.fit(X_train, y_train)

# ── Evaluate ─────────────────────────────────────────────────
y_pred = pipeline.predict(X_test)
print("\n── Model performance ────────────────────────────────")
print(classification_report(y_test, y_pred))

# ── Save ─────────────────────────────────────────────────────
joblib.dump(pipeline, "models/text_mood_model.pkl")
print("✓ Model saved → models/text_mood_model.pkl")

# ── Quick sanity test ────────────────────────────────────────
test_sentences = [
    "I don't understand anything and I'm so frustrated",
    "This is amazing, I finally get it!",
    "I'm so nervous about the exam tomorrow",
    "Let me go through this carefully",
    "I feel terrible and nothing is making sense",
]

print("\n── Quick test ───────────────────────────────────────")
for sentence in test_sentences:
    proba = pipeline.predict_proba([sentence])[0]
    mood = pipeline.classes_[np.argmax(proba)]
    conf = max(proba)
    print(f"  '{sentence[:45]}...' → {mood} ({conf:.0%})")

print("\n✅ Done! Your model is trained and saved.")
print("   Next: run python app.py to launch the full system")
