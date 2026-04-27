
# ============================================================
# MINDSYNC AI — Keystroke Mood Detector
# ============================================================

import numpy as np


# ─────────────────────────────────────────────────────────────
# Feature Extraction
# ─────────────────────────────────────────────────────────────
def extract_features(key_events):
    """
    key_events: list of dicts
    Example:
    [
        {"key": "a", "time": 0.1},
        {"key": "b", "time": 0.3},
        {"key": "Backspace", "time": 0.6}
    ]
    """

    if not key_events or len(key_events) < 2:
        return None

    times = [e["time"] for e in key_events]

    # Time gaps between keystrokes
    gaps = np.diff(times)

    avg_gap = np.mean(gaps)
    std_gap = np.std(gaps)

    total_time = times[-1] - times[0]
    total_keys = len(key_events)

    # Words per minute (approx)
    wpm = (total_keys / 5) / (total_time / 60) if total_time > 0 else 0

    # Backspace rate
    backspaces = sum(1 for e in key_events if e["key"] == "Backspace")
    backspace_rate = backspaces / total_keys if total_keys > 0 else 0

    return {
        "wpm": wpm,
        "avg_gap": avg_gap,
        "std_gap": std_gap,
        "backspace_rate": backspace_rate
    }


# ─────────────────────────────────────────────────────────────
# Rule-Based Mood Detection
# ─────────────────────────────────────────────────────────────
def detect_mood_from_keystrokes(key_events):
    features = extract_features(key_events)

    if not features:
        return "focused", 0.3

    wpm = features["wpm"]
    gap = features["avg_gap"]
    std = features["std_gap"]
    backspace = features["backspace_rate"]

    # 🧠 Rules (you can tweak these)
    if backspace > 0.25:
        return "frustrated", 0.8

    if wpm < 20 or gap > 1.5:
        return "anxious", 0.7

    if std > 1.0:
        return "sad", 0.6

    if 30 <= wpm <= 80 and backspace < 0.1:
        return "focused", 0.8

    if wpm > 80:
        return "happy", 0.7

    return "focused", 0.5


# ─────────────────────────────────────────────────────────────
# Optional ML Placeholder (future upgrade)
# ─────────────────────────────────────────────────────────────
def train_model(data):
    """
    Placeholder for ML training (RandomForest etc.)
    """
    pass


# ─────────────────────────────────────────────────────────────
# Quick Test
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    sample = [
        {"key": "h", "time": 0.1},
        {"key": "e", "time": 0.3},
        {"key": "l", "time": 0.5},
        {"key": "l", "time": 0.7},
        {"key": "o", "time": 1.0},
        {"key": "Backspace", "time": 1.4},
    ]

    mood, conf = detect_mood_from_keystrokes(sample)

    print("Detected Mood:", mood)
    print("Confidence:", conf)