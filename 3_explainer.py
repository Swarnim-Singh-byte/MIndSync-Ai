 #============================================================
# MINDSYNC AI — File 3: Explainer + Synthetic Student Data
# FINAL VERSION (SMART OFFLINE SYSTEM)
# ============================================================

import os
import json
import random
import pandas as pd
from faker import Faker
from datetime import datetime, timedelta
from groq import Groq
lient = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_api_explainer(topic, mood, tone, interests):

    interest = interests[0] if interests else "something interesting"

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                    f"You are a tutor.\n"
                    f"Student mood: {mood}\n"
                    f"Adapt explanation style to mood.\n"
                    f"Keep it clear and engaging."
                )
            },
            {
                "role": "user",
                "content": f"Explain {topic} using {interest} as example."
            }
        ],
        max_tokens=200
    )

    return response.choices[0].message.content.strip()
# ── API SETUP ───────────────────────────────────────────────
try:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    _api_available = True
except Exception:
    client = None
    _api_available = False

fake = Faker(["en_IN"])

# ── Interest bank ────────────────────────────────────────────
ALL_INTERESTS = [
    "Naruto", "Attack on Titan", "Dragon Ball Z", "One Piece",
    "Harry Potter", "Marvel", "DC Comics", "Minecraft",
    "Cricket", "Football", "Bollywood", "Money Heist",
    "Friends", "Stranger Things", "Pokemon", "Among Us",
]

SUBJECTS = [
    "Mathematics", "Physics", "Chemistry", "Biology",
    "History", "Geography", "Computer Science", "English",
]

LEARNING_STYLES = ["visual", "auditory", "reading", "kinesthetic"]
MOODS = ["happy", "sad", "frustrated", "anxious", "focused"]

# ── SMART EXPLANATION DATABASE ───────────────────────────────
EXPLANATIONS = {
    "Newton's First Law": {
        "simple": "An object stays at rest unless a force acts on it.",
        "detailed": "Newton’s First Law states that an object remains at rest or in uniform motion unless acted upon by an external force.",
        "fun": "Like Naruto standing still until someone pushes him into action — that's inertia!",
        "steps": [
            "Object is at rest",
            "No force is applied",
            "So it remains at rest"
        ]
    },

    "Photosynthesis": {
        "simple": "Plants make food using sunlight.",
        "detailed": "Photosynthesis is the process where plants convert sunlight into chemical energy using chlorophyll.",
        "fun": "Plants are like solar panels — they charge using sunlight!",
        "steps": [
            "Sunlight hits leaves",
            "Chlorophyll absorbs light",
            "Food (glucose) is produced"
        ]
    }
}

# ── Generate synthetic student profiles ──────────────────────
def generate_students(n: int = 100) -> pd.DataFrame:
    records = []

    for _ in range(n):
        subject_scores = {
            s: {
                "interest": random.randint(1, 10),
                "score": random.randint(40, 100),
            }
            for s in SUBJECTS
        }

        weak_subjects = [
            s for s, v in subject_scores.items() if v["score"] < 60
        ]

        records.append({
            "name": fake.name(),
            "age": random.randint(13, 20),
            "learning_style": random.choice(LEARNING_STYLES),
            "daily_hours": round(random.uniform(0.5, 6.0), 1),
            "interests": json.dumps(random.sample(ALL_INTERESTS, k=random.randint(2, 5))),
            "subject_scores": json.dumps(subject_scores),
            "weak_subjects": json.dumps(weak_subjects),
            "mood_history": json.dumps([random.choice(MOODS) for _ in range(7)]),
            "sessions_completed": random.randint(0, 50),
            "xp": random.randint(0, 2000),
            "streak_days": random.randint(0, 30),
        })

    df = pd.DataFrame(records)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/students.csv", index=False)

    print(f"✓ Generated {n} students → data/students.csv")
    return df


# ── SMART EXPLAINER ─────────────────────────────────────────
def explain_topic(topic, mood, tone, interests, level="high school"):

    # Try API first
    if _api_available:
        try:
            return call_api_explainer(topic, mood, tone, interests)
        except Exception as e:
            print(f"API failed → using fallback: {e}")

    # Fallback (offline system)
    content = EXPLANATIONS.get(topic)
    interest = interests[0] if interests else "something you like"

    if not content:
        return handle_unknown(topic, mood)

    if mood == "frustrated":
        return f"Let’s make this super simple:\n\n{content['simple']}"

    elif mood == "anxious":
        steps = "\n".join([f"• {s}" for s in content["steps"]])
        return f"Don’t worry, step by step:\n\n{steps}"

    elif mood == "happy":
        return f"This is fun!\n\n{content['fun']} (Think of {interest})"

    elif mood == "sad":
        return f"Let’s keep it light:\n\n{content['simple']}"

    else:
        return f"Here’s a detailed explanation:\n\n{content['detailed']}"

# ── HANDLE UNKNOWN TOPICS ───────────────────────────────────
def handle_unknown(topic, mood):

    if mood == "frustrated":
        return f"I might not have full data on '{topic}', but let’s break it down simply."

    elif mood == "anxious":
        return f"Don’t worry — even if '{topic}' is new, we’ll go step by step."

    elif mood == "happy":
        return f"Interesting topic! Let’s explore '{topic}' together."

    else:
        return f"I don’t have exact data for '{topic}', but I’ll help you understand basics."


# ── ADAPTIVE QUIZ ───────────────────────────────────────────
def generate_quiz(topic: str, mood: str, n_questions: int = 3):

    base_questions = {
        "Newton's First Law": [
            {
                "question": "What does Newton’s First Law describe?",
                "easy": ["Objects stay still", "Objects disappear", "Objects fly", "None"],
                "hard": ["Inertia", "Momentum", "Energy", "Force"],
                "answer_easy": "Objects stay still",
                "answer_hard": "Inertia"
            }
        ],

        "Photosynthesis": [
            {
                "question": "What do plants use for photosynthesis?",
                "easy": ["Sunlight", "Metal", "Plastic", "Air only"],
                "hard": ["Chlorophyll", "Nitrogen", "Protein", "Carbon fiber"],
                "answer_easy": "Sunlight",
                "answer_hard": "Chlorophyll"
            }
        ]
    }

    questions = base_questions.get(topic, [])

    result = []

    for q in questions[:n_questions]:

        if mood in ["frustrated", "sad", "anxious"]:
            result.append({
                "question": q["question"],
                "options": q["easy"],
                "answer": q["answer_easy"]
            })

        else:
            result.append({
                "question": q["question"],
                "options": q["hard"],
                "answer": q["answer_hard"]
            })

    return result


# ── SPACED REPETITION ───────────────────────────────────────
INTERVALS = [1, 3, 7, 14, 30]

def get_next_review(topic: str, times_reviewed: int) -> str:
    idx = min(times_reviewed, len(INTERVALS) - 1)
    days = INTERVALS[idx]
    due_date = datetime.now() + timedelta(days=days)
    return due_date.strftime("%Y-%m-%d")


# ── TEST ────────────────────────────────────────────────────
if __name__ == "__main__":

    df = generate_students(5)

    print("\n── Testing explainer ────────────────────────────────")
    explanation = explain_topic(
        topic="Newton's First Law",
        mood="frustrated",
        tone="simple",
        interests=["Naruto", "Cricket"],
    )
    print(explanation)

    print("\n── Testing quiz ─────────────────────────────────────")
    quiz = generate_quiz("Newton's First Law", "happy", 2)
    for q in quiz:
        print(q)

    print("\n── Spaced repetition ────────────────────────────────")
    for i in range(5):
        print(get_next_review("Physics", i))



options = [
    "It follows fixed rules",
    "It changes randomly",
    "It has no structure",
    "None of the above"
]

random.shuffle(options)

fake = Faker(["en_IN"])   # Indian names

# ── Interest bank ────────────────────────────────────────────
ALL_INTERESTS = [
    "Naruto", "Attack on Titan", "Dragon Ball Z", "One Piece",
    "Harry Potter", "Marvel", "DC Comics", "Minecraft",
    "Cricket", "Football", "Bollywood", "Money Heist",
    "Friends", "Stranger Things", "Pokemon", "Among Us",
]

SUBJECTS = [
    "Mathematics", "Physics", "Chemistry", "Biology",
    "History", "Geography", "Computer Science", "English",
]

LEARNING_STYLES = ["visual", "auditory", "reading", "kinesthetic"]
MOODS           = ["happy", "sad", "frustrated", "anxious", "focused"]

# ── Generate synthetic student profiles ──────────────────────
def generate_students(n: int = 100) -> pd.DataFrame:
    records = []
    for _ in range(n):
        subject_scores = {
            s: {
                "interest": random.randint(1, 10),
                "score":    random.randint(40, 100),
            }
            for s in SUBJECTS
        }

        weak_subjects = [
            s for s, v in subject_scores.items() if v["score"] < 60
        ]

        records.append({
            "name":            fake.name(),
            "age":             random.randint(13, 20),
            "learning_style":  random.choice(LEARNING_STYLES),
            "daily_hours":     round(random.uniform(0.5, 6.0), 1),
            "interests":       json.dumps(random.sample(ALL_INTERESTS, k=random.randint(2, 5))),
            "subject_scores":  json.dumps(subject_scores),
            "weak_subjects":   json.dumps(weak_subjects),
            "mood_history":    json.dumps([random.choice(MOODS) for _ in range(7)]),
            "sessions_completed": random.randint(0, 50),
            "xp":              random.randint(0, 2000),
            "streak_days":     random.randint(0, 30),
        })

    df = pd.DataFrame(records)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/students.csv", index=False)

    print(f"✓ Generated {n} students → data/students.csv")
    return df


# ── Core explainer function (FULLY OFFLINE) ───────────────────
def explain_topic(
    topic: str,
    mood: str,
    tone: str,
    interests: list[str],
    level: str = "high school",
) -> str:
    return _fallback_explanation(topic, mood, interests)


# ── Smart fallback explanation ────────────────────────────────
def _fallback_explanation(topic, mood, interests):
    interest = interests[0] if interests else "something you enjoy"

    if mood == "frustrated":
        style = "Let’s make this super simple."
    elif mood == "anxious":
        style = "Don’t worry, we’ll go step by step."
    elif mood == "happy":
        style = "This is fun! Let’s dive in."
    elif mood == "sad":
        style = "Let’s keep this light and easy."
    else:
        style = "Let’s understand this clearly."

    return (
        f"{style}\n\n"
        f"Think of **{topic}** like something in {interest}. "
        f"It follows patterns and rules that stay consistent.\n\n"
        f"Once you understand the pattern, everything becomes easier. "
        f"You’ve got this 💪"
    )


# ── Generate quiz questions (OFFLINE) ─────────────────────────
def generate_quiz(topic: str, mood: str, n_questions: int = 3) -> list[dict]:

    return [{
        "question": f"What is a key idea of {topic}?",
        "options": [
            "It follows fixed rules",
            "It changes randomly",
            "It has no structure",
            "None of the above"
        ],
        "answer": "It follows fixed rules",
    } for _ in range(n_questions)]


# ── Spaced repetition scheduler ──────────────────────────────
INTERVALS = [1, 3, 7, 14, 30]

def get_next_review(topic: str, times_reviewed: int) -> str:
    idx = min(times_reviewed, len(INTERVALS) - 1)
    days = INTERVALS[idx]
    due_date = datetime.now() + timedelta(days=days)
    return due_date.strftime("%Y-%m-%d")


# ── Quick test ───────────────────────────────────────────────
if __name__ == "__main__":

    df = generate_students(5)

    print("\n── Testing explainer ────────────────────────────────")
    explanation = explain_topic(
        topic="Newton's First Law",
        mood="frustrated",
        tone="simple",
        interests=["Naruto", "Cricket"],
    )
    print(explanation)

    print("\n── Testing quiz ─────────────────────────────────────")
    quiz = generate_quiz("Newton's First Law", "happy", 2)
    for q in quiz:
        print(q)

    print("\n── Spaced repetition ────────────────────────────────")
    for i in range(5):
        print(get_next_review("Physics", i))

def call_api_explainer(topic, mood, tone, interests):

    interest = interests[0] if interests else "something interesting"

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                    f"You are a tutor.\n"
                    f"Student mood: {mood}\n"
                    f"Teaching tone: {tone}\n"
                    f"Explain clearly and adapt style to mood."
                )
            },
            {
                "role": "user",
                "content": f"Explain {topic} using {interest} as an example."
            }
        ],
        max_tokens=200
    )

    return response.choices[0].message.content.strip()