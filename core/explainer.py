# ============================================================
# MINDSYNC AI — core/explainer.py
# Full teaching for ALL moods — tone/style adapts, depth never shrinks
# ============================================================

import os
import json
from core.learning_strategy import get_learning_strategy

try:
    from groq import Groq
    _client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))
    _api_available = True
except Exception:
    _client = None
    _api_available = False


def explain_topic(
    topic:     str,
    mood:      str,
    tone:      str,
    interests: list,
    wpm:       float = 0,
    bsr:       float = 0,
    level:     str   = "high school",
) -> str:
    strategy      = get_learning_strategy(mood, wpm, bsr)
    interests_str = ", ".join(interests) if interests else "general pop culture"

    system = f"""You are MindSync AI — a world-class personal tutor.
You ALWAYS teach the full concept in complete detail. You NEVER skip content.
The ONLY thing that changes between moods is your TONE, STYLE, and EMOTIONAL DELIVERY.

=== STUDENT PROFILE ===
Mood      : {mood}
Interests : {interests_str}
Level     : {level}
WPM       : {wpm:.0f}
Backspace : {bsr*100:.0f}%

=== YOUR TONE & STYLE FOR THIS MOOD ===
{strategy['prompt_modifier']}

=== WHAT YOU MUST ALWAYS TEACH (for every mood, no exceptions) ===
1. HOOK — Connect {topic} to something specific from: {interests_str}
   Use a real character name, scene, or moment. Make it vivid.

2. CORE CONCEPT — Explain what {topic} is in clear, simple language.
   Define every term. Assume they are smart but new to this.

3. HOW IT WORKS — Step-by-step numbered breakdown.
   Minimum 3 steps. Each step 2-4 sentences. Use **bold** headers.

4. WORKED EXAMPLE — One complete, fully worked example.
   If code: show actual runnable code with comments.
   If math/science: show full calculation with each step explained.
   If concept: show a real-world scenario played out fully.

5. COMMON MISTAKES — 2-3 mistakes students typically make.
   For each: what the mistake is, why it happens, how to avoid it.

6. QUICK SUMMARY — 3-4 bullet points of the most important things to remember.

7. CLOSING — End in the tone matching the mood above.
   This is where the emotional style matters most.

=== FORMATTING ===
- Use markdown: **bold** for headers, ``` for code blocks
- Minimum length: 400 words (full teaching, always)
- Use their interests naturally throughout — not just in the hook
- Do NOT add a document title at the very top
- Start directly with the hook

=== INTEREST RULE ===
Reference {interests_str} at least twice — specifically, not vaguely.
"""

    if not _api_available:
        return _fallback_explanation(topic, mood, interests, strategy)

    try:
        msg = _client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=1500,
            temperature=0.75,
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": f"Teach me everything about: {topic}"}
            ],
        )
        return msg.choices[0].message.content

    except Exception:
        try:
            msg = _client.chat.completions.create(
                model="llama-3.1-8b-instant",
                max_tokens=1500,
                temperature=0.75,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user",   "content": f"Teach me everything about: {topic}"}
                ],
            )
            return msg.choices[0].message.content
        except Exception as e2:
            return _fallback_explanation(topic, mood, interests, strategy)


def _fallback_explanation(topic, mood, interests, strategy):
    interest = interests[0] if interests else "your favourite show"
    tone_open = {
        "sad":         f"Hey — showing up to learn when you're feeling low? That already makes you different. Let's do this together. 💛\n\n",
        "frustrated":  f"This trips everyone up. Let's fix that right now, calmly and completely.\n\n",
        "anxious":     f"I want you to know — this is 100% learnable. We'll go through it together, step by step.\n\n",
        "happy":       f"Let's GO! You picked a great topic — this one is actually really powerful once you see it.\n\n",
        "focused":     f"",
        "distracted":  f"Nobody is coming to save you. You either learn this now or you don't. Let's go.\n\n",
    }
    opening = tone_open.get(mood, "")
    return (
        f"{opening}"
        f"**{topic}** — think of it like organizing {interest}'s crew roster. "
        f"Each member has a position, and you can add, remove, or check on any of them.\n\n"
        f"**How it works:**\n"
        f"1. You define a collection of items in a specific order.\n"
        f"2. Each item has a position (index) starting from 0.\n"
        f"3. You can read, add, remove, or change any item using that index.\n\n"
        f"**Example:**\n"
        f"```python\n"
        f"crew = ['Luffy', 'Zoro', 'Nami', 'Sanji']\n"
        f"print(crew[0])      # 'Luffy' — index 0 is first\n"
        f"crew.append('Robin') # adds Robin to the end\n"
        f"crew.remove('Nami')  # removes Nami\n"
        f"print(len(crew))    # 4 — how many members\n"
        f"```\n\n"
        f"**Common mistakes:**\n"
        f"- Forgetting that indexing starts at 0, not 1\n"
        f"- Trying to access an index that doesn't exist (IndexError)\n"
        f"- Modifying a list while looping through it\n\n"
        f"**Remember:** Lists are ordered, mutable, and can hold any data type.\n\n"
        f"You just learned something real. Keep going. 💪"
    )


def generate_quiz(topic: str, mood: str, n_questions: int = 3,
                  wpm: float = 0, bsr: float = 0) -> list:
    strategy   = get_learning_strategy(mood, wpm, bsr)
    difficulty = strategy["quiz_difficulty"]

    difficulty_instructions = {
        "easy": (
            "Make questions very straightforward. "
            "Test only the single most important idea. "
            "Wrong options should be obviously wrong."
        ),
        "medium": (
            "Mix recall and application questions. "
            "Wrong options should be plausible but clearly incorrect on reflection."
        ),
        "hard": (
            "Include application and analysis questions. "
            "Wrong options should be subtle and require real understanding to eliminate."
        ),
    }

    prompt = f"""Generate {n_questions} multiple choice questions about: {topic}
Difficulty: {difficulty}
Instructions: {difficulty_instructions[difficulty]}

Return ONLY valid JSON — a list of objects with keys:
question (string), options (list of 4 strings), answer (string matching one option exactly)

No markdown, no explanation, just the JSON array."""

    if not _api_available:
        return [{
            "question": f"What is the core idea of {topic}?",
            "options":  ["Option A", "Option B", "Option C", "Option D"],
            "answer":   "Option A",
        }] * n_questions

    try:
        msg = _client.chat.completions.create(
            model="llama-3.1-8b-instant",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = msg.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw.strip())
    except Exception as e:
        print(f"Quiz generation error: {e}")
        return []


if __name__ == "__main__":
    for mood in ["sad", "frustrated", "anxious", "happy", "focused", "distracted"]:
        print(f"\n{'='*60}")
        print(f"MOOD: {mood.upper()}")
        print('='*60)
        result = explain_topic(
            topic     = "Python lists",
            mood      = mood,
            tone      = "",
            interests = ["Naruto", "One Piece"],
            wpm       = 30,
            bsr       = 0.15,
        )
        print(result)
        print()
