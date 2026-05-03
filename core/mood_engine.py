# ============================================================
# MINDSYNC AI — File 2: Mood Engine
# Your models run first. Groq API is the fallback.
# ============================================================

import os
from collections import defaultdict

import numpy as np
import joblib
from groq import Groq

# ── Load your trained model ──────────────────────────────────
try:
    _text_model = joblib.load("models/text_mood_model.pkl")
    print("✓ Text mood model loaded")
except FileNotFoundError:
    _text_model = None
    print("⚠ No trained model found. Run 1_train_model.py first.")

# ── DeepFace (optional — facial expression) ──────────────────
try:
    from deepface import DeepFace
    import cv2
    _deepface_available = True
    print("✓ DeepFace loaded")
except ImportError:
    _deepface_available = False
    print("⚠ DeepFace not available (optional feature)")

# ── Keystroke detector (optional) ────────────────────────────
try:
    from core.keystroke_detector import detect_mood_from_keystrokes
    _keystroke_detector_available = True
    print("✓ Keystroke detector loaded")
except ImportError:
    _keystroke_detector_available = False
    print("⚠ keystroke_detector module not found — using built-in rules")

# ── Groq client ──────────────────────────────────────────────
try:
    _groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))
    _api_available = True
    print("✓ Groq API client initialized")
except Exception as e:
    _groq_client = None
    _api_available = False
    print(f"⚠ Groq API not available: {e}")

CONFIDENCE_THRESHOLD = 0.4   # below this → fallback to API

MOOD_STYLES = {
    "happy": {
        "bg":         "#E8F5E9",
        "emoji":      "😄",
        "tone":       "enthusiastic and detailed, use exciting examples",
        "task_length":"normal — go deep",
    },
    "sad": {
        "bg":         "#FFF9C4",
        "emoji":      "🌻",
        "tone":       "warm, funny, use jokes and memes, keep it short",
        "task_length":"short — 3 minutes max",
    },
    "frustrated": {
        "bg":         "#FFF3E0",
        "emoji":      "🧘",
        "tone":       "calm, extremely simple, one idea at a time",
        "task_length":"very short — one concept only",
    },
    "anxious": {
        "bg":         "#F3E5F5",
        "emoji":      "💜",
        "tone":       "reassuring, break into tiny steps, validate constantly",
        "task_length":"tiny steps — very manageable",
    },
    "focused": {
        "bg":         "#E3F2FD",
        "emoji":      "🎯",
        "tone":       "concise and precise, no fluff, technical detail welcome",
        "task_length":"detailed — student can handle depth",
    },
}


# ── Signal 1: Your trained text model ───────────────────────
def detect_from_text(text: str) -> tuple[str, float]:
    if _text_model is None or not text.strip():
        return "focused", 0.0
    try:
        proba = _text_model.predict_proba([text])[0]
        mood  = _text_model.classes_[np.argmax(proba)]
        conf  = float(max(proba))
        return mood, conf
    except Exception as e:
        print(f"Text model error: {e}")
        return "focused", 0.0


# ── Signal 2: Keystroke dynamics ────────────────────────────
def detect_from_keystrokes(wpm: float, backspace_rate: float,
                            avg_pause_ms: float) -> tuple[str, float]:
    """
    Rule-based classifier using raw keystroke features.
    Used when keystroke_detector module is unavailable,
    or when key_events list is not provided.
    """
    if wpm == 0:
        return "focused", 0.0

    if wpm < 20 and avg_pause_ms > 1500:
        return "sad", 0.70
    if backspace_rate > 0.25 and wpm < 35:
        return "frustrated", 0.72
    if wpm < 25 and backspace_rate > 0.15:
        return "anxious", 0.65
    if wpm > 55 and backspace_rate < 0.08:
        return "focused", 0.75
    if wpm > 65:
        return "happy", 0.68
    return "focused", 0.55   # unclear — low confidence


# ── Signal 3: Facial expression (DeepFace) ──────────────────
def detect_from_face(frame) -> tuple[str | None, float]:
    if not _deepface_available or frame is None:
        return None, 0.0
    face_to_mood = {
        "happy":   "happy",
        "sad":     "sad",
        "angry":   "frustrated",
        "fear":    "anxious",
        "disgust": "frustrated",
        "surprise":"happy",
        "neutral": "focused",
    }
    try:
        result   = DeepFace.analyze(frame, actions=["emotion"],
                                    enforce_detection=False, silent=True)
        emotions = result[0]["emotion"]
        top      = max(emotions, key=emotions.get)
        conf     = emotions[top] / 100.0
        mood     = face_to_mood.get(top, "focused")
        return mood, conf
    except Exception:
        return None, 0.0


# ── API fallback ─────────────────────────────────────────────
def fallback_to_api(text: str) -> tuple[str, float]:
    if not _api_available or _groq_client is None:
        return "focused", 0.50
    try:
        response = _groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Classify the user's mood into exactly ONE word from this list: "
                        "happy, sad, frustrated, anxious, focused. "
                        "Reply with only that word, nothing else."
                    )
                },
                {
                    "role": "user",
                    "content": text or "no input"
                }
            ],
            max_tokens=3
        )
        mood = response.choices[0].message.content.strip().lower()
        if mood not in MOOD_STYLES:
            mood = "focused"
        return mood, 0.65
    except Exception as e:
        print(f"Groq fallback error: {e}")
        return "focused", 0.50


# ── Fusion: combine all signals ──────────────────────────────
def get_final_mood(
    text:           str   = "",
    wpm:            float = 0,
    backspace_rate: float = 0,
    avg_pause_ms:   float = 0,
    frame                 = None,
    verbose:        bool  = False,
    key_events:     list  = None,
) -> dict:
    """
    Fuse all available signals (text, keystrokes, face) and return a mood dict.

    Returns:
        mood        — final mood label
        confidence  — 0.0–1.0
        bg_color    — hex color for UI background
        emoji       — mood emoji
        tone        — teaching style description
        task_length — suggested task length
        source      — 'your_model' or 'api_fallback'
    """
    signals = []

    # Signal 1: Text model
    if text.strip():
        mood, conf = detect_from_text(text)
        signals.append((mood, conf, 0.50))   # weight 50%
        if verbose:
            print(f"  Text model    → {mood} ({conf:.0%})")

    # Signal 2: Keystroke dynamics
    # Prefer the imported ML detector (key_events), fall back to rule-based (wpm/etc.)
    if key_events and _keystroke_detector_available:
        mood, conf = detect_mood_from_keystrokes(key_events)
        signals.append((mood, conf, 0.30))   # weight 30%
        if verbose:
            print(f"  Keystroke ML  → {mood} ({conf:.0%})")
    elif wpm > 0:
        mood, conf = detect_from_keystrokes(wpm, backspace_rate, avg_pause_ms)
        signals.append((mood, conf, 0.30))   # weight 30%
        if verbose:
            print(f"  Keystroke rules → {mood} ({conf:.0%})")

    # Signal 3: Facial expression
    if frame is not None:
        mood, conf = detect_from_face(frame)
        if mood:
            signals.append((mood, conf, 0.20))  # weight 20%
            if verbose:
                print(f"  Face          → {mood} ({conf:.0%})")

    source = "your_model"

    if signals:
        scores = defaultdict(float)
        for m, c, w in signals:
            scores[m] += c * w

        best_mood  = max(scores, key=scores.get)
        best_score = scores[best_mood]

        if verbose:
            print(f"  Fusion score  → {best_mood} ({best_score:.2f})")

        # Not confident enough — hand off to Groq API
        if best_score < CONFIDENCE_THRESHOLD:
            if verbose:
                print(f"  Low confidence ({best_score:.2f}) → API fallback")
            best_mood, best_score = fallback_to_api(text)
            source = "api_fallback"
    else:
        # No signals at all — API handles everything
        best_mood, best_score = fallback_to_api(text)
        source = "api_fallback"

    style = MOOD_STYLES.get(best_mood, MOOD_STYLES["focused"])

    return {
        "mood":        best_mood,
        "confidence":  round(best_score, 2),
        "bg_color":    style["bg"],
        "emoji":       style["emoji"],
        "tone":        style["tone"],
        "task_length": style["task_length"],
        "source":      source,
    }


# ── Quick test when run directly ─────────────────────────────
if __name__ == "__main__":
    print("\n── Testing mood engine ──────────────────────────────\n")

    tests = [
        {"text": "I don't understand anything, so confused and frustrated"},
        {"text": "This is amazing, I finally understand it!"},
        {"text": "I'm so nervous about my exam tomorrow"},
        {"text": "Let me work through this step by step"},
        {"text": "I feel terrible, nothing is making sense"},
        {"text": "lol", "wpm": 15, "backspace_rate": 0.30},   # low confidence → API
        {"text": "", "wpm": 70, "backspace_rate": 0.05, "avg_pause_ms": 200},  # keystroke only
    ]

    for t in tests:
        result = get_final_mood(verbose=True, **t)
        print(f"  → {result['emoji']} {result['mood'].upper()} "
              f"({result['confidence']:.0%}) via {result['source']}")
        print(f"     bg: {result['bg_color']}  tone: {result['tone'][:40]}...")
        print()