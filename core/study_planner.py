# ============================================================
# MINDSYNC AI — core/study_planner.py
# Personalized adaptive study plan generator
# ============================================================

import json
import os
from datetime import datetime, timedelta

PLANNER_FILE = "data/study_plan.json"
os.makedirs("data", exist_ok=True)

# ── Mood → intensity mapping ─────────────────────────────────
MOOD_INTENSITY = {
    "frustrated": {"sessions": 1, "duration_min": 10, "topic_count": 1},
    "anxious":    {"sessions": 1, "duration_min": 15, "topic_count": 1},
    "sad":        {"sessions": 2, "duration_min": 20, "topic_count": 1},
    "happy":      {"sessions": 3, "duration_min": 30, "topic_count": 2},
    "focused":    {"sessions": 3, "duration_min": 40, "topic_count": 3},
}

BREAK_FREQUENCY = {
    "frustrated": 10,   # break every 10 min
    "anxious":    15,
    "sad":        20,
    "happy":      30,
    "focused":    40,
}

LEARNING_STYLE_TIPS = {
    "videos":            "Watch a short video explanation first, then read notes.",
    "reading":           "Read the concept thoroughly before attempting problems.",
    "practice problems": "Jump straight into problems — learn by doing.",
}


# ── Core planner logic ───────────────────────────────────────
def create_study_plan(
    subject:        str,
    topics:         list[str],
    weak_topics:    list[str],
    exam_date:      str,        # "YYYY-MM-DD"
    daily_hours:    float,
    preferred_time: str,        # "morning" / "afternoon" / "evening"
    learning_style: str,
) -> dict:
    """
    Builds a day-by-day study plan from today until exam date.
    Weak topics get more time. Plan is saved to disk.
    """
    today     = datetime.now().date()
    try:
        exam      = datetime.strptime(exam_date, "%Y-%m-%d").date()
    except ValueError:
        exam      = today + timedelta(days=7)

    days_left = max((exam - today).days, 1)
    daily_min = int(daily_hours * 60)

    # Weight topics — weak topics get 2x time
    weighted = []
    for t in topics:
        weight = 2 if t in weak_topics else 1
        weighted.extend([t] * weight)

    # Distribute topics across days
    schedule = {}
    topic_idx = 0
    for i in range(days_left):
        date_str  = (today + timedelta(days=i)).strftime("%Y-%m-%d")
        day_topics = []
        time_left  = daily_min

        while time_left > 0 and weighted:
            topic     = weighted[topic_idx % len(weighted)]
            # Weak topics get more time per slot
            slot_min  = 40 if topic in weak_topics else 25
            if time_left < slot_min:
                break
            day_topics.append({
                "topic":       topic,
                "duration_min":slot_min,
                "is_weak":     topic in weak_topics,
                "completed":   False,
                "score":       None,
            })
            time_left -= slot_min
            topic_idx += 1

        schedule[date_str] = {
            "date":           date_str,
            "sessions":       day_topics,
            "total_min":      daily_min - time_left,
            "preferred_time": preferred_time,
            "style_tip":      LEARNING_STYLE_TIPS.get(learning_style, ""),
            "mood":           None,       # filled in at session time
            "completed":      False,
            "rescheduled":    False,
        }

    plan = {
        "subject":        subject,
        "topics":         topics,
        "weak_topics":    weak_topics,
        "exam_date":      exam_date,
        "daily_hours":    daily_hours,
        "preferred_time": preferred_time,
        "learning_style": learning_style,
        "days_left":      days_left,
        "created_at":     str(today),
        "schedule":       schedule,
    }

    _save_plan(plan)
    return plan


def get_todays_plan(mood: str = "focused") -> dict:
    """
    Returns today's study sessions adapted to current mood.
    If today was missed, reschedules automatically.
    """
    plan = _load_plan()
    if not plan:
        return {"error": "No study plan found. Create one first."}

    today    = datetime.now().date().strftime("%Y-%m-%d")
    intensity = MOOD_INTENSITY.get(mood, MOOD_INTENSITY["focused"])

    # Auto-reschedule missed days
    plan = _reschedule_missed(plan)

    day = plan["schedule"].get(today)
    if not day:
        return {"error": f"No sessions scheduled for today ({today})."}

    # Adapt session count and duration to mood
    sessions = day["sessions"][:intensity["topic_count"]]
    for s in sessions:
        s["duration_min"] = min(s["duration_min"], intensity["duration_min"])

    day["mood"]         = mood
    day["break_every"]  = BREAK_FREQUENCY.get(mood, 25)
    day["adapted_sessions"] = sessions
    day["style_tip"]    = plan.get("learning_style", "")

    _save_plan(plan)
    return day


def update_topic_score(topic: str, score: int) -> str:
    """
    Called after a quiz. Updates weak/strong topic status.
    Score 0-100. Below 60 = weak, above 80 = strong.
    """
    plan = _load_plan()
    if not plan:
        return "No plan found."

    if score < 60 and topic not in plan["weak_topics"]:
        plan["weak_topics"].append(topic)
        msg = f"📌 {topic} marked as weak — more time allocated."
    elif score >= 80 and topic in plan["weak_topics"]:
        plan["weak_topics"].remove(topic)
        msg = f"✅ {topic} removed from weak topics — you've mastered it!"
    else:
        msg = f"📊 {topic} score recorded: {score}%"

    # Update score in schedule
    today = datetime.now().date().strftime("%Y-%m-%d")
    if today in plan["schedule"]:
        for s in plan["schedule"][today]["sessions"]:
            if s["topic"] == topic:
                s["score"]     = score
                s["completed"] = True

    _save_plan(plan)
    return msg


def mark_day_complete() -> str:
    plan  = _load_plan()
    if not plan:
        return "No plan found."
    today = datetime.now().date().strftime("%Y-%m-%d")
    if today in plan["schedule"]:
        plan["schedule"][today]["completed"] = True
        _save_plan(plan)
        return "✅ Today marked complete! Great work."
    return "Today not found in plan."


def get_plan_summary() -> str:
    """Returns a readable summary of the full plan."""
    plan = _load_plan()
    if not plan:
        return "No study plan found. Go to the Plan tab to create one."

    today     = datetime.now().date().strftime("%Y-%m-%d")
    completed = sum(
        1 for d in plan["schedule"].values() if d.get("completed")
    )
    total     = len(plan["schedule"])
    weak      = plan.get("weak_topics", [])
    days_left = max(
        (datetime.strptime(plan["exam_date"], "%Y-%m-%d").date()
         - datetime.now().date()).days, 0
    )

    lines = [
        f"📚 Subject     : {plan['subject']}",
        f"📅 Exam date   : {plan['exam_date']} ({days_left} days left)",
        f"⏱  Daily hours : {plan['daily_hours']}h",
        f"🕐 Study time  : {plan['preferred_time']}",
        f"📖 Style       : {plan['learning_style']}",
        f"✅ Progress    : {completed}/{total} days done",
        f"⚠️  Weak topics : {', '.join(weak) if weak else 'None — great job!'}",
        "",
        "── Today's topics ──────────────────────────────",
    ]

    today_plan = plan["schedule"].get(today, {})
    sessions   = today_plan.get("sessions", [])
    if sessions:
        for s in sessions:
            status = "✅" if s.get("completed") else "⏳"
            weak_tag = " ⚠️ weak" if s.get("is_weak") else ""
            score_tag = f" | score: {s['score']}%" if s.get("score") is not None else ""
            lines.append(f"  {status} {s['topic']} ({s['duration_min']}min){weak_tag}{score_tag}")
    else:
        lines.append("  No sessions today.")

    return "\n".join(lines)


# ── Reschedule missed days ────────────────────────────────────
def _reschedule_missed(plan: dict) -> dict:
    today = datetime.now().date()
    for date_str, day in plan["schedule"].items():
        day_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        if day_date < today and not day.get("completed") and not day.get("rescheduled"):
            # Move uncompleted sessions to tomorrow
            tomorrow = (today + timedelta(days=1)).strftime("%Y-%m-%d")
            if tomorrow in plan["schedule"]:
                missed = [s for s in day["sessions"] if not s.get("completed")]
                plan["schedule"][tomorrow]["sessions"].extend(missed)
                plan["schedule"][tomorrow]["rescheduled"] = True
            day["rescheduled"] = True
    return plan


# ── Persistence ───────────────────────────────────────────────
def _save_plan(plan: dict):
    with open(PLANNER_FILE, "w") as f:
        json.dump(plan, f, indent=2)

def _load_plan() -> dict | None:
    if not os.path.exists(PLANNER_FILE):
        return None
    try:
        with open(PLANNER_FILE) as f:
            return json.load(f)
    except Exception:
        return None


# ── Test ─────────────────────────────────────────────────────
if __name__ == "__main__":
    plan = create_study_plan(
        subject        = "Physics",
        topics         = ["Newton's Laws", "Thermodynamics",
                          "Optics", "Electromagnetism", "Waves"],
        weak_topics    = ["Newton's Laws", "Electromagnetism"],
        exam_date      = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),
        daily_hours    = 2.0,
        preferred_time = "evening",
        learning_style = "practice problems",
    )
    print(f"✓ Plan created: {len(plan['schedule'])} days")
    print()

    for mood in ["frustrated", "focused", "happy"]:
        day = get_todays_plan(mood)
        print(f"Mood: {mood}")
        for s in day.get("adapted_sessions", []):
            print(f"  → {s['topic']} ({s['duration_min']}min)")
        print(f"  Break every: {day.get('break_every')}min")
        print()

    print(get_plan_summary())
