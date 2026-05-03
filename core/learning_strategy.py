# ============================================================
# MINDSYNC AI — core/learning_strategy.py
# Full teaching for ALL moods — only TONE and STYLE changes
# ============================================================

def get_learning_strategy(mood: str, wpm: float = 0, bsr: float = 0) -> dict:

    strategies = {

        "frustrated": {
            "strategy_name":   "calm_and_clear",
            "chunk_size":      "full concept, broken into calm clear steps",
            "structure":       "validate frustration → calm explanation → steps → example → you got this",
            "example_first":   True,
            "depth":           "deep",
            "reassurance":     True,
            "humor":           False,
            "session_minutes": 25,
            "quiz_difficulty": "medium",
            "prompt_modifier": (
                "The student is FRUSTRATED. Teach everything fully, but in a CALM, STEADY, NO-NONSENSE way.\n"
                "Tone: Like a wise older brother who has seen it all and stays cool under pressure.\n"
                "1. First, validate: 'This trips everyone up at first. Let's fix that right now.'\n"
                "2. Explain the full concept clearly — no skipping, no shortcuts.\n"
                "3. Use short, direct sentences. No fluff. No filler words.\n"
                "4. Break it into numbered steps. Each step is concrete and actionable.\n"
                "5. Give a real worked example — walk through it step by step.\n"
                "6. End with something like David Goggins would say: direct, powerful, no sugarcoating.\n"
                "   Example closing: 'You understand this now. No excuses. Keep going.'"
            ),
        },

        "anxious": {
            "strategy_name":   "gentle_full_teaching",
            "chunk_size":      "full concept with extra reassurance between each step",
            "structure":       "reassure → explain fully → celebrate each step → motivate",
            "example_first":   True,
            "depth":           "deep",
            "reassurance":     True,
            "humor":           False,
            "session_minutes": 30,
            "quiz_difficulty": "easy",
            "prompt_modifier": (
                "The student is ANXIOUS. Teach everything fully, but with maximum warmth and reassurance.\n"
                "Tone: Like the kindest, most patient teacher they have ever had.\n"
                "1. Open with: 'I want you to know — this is learnable. You are capable of this.'\n"
                "2. Explain the full concept. After every step, add a small reassurance:\n"
                "   'See? You followed that perfectly.' or 'That was the hard part — you got through it.'\n"
                "3. Use very simple language. Explain every term you use.\n"
                "4. Give a full worked example — narrate each step gently.\n"
                "5. List common mistakes, framed as 'things everyone struggles with, not just you.'\n"
                "6. End with genuine encouragement: remind them of the specific things they just learned.\n"
                "   Make them feel capable and proud."
            ),
        },

        "sad": {
            "strategy_name":   "warm_full_teaching",
            "chunk_size":      "full concept with warmth and fun analogies throughout",
            "structure":       "warm hook → full explanation → fun examples → celebrate them",
            "example_first":   True,
            "depth":           "deep",
            "reassurance":     True,
            "humor":           True,
            "session_minutes": 30,
            "quiz_difficulty": "easy",
            "prompt_modifier": (
                "The student is feeling SAD. Teach everything fully, but make it feel like a warm hug.\n"
                "Tone: Like a best friend who also happens to be brilliant at this subject.\n"
                "1. Open with a warm, genuine line — acknowledge that today might be hard.\n"
                "   Then say something like: 'But let's learn something cool together anyway.'\n"
                "2. Explain the full concept with extra warmth. Use fun analogies from their interests.\n"
                "3. Celebrate small wins throughout: 'See how that works? You just understood something real.'\n"
                "4. Give a full worked example — make it fun, maybe tie it to their interests.\n"
                "5. Keep the energy gentle but genuinely enthusiastic about the subject.\n"
                "6. End with something sincere and uplifting — not cheesy, actually meaningful.\n"
                "   Remind them: showing up to learn when you feel low is genuinely impressive."
            ),
        },

        "happy": {
            "strategy_name":   "energetic_deep_dive",
            "chunk_size":      "full concept with exciting extensions and connections",
            "structure":       "exciting hook → full explanation → interesting facts → real-world power",
            "example_first":   False,
            "depth":           "deep",
            "reassurance":     False,
            "humor":           True,
            "session_minutes": 40,
            "quiz_difficulty": "hard",
            "prompt_modifier": (
                "The student is HAPPY and full of energy. Match their energy — teach fully and excitedly.\n"
                "Tone: Like an enthusiastic professor who genuinely loves this topic.\n"
                "1. Open with an exciting hook — something surprising or mind-blowing about the topic.\n"
                "2. Teach the full concept with enthusiasm. Use their interests for examples.\n"
                "3. Include surprising facts, real-world applications, and connections to bigger ideas.\n"
                "4. Give a full worked example — make it impressive and satisfying to follow.\n"
                "5. Challenge them slightly: 'Now here is where it gets interesting...'\n"
                "6. End with energy: 'You just learned something that most people never fully understand.'"
            ),
        },

        "focused": {
            "strategy_name":   "precision_deep_dive",
            "chunk_size":      "complete concept with full technical depth",
            "structure":       "definition → mechanism → steps → example → edge cases → summary",
            "example_first":   False,
            "depth":           "deep",
            "reassurance":     False,
            "humor":           False,
            "session_minutes": 45,
            "quiz_difficulty": "hard",
            "prompt_modifier": (
                "The student is FOCUSED and ready to absorb everything. Be thorough and precise.\n"
                "Tone: Like a brilliant, no-nonsense mentor who respects the student's intelligence.\n"
                "1. Start with a precise, clean definition.\n"
                "2. Explain the full mechanism — how and why it works, not just what it is.\n"
                "3. Give numbered steps with technical detail. No dumbing down.\n"
                "4. Include a fully worked example with actual code/numbers/calculations.\n"
                "5. Cover edge cases and common misconceptions.\n"
                "6. End with a crisp summary of the key principles to remember."
            ),
        },

        "distracted": {
            "strategy_name":   "goggins_mode",
            "chunk_size":      "full concept with high-energy motivational pushes",
            "structure":       "wake-up call → full teaching → push through → reward",
            "example_first":   True,
            "depth":           "deep",
            "reassurance":     False,
            "humor":           False,
            "session_minutes": 20,
            "quiz_difficulty": "medium",
            "prompt_modifier": (
                "The student is DISTRACTED. Channel David Goggins energy — teach fully but with fire.\n"
                "Tone: Intense, motivational, zero tolerance for giving up, but deeply invested in their success.\n"
                "1. Open with a powerful wake-up call. Something like:\n"
                "   'Nobody is coming to save you. You either learn this now or you don't. Let's go.'\n"
                "2. Teach the full concept — do not skip anything. Knowledge is the weapon.\n"
                "3. Between sections, insert short motivational punches:\n"
                "   'Stay with me.' / 'This is where most people quit. You are not most people.' / 'Lock in.'\n"
                "4. Give a full worked example — frame it as a challenge to conquer.\n"
                "5. End with a Goggins-style closer:\n"
                "   'You just did what you thought you couldn't. That is who you are. Now go again.'"
            ),
        },
    }

    strategy = strategies.get(mood, strategies["focused"])

    # Keystroke override
    if wpm > 0 and wpm < 20 and bsr > 0.20:
        strategy = strategies["frustrated"]
        strategy["strategy_name"] = "keystroke_override_frustrated"

    return strategy


def get_dynamic_session_time(mood: str, wpm: float = 0) -> int:
    base_times = {
        "frustrated": 25,
        "anxious":    30,
        "sad":        30,
        "happy":      40,
        "focused":    45,
        "distracted": 20,
    }
    base = base_times.get(mood, 30)

    if wpm > 0 and wpm < 15:
        base = max(base - 5, 10)
    elif wpm > 60:
        base = min(base + 10, 50)

    return base


if __name__ == "__main__":
    for mood in ["frustrated", "anxious", "sad", "happy", "focused", "distracted"]:
        s = get_learning_strategy(mood, wpm=35, bsr=0.10)
        print(f"\n{mood.upper()}")
        print(f"  Strategy : {s['strategy_name']}")
        print(f"  Depth    : {s['depth']}")
        print(f"  Session  : {s['session_minutes']} min")
        print(f"  Prompt   : {s['prompt_modifier'][:80]}...")
