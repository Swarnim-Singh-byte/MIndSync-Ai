
# ============================================================
# MINDSYNC AI — File 4: Break System + Session Manager (FINAL)
# ============================================================

import time
import json
import os
from datetime import datetime
from typing import Optional

# ── Break types ──────────────────────────────────────────────
BREAKS = {
    "water": {
        "label":    "💧 Water Break",
        "duration": 60,
        "tip":      "Drink a full glass of water. Hydration improves focus.",
        "color":    "#E3F2FD",
    },
    "meditation": {
        "label":    "🧘 Meditation",
        "duration": 300,
        "tip":      "Try box breathing: inhale 4s → hold 4s → exhale 4s → hold 4s.",
        "color":    "#F3E5F5",
    },
    "stretch": {
        "label":    "🤸 Stretch Break",
        "duration": 180,
        "tip":      "Roll your neck, stretch arms, and relax shoulders.",
        "color":    "#E8F5E9",
    },
    "eyes": {
        "label":    "👁️ Eye Rest",
        "duration": 120,
        "tip":      "Look 20 feet away for 20 seconds.",
        "color":    "#FFF9C4",
    },
    "snack": {
        "label":    "🍎 Snack Break",
        "duration": 300,
        "tip":      "Eat fruit or nuts — boosts brain energy.",
        "color":    "#FFF3E0",
    },
}

# ── Break rules ──────────────────────────────────────────────
BREAK_RULES = [
    {"after_minutes": 25, "mood": None,         "suggest": "water"},
    {"after_minutes": 45, "mood": None,         "suggest": "stretch"},
    {"after_minutes": 25, "mood": "frustrated", "suggest": "meditation"},
    {"after_minutes": 20, "mood": "anxious",    "suggest": "meditation"},
    {"after_minutes": 60, "mood": None,         "suggest": "snack"},
    {"after_minutes": 30, "mood": "sad",        "suggest": "stretch"},
]

# ── Cooldown system ─────────────────────────────────────────
LAST_BREAK_TIME = 0
COOLDOWN_SECONDS = 600  # 10 min


from typing import Optional

def suggest_break(study_minutes: float, mood: str) -> Optional[dict]:
    """Smart break suggestion"""

    global LAST_BREAK_TIME

    # prevent spam
    if time.time() - LAST_BREAK_TIME < COOLDOWN_SECONDS:
        return None

    valid_rules = []

    for rule in BREAK_RULES:
        mood_match = rule["mood"] is None or rule["mood"] == mood
        if study_minutes >= rule["after_minutes"] and mood_match:
            valid_rules.append(rule)

    if not valid_rules:
        return None

    # choose best (largest time threshold)
    best_rule = max(valid_rules, key=lambda r: r["after_minutes"])
    break_type = best_rule["suggest"]

    suggestion = {
        "type": break_type,
        "after": study_minutes,
        **BREAKS[break_type],
    }

    # mood-based enhancement
    if mood == "frustrated":
        suggestion["tip"] += " Take a deep breath — you're doing fine."
    elif mood == "anxious":
        suggestion["tip"] += " Slow down, no pressure."
    elif mood == "sad":
        suggestion["tip"] += " A short break can lift your mood."

    LAST_BREAK_TIME = time.time()

    return suggestion


# ── XP system ────────────────────────────────────────────────
XP_RULES = {
    "quiz_correct":    10,
    "quiz_attempt":     3,
    "session_complete": 20,
    "streak_bonus":     15,
    "break_taken":       5,
    "topic_completed":  25,
}

BADGES = [
    {"name": "First Steps",    "xp_required": 50,   "emoji": "👶"},
    {"name": "Getting Warm",   "xp_required": 150,  "emoji": "🔥"},
    {"name": "On A Roll",      "xp_required": 300,  "emoji": "🚀"},
    {"name": "Study Warrior",  "xp_required": 600,  "emoji": "⚔️"},
    {"name": "Knowledge King", "xp_required": 1000, "emoji": "👑"},
]


def calculate_xp(action: str, streak: int = 0) -> int:
    base = XP_RULES.get(action, 0)
    if action == "session_complete" and streak > 0:
        base += XP_RULES["streak_bonus"] * min(streak, 5)
    return base


def get_badge(total_xp: int) -> Optional[dict]:
    earned = [b for b in BADGES if total_xp >= b["xp_required"]]
    return earned[-1] if earned else None


# ── Session storage ─────────────────────────────────────────
SESSION_FILE = "data/sessions.json"


def load_sessions() -> list:
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE) as f:
            return json.load(f)
    return []


def save_session(student_name: str, mood: str, topic: str,
                 duration_min: float, quiz_score: int = 0):

    os.makedirs("data", exist_ok=True)
    sessions = load_sessions()

    xp = calculate_xp("session_complete") + (quiz_score // 10)

    new_session = {
        "student": student_name,
        "mood": mood,
        "topic": topic,
        "duration_min": round(duration_min, 1),
        "quiz_score": quiz_score,
        "timestamp": datetime.now().isoformat(),
        "xp_earned": xp,
    }

    sessions.append(new_session)

    with open(SESSION_FILE, "w") as f:
        json.dump(sessions, f, indent=2)

    return new_session


def get_student_stats(student_name: str) -> dict:

    sessions = [s for s in load_sessions() if s["student"] == student_name]

    if not sessions:
        return {
            "sessions": 0,
            "total_xp": 0,
            "avg_score": 0,
            "badge": None
        }

    total_xp = sum(s.get("xp_earned", 0) for s in sessions)
    avg_score = sum(s.get("quiz_score", 0) for s in sessions) / len(sessions)
    badge = get_badge(total_xp)

    return {
        "sessions": len(sessions),
        "total_xp": total_xp,
        "avg_score": round(avg_score, 1),
        "badge": badge,
        "mood_history": [s["mood"] for s in sessions[-7:]],
    }


# ── Test ────────────────────────────────────────────────────
if __name__ == "__main__":

    print("── Break suggestions ────────────────────────────────")
    tests = [(26, "happy"), (26, "frustrated"), (46, "happy"), (61, "sad")]

    for mins, mood in tests:
        s = suggest_break(mins, mood)
        if s:
            print(f"{mins} min + {mood} → {s['label']}")
            print(f"Tip: {s['tip']}")

    print("\n── XP system ───────────────────────────────────────")
    total = 0
    for action in ["quiz_correct", "session_complete", "break_taken"]:
        xp = calculate_xp(action)
        total += xp
        badge = get_badge(total)
        print(f"{action} → +{xp} XP | Total: {total} | Badge: {badge}")

    print("\n── Session test ───────────────────────────────────")
    save_session("Swarnim", "focused", "Physics", 30, 80)
    print(get_student_stats("Swarnim"))