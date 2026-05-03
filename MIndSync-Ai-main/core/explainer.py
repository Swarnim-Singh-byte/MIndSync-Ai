# ============================================================
# MINDSYNC AI — CLEAN EXPLAINER (HYBRID SYSTEM)
# ============================================================

import os
from datetime import datetime, timedelta
from groq import Groq

# ── API SETUP ───────────────────────────────────────────────
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None


# ============================================================
# 🔥 MAIN EXPLAIN FUNCTION (HYBRID)
# ============================================================

def explain_topic(topic, mood, tone, interests, level="high school"):
    if client is None:
        return fallback_explanation(topic, mood, interests)

    print("🚀 USING API")
    return call_api_explainer(topic, mood, tone, interests)


# ============================================================
# 🤖 API EXPLAINER (REAL TEACHING)
# ============================================================

def call_api_explainer(topic, mood, tone, interests):

    if client is None:
        return fallback_explanation(topic, mood, interests)

    interest = interests[0] if interests else "something interesting"

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": f"""
You are an expert teacher.

Teach in this structure:
1. What is it
2. How it works
3. Example
4. Analogy using student's interest
5. Summary

Adapt tone to mood: {mood}
Keep it simple and clear.
"""
                },
                {
                    "role": "user",
                    "content": f"Explain {topic} using {interest}"
                }
            ],
            max_tokens=400
        )

        return response.choices[0].message.content.strip()
    except Exception:
        return fallback_explanation(topic, mood, interests)


# ============================================================
# 🧠 FALLBACK (SMART OFFLINE TEACHING)
# ============================================================

def fallback_explanation(topic, mood, interests):

    interest = interests[0] if interests else "something you like"
    topic_lower = topic.lower()

    # Known topics
    if "python" in topic_lower:
        definition = "Python is a programming language used to write instructions for computers."
        working = "You write code, run it, and the computer executes it."
        example = "print('Hello') → shows text on screen"

    elif "deepface" in topic_lower:
        definition = "DeepFace is a Python library for face recognition and emotion detection."
        working = "It detects faces in images and uses AI models to analyze them."
        example = "Upload image → detect face → predict emotion"

    elif "newton" in topic_lower:
        definition = "Newton’s First Law states that an object stays still unless a force acts on it."
        working = "Objects resist changes in motion (inertia)."
        example = "A ball won’t move unless you push it"

    else:
        definition = f"{topic} is a concept used to solve problems."
        working = "It follows certain rules that you apply step by step."
        example = "Understanding the rule helps solve real problems."

    return f"""
📘 {topic}

1️⃣ What is it?
{definition}

2️⃣ How does it work?
{working}

3️⃣ Example
{example}

4️⃣ Analogy ({interest})
Just like things follow rules in {interest}, this concept also follows fixed rules.

5️⃣ Summary
Once you understand the rule, applying it becomes easy.

💡 You’re doing great. Keep going.
"""


# ============================================================
# 📝 QUIZ GENERATOR
# ============================================================

def generate_quiz(topic, mood, n_questions=3):

    questions = []

    for _ in range(n_questions):
        questions.append({
            "question": f"What is a key idea of {topic}?",
            "options": [
                "It follows fixed rules",
                "It changes randomly",
                "It has no structure",
                "None of the above"
            ],
            "answer": "It follows fixed rules"
        })

    return questions


# ============================================================
# ⏳ SPACED REPETITION
# ============================================================

INTERVALS = [1, 3, 7, 14, 30]

def get_next_review(topic, times_reviewed):
    idx = min(times_reviewed, len(INTERVALS) - 1)
    days = INTERVALS[idx]
    due_date = datetime.now() + timedelta(days=days)
    return due_date.strftime("%Y-%m-%d")


# ============================================================
# 🧪 TEST
# ============================================================

if __name__ == "__main__":

    print("\n── Testing Explainer ─────────────────────")

    explanation = explain_topic(
        topic="DeepFace",
        mood="sad",
        tone="simple",
        interests=["One Piece"]
    )

    print(explanation)

    print("\n── Testing Quiz ──────────────────────────")
    quiz = generate_quiz("DeepFace", "happy", 2)
    for q in quiz:
        print(q)

    print("\n── Spaced Repetition ─────────────────────")
    for i in range(5):
        print(get_next_review("AI", i))