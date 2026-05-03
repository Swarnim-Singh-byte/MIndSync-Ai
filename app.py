# ============================================================
# MINDSYNC AI — GRADIO 6.13 FINAL (no js= tricks)
# JS writes directly into hidden textboxes every 500ms
# Python reads them as normal inputs — bulletproof
# Run: python3 app.py
# ============================================================

import json
import os
from datetime import datetime

from core.study_planner import (
    create_study_plan, get_todays_plan,
    update_topic_score, get_plan_summary, mark_day_complete
)
from core.learning_strategy import get_learning_strategy, get_dynamic_session_time
import gradio as gr
from core.face_mood import detect_face_mood
from core.mood_engine import get_final_mood
from core.explainer import explain_topic, generate_quiz
from core.break_system import suggest_break, get_student_stats, save_session
from core.transcriber import transcribe_audio
ALL_INTERESTS = [
    "Naruto", "Attack on Titan", "Dragon Ball Z", "One Piece",
    "Harry Potter", "Marvel", "DC Comics", "Minecraft",
    "Cricket", "Football", "Bollywood", "Money Heist",
    "Friends", "Stranger Things", "Pokemon", "Among Us",
]

MOOD_THEMES = {
    "happy":      {"bg": "#E8F5E9", "accent": "#43A047", "glow": "#A5D6A7", "text": "#1B5E20"},
    "sad":        {"bg": "#FFF9C4", "accent": "#F9A825", "glow": "#FFE082", "text": "#F57F17"},
    "frustrated": {"bg": "#FFF3E0", "accent": "#FB8C00", "glow": "#FFCC80", "text": "#E65100"},
    "anxious":    {"bg": "#F3E5F5", "accent": "#8E24AA", "glow": "#CE93D8", "text": "#4A148C"},
    "focused":    {"bg": "#E3F2FD", "accent": "#1E88E5", "glow": "#90CAF9", "text": "#0D47A1"},
}

FEEDBACK_FILE = "data/feedback.json"

# ─────────────────────────────────────────────────────────────
# BACKEND FUNCTIONS
# ─────────────────────────────────────────────────────────────

def load_feedback_data():
    if not os.path.exists(FEEDBACK_FILE):
        return []
    try:
        with open(FEEDBACK_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def save_feedback(rating, student_name, topic, mood):
    """Save thumbs up/down feedback and return a confirmation message."""
    if not topic or not topic.strip():
        return gr.update(value="⚠️ Start a session first before giving feedback.", visible=True)

    record = {
        "student":   (student_name or "unknown").strip(),
        "topic":     topic.strip(),
        "mood":      mood or "focused",
        "rating":    rating,          # 1 = good, 0 = bad
        "timestamp": datetime.now().isoformat(),
    }

    os.makedirs("data", exist_ok=True)
    data = load_feedback_data()
    data.append(record)
    try:
        with open(FEEDBACK_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        return gr.update(value=f"⚠️ Could not save feedback: {e}", visible=True)

    if rating == 1:
        return gr.update(value="✅ Great! I'll keep this style for you.", visible=True)
    else:
        return gr.update(value="📝 Noted! I'll simplify and use more analogies next time.", visible=True)


def get_feedback_tone_hint(student_name, mood):
    """
    Returns a tone hint string for explain_topic based on past feedback.
    If the student rated 'too hard' more than 50% of the time in this mood,
    instruct the explainer to simplify.
    """
    data = load_feedback_data()
    name = (student_name or "").strip().lower()
    relevant = [
        r for r in data
        if r.get("student", "").lower() == name and r.get("mood") == mood
    ]
    if not relevant:
        return ""
    avg = sum(r["rating"] for r in relevant) / len(relevant)
    if avg < 0.5:
        return "Use very simple language, short sentences, and relatable analogies. Avoid jargon."
    return ""


def auto_detect_face_emotion(face_frame):
    if face_frame is None:
        return ""
    try:
        face_result = detect_face_mood(face_frame)
        emotion = face_result['emotion']
        confidence = face_result['confidence']
        return f"{emotion} (detected from face - {confidence:.0f}% confident)"
    except Exception as e:
        return f"Could not detect emotion: {str(e)}"


def stream_face_emotion(face_frame):
    if face_frame is None:
        return "🎥 Waiting for webcam frame...", "", "0"
    try:
        face_result = detect_face_mood(face_frame)
        emotion    = face_result["emotion"]
        confidence = float(face_result["confidence"])
        action     = face_result["action"]
        status     = f"🎥 Live emotion: {emotion} ({confidence:.1f}%) -> {action}"
        return status, emotion, f"{confidence:.1f}"
    except Exception:
        return "🎥 Live emotion: detecting...", "", "0"


def run_study_session(student_name, feeling_text, topic, interests,
                      face_frame, wpm_str, bsr_str, pause_str,
                      live_face_emotion, live_face_conf):
    if not topic.strip():
        return "⚠️ Please enter a topic.", "", "—", "", ""

    try:    wpm = float(wpm_str)
    except: wpm = 50.0
    try:    bsr = float(bsr_str)
    except: bsr = 0.1
    try:    avg_pause = float(pause_str)
    except: avg_pause = 300.0

    if wpm <= 0: wpm = 50.0
    if bsr <= 0: bsr = 0.1

    face_msg = "🎥 Live face emotion not available yet."
    latest_face_emotion = (live_face_emotion or "").strip().lower()
    try:
        latest_face_conf = float(live_face_conf)
    except Exception:
        latest_face_conf = 0.0

    if latest_face_emotion:
        face_msg = f"🎥 Live emotion: {latest_face_emotion} ({latest_face_conf:.1f}%)"
    elif face_frame is not None:
        try:
            face_result = detect_face_mood(face_frame)
            face_msg = (
                f"🎥 Face emotion: {face_result['emotion']} "
                f"({face_result['confidence']}%) -> {face_result['action']}"
            )
        except Exception as e:
            face_msg = f"🎥 Face analysis failed: {e}"

    mood_text = (feeling_text or "").strip()
    if latest_face_emotion:
        mood_text = f"{mood_text} Live face emotion: {latest_face_emotion}.".strip()

    result     = get_final_mood(text=mood_text, wpm=wpm,
                                backspace_rate=bsr, avg_pause_ms=avg_pause,
                                frame=face_frame)
    mood       = result["mood"]
    tone       = result["tone"]
    emoji      = result["emoji"]
    confidence = result["confidence"]

    # ── Apply feedback-based tone hint ──────────────────────
    feedback_hint = get_feedback_tone_hint(student_name, mood)
    if feedback_hint:
        tone = feedback_hint

    session_minutes = get_dynamic_session_time(mood, wpm)

    explanation = explain_topic(
        topic     = topic,
        mood      = mood,
        tone      = tone,
        interests = interests if interests else ["general"],
        wpm       = wpm,
        bsr       = bsr,
    )

    break_hint = suggest_break(session_minutes, mood)
    break_msg  = "✅ No break needed."
    if break_hint:
        break_msg = f"⏸️ {break_hint['label']} — {break_hint['tip']}"
    break_msg = f"{break_msg}\n{face_msg}"

    if student_name:
        save_session(student_name, mood, topic, session_minutes, quiz_score=0)

    mood_display = f"{emoji} {mood.upper()} — {confidence*100:.0f}% confidence"

    t = MOOD_THEMES.get(mood, MOOD_THEMES["focused"])
    color_js = f"""<script>
(function() {{
    var accent="{t['accent']}",bg="{t['bg']}",glow="{t['glow']}",text="{t['text']}";
    document.body.style.transition = "background 1.2s ease";
    document.body.style.background = bg;
    var banner = document.getElementById("mood-banner");
    if (banner) {{ banner.style.background = accent; banner.style.boxShadow = "0 6px 32px "+glow; }}
    var bar = document.getElementById("tracker-bar");
    if (bar) bar.style.background = accent;
    document.querySelectorAll(".tracker-box").forEach(function(b) {{
        b.style.borderTop = "3px solid " + accent;
    }});
    var pill = document.getElementById("mood-pill");
    if (pill) {{ pill.style.background = bg; pill.style.color = text; pill.style.border = "2px solid "+accent; }}
}})();
</script>"""

    return mood_display, explanation, break_msg, mood, color_js


def generate_quiz_ui(topic, mood):
    if not topic.strip():
        return "Please enter a topic in the Study tab first."
    mood = mood or "focused"
    quiz = generate_quiz(topic, mood, 1)
    if not quiz:
        return "No quiz available."
    q = quiz[0]
    return f"❓ {q['question']}\n\nOptions:\n" + "\n".join(
        f"  {'ABCD'[i]}) {opt}" for i, opt in enumerate(q['options'])
    )


def load_dashboard(student_name):
    if not student_name:
        return "Please enter your name."
    stats      = get_student_stats(student_name)
    badge      = stats["badge"]
    badge_text = f"{badge['emoji']} {badge['name']}" if badge else "🔒 None yet"

    # ── Feedback summary ─────────────────────────────────────
    data = load_feedback_data()
    name = student_name.strip().lower()
    my_fb = [r for r in data if r.get("student", "").lower() == name]
    if my_fb:
        avg = sum(r["rating"] for r in my_fb) / len(my_fb)
        fb_line = f"👍 Feedback score : {avg*100:.0f}%  ({len(my_fb)} ratings)"
    else:
        fb_line = "👍 Feedback score : No feedback yet"

    return (
        f"📚 Sessions   : {stats['sessions']}\n"
        f"⭐ Total XP   : {stats['total_xp']}\n"
        f"📊 Avg score  : {stats['avg_score']}\n"
        f"🏅 Badge      : {badge_text}\n"
        f"{fb_line}"
    )


def create_plan_ui(subject, topics_str, weak_str, exam_date,
                   daily_hours, preferred_time, learning_style):
    if not subject.strip():
        return "⚠️ Enter a subject name."
    if not topics_str.strip():
        return "⚠️ Enter at least one topic."
    topics      = [t.strip() for t in topics_str.split(",") if t.strip()]
    weak_topics = [t.strip() for t in weak_str.split(",")   if t.strip()]
    plan = create_study_plan(
        subject        = subject,
        topics         = topics,
        weak_topics    = weak_topics,
        exam_date      = exam_date,
        daily_hours    = float(daily_hours),
        preferred_time = preferred_time,
        learning_style = learning_style,
    )
    days = len(plan["schedule"])
    return (f"✅ Plan created! {days} days until exam.\n"
            f"Weak topics getting extra time: "
            f"{', '.join(weak_topics) if weak_topics else 'none'}\n\n"
            + get_plan_summary())


def todays_session_ui(mood):
    day = get_todays_plan(mood or "focused")
    if "error" in day:
        return day["error"]
    lines = [
        f"📅 Today's plan (mood: {mood})",
        f"⏰ Break every {day['break_every']} minutes",
        "",
    ]
    for s in day.get("adapted_sessions", []):
        tag = " ⚠️ weak" if s.get("is_weak") else ""
        lines.append(f"• {s['topic']} — {s['duration_min']} min{tag}")
    if day.get("style_tip"):
        lines.append(f"\n💡 {day['style_tip']}")
    return "\n".join(lines)


def record_score_ui(topic, score_str):
    try:
        score = int(score_str)
    except ValueError:
        return "⚠️ Enter a number between 0 and 100."
    return update_topic_score(topic, score)


# ─────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');
* { font-family: 'Nunito', sans-serif !important; }
body { transition: background 1.2s ease; }
.gradio-container { max-width: 880px !important; margin: auto !important; padding: 0 1rem !important; }
#mood-banner {
    background: #1E88E5; border-radius: 18px; padding: 1.8rem 2.2rem;
    margin-bottom: 1.4rem; color: white; box-shadow: 0 6px 32px #90CAF9;
    transition: background 0.9s ease, box-shadow 0.9s ease;
}
#mood-banner h1 { font-size:2rem !important; font-weight:900 !important;
    margin:0 0 .3rem !important; color:white !important; }
#mood-banner p { margin:0 !important; opacity:.88; font-size:1rem; }
#mood-pill {
    display:inline-block; padding:6px 18px; border-radius:20px;
    font-weight:700; font-size:15px; background:#E3F2FD; color:#0D47A1;
    border:2px solid #1E88E5; transition:all 0.7s ease; margin-top:4px;
}
.tracker-box {
    background:#F8F8F8; border-radius:12px; padding:12px 8px; text-align:center;
    border-top:3px solid #1E88E5; transition:border-color 0.8s ease;
}
#tracker-bar {
    height:6px; border-radius:4px; background:#1E88E5; width:0%;
    transition:width 0.5s ease, background 0.8s ease; margin:6px 0 16px;
}
button.lg {
    background:linear-gradient(135deg,#1E88E5,#42A5F5) !important;
    color:white !important; border:none !important; border-radius:14px !important;
    font-size:16px !important; font-weight:800 !important; width:100% !important;
    padding:.9rem !important; box-shadow:0 4px 18px #90CAF9 !important;
    transition:transform 0.15s, box-shadow 0.3s !important;
}
button.lg:hover { transform:translateY(-2px) !important; }
input[type=text], textarea {
    border-radius:11px !important; border:1.5px solid #E0E0E0 !important;
}
input[type=text]:focus, textarea:focus {
    border-color:#1E88E5 !important; box-shadow:0 0 0 3px #BBDEFB !important;
}
label { font-weight:700 !important; font-size:14px !important; }
.feedback-row { display:flex; gap:10px; margin:8px 0; }
.feedback-row button {
    flex:1; padding:10px !important; border-radius:12px !important;
    font-size:15px !important; font-weight:700 !important;
}
"""

# ─────────────────────────────────────────────────────────────
# GLOBAL JS
# ─────────────────────────────────────────────────────────────
GLOBAL_JS = """<script>
window._ms = { start: Date.now(), keys: 0, bs: 0, pauses: [], last: Date.now() };

document.addEventListener("keydown", function(e) {
    var now = Date.now(), gap = now - window._ms.last;
    if (gap > 100 && gap < 8000) window._ms.pauses.push(gap);
    window._ms.last = now;
    window._ms.keys++;
    if (e.key === "Backspace") window._ms.bs++;
});

function _calcWpm() {
    var dur = (Date.now() - window._ms.start) / 1000 || 1;
    return (window._ms.keys / 5) / (dur / 60);
}
function _calcBsr() {
    return window._ms.keys > 0 ? window._ms.bs / window._ms.keys : 0;
}
function _moodHint(wpm, bsr) {
    if (wpm === 0)               return "— type more";
    if (bsr > 0.25 && wpm < 35)  return "😤 Frustrated";
    if (wpm < 20)                return "😔 Sad";
    if (wpm < 25 && bsr > 0.15)  return "😰 Anxious";
    if (wpm > 55 && bsr < 0.08)  return "🎯 Focused";
    if (wpm > 65)                return "😄 Happy";
    return "🎯 Focused";
}

function _writeToGradioTextbox(elemId, value) {
    var wrapper = document.getElementById(elemId);
    if (!wrapper) return false;
    var input = wrapper.querySelector("input, textarea");
    if (!input) return false;
    var nativeInputValueSetter = Object.getOwnPropertyDescriptor(
        window.HTMLInputElement.prototype, 'value'
    ) || Object.getOwnPropertyDescriptor(
        window.HTMLTextAreaElement.prototype, 'value'
    );
    if (nativeInputValueSetter && nativeInputValueSetter.set) {
        nativeInputValueSetter.set.call(input, String(value));
    } else {
        input.value = String(value);
    }
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
    return true;
}

(function() {
    var displayReady = false;
    var displayPoll = setInterval(function() {
        var w = document.getElementById("live-wpm");
        var b = document.getElementById("live-bs");
        var m = document.getElementById("live-mood");
        if (!w || !b || !m || displayReady) return;
        displayReady = true;
        clearInterval(displayPoll);
        setInterval(function() {
            var wpm = Math.round(_calcWpm());
            var bsr = _calcBsr();
            w.textContent = wpm;
            b.textContent = Math.round(bsr * 100) + "%";
            m.textContent = _moodHint(wpm, bsr);
            var k = document.getElementById("live-keys");
            if (k) k.textContent = window._ms.keys + " keys";
            var bar = document.getElementById("tracker-bar");
            if (bar) bar.style.width = Math.min(wpm, 100) + "%";
            _writeToGradioTextbox("wpm-hidden", wpm.toFixed(2));
            _writeToGradioTextbox("bsr-hidden", bsr.toFixed(4));
            _writeToGradioTextbox("pause-hidden",
                window._ms.pauses.length
                ? Math.round(window._ms.pauses.reduce(function(a,b){return a+b;},0)
                             / window._ms.pauses.length)
                : 300
            );
        }, 500);
    }, 300);
})();

(function() {
    var KT = { start:Date.now(), keys:0, bs:0, pauses:[], last:Date.now() };
    var ready = false;
    var MOODS = {
        idle:       {icon:"—", name:"Start typing...",   desc:"Need 10+ keys",       bg:"#E3F2FD",tc:"#0D47A1",sc:"#1565C0",bc:"#1E88E5",conf:0},
        sad:        {icon:"😔",name:"Sad",                desc:"Slow + long pauses",  bg:"#FFF9C4",tc:"#F57F17",sc:"#F9A825",bc:"#FFD54F",conf:.70},
        frustrated: {icon:"😤",name:"Frustrated",         desc:"High backspaces",     bg:"#FFF3E0",tc:"#E65100",sc:"#FB8C00",bc:"#FFCC80",conf:.72},
        anxious:    {icon:"😰",name:"Anxious",            desc:"Slow + editing",      bg:"#F3E5F5",tc:"#4A148C",sc:"#8E24AA",bc:"#CE93D8",conf:.65},
        focused:    {icon:"🎯",name:"Focused",             desc:"Clean steady typing", bg:"#E3F2FD",tc:"#0D47A1",sc:"#1E88E5",bc:"#90CAF9",conf:.75},
        happy:      {icon:"😄",name:"Happy",              desc:"Fast + confident",    bg:"#E8F5E9",tc:"#1B5E20",sc:"#43A047",bc:"#A5D6A7",conf:.68}
    };
    function g(id) { return document.getElementById(id); }
    function badge(pass, val) {
        return "<span style='color:"+(pass?"#43A047":"#aaa")+";font-weight:700'>"+val+(pass?" ✓":"")+"</span>";
    }
    function getMood(wpm, bsr, avgP) {
        if (KT.keys < 10)        return "idle";
        if (wpm<20 && avgP>1500) return "sad";
        if (bsr>0.25 && wpm<35)  return "frustrated";
        if (wpm<25 && bsr>0.15)  return "anxious";
        if (wpm>55 && bsr<0.08)  return "focused";
        if (wpm>65)              return "happy";
        return "focused";
    }
    function tick() {
        var e=(Date.now()-KT.start)/1000||1;
        var wpm=Math.round((KT.keys/5)/(e/60));
        var bsr=KT.keys>0?KT.bs/KT.keys:0;
        var bp=Math.round(bsr*100);
        var avgP=KT.pauses.length
            ?Math.round(KT.pauses.reduce(function(a,b){return a+b;},0)/KT.pauses.length):0;
        if(g("kt-wpm"))   g("kt-wpm").textContent=wpm;
        if(g("kt-bs"))    g("kt-bs").textContent=bp+"%";
        if(g("kt-pause")) g("kt-pause").textContent=KT.pauses.length?avgP:"—";
        if(g("kt-total")) g("kt-total").textContent=KT.keys;
        var md=getMood(wpm,bsr,avgP), m=MOODS[md];
        if(g("kt-mood-box")) g("kt-mood-box").style.background=m.bg;
        if(g("kt-icon"))     g("kt-icon").textContent=m.icon;
        if(g("kt-name")){g("kt-name").textContent=m.name; g("kt-name").style.color=m.tc;}
        if(g("kt-desc")){g("kt-desc").textContent=m.desc; g("kt-desc").style.color=m.sc;}
        if(g("kt-cpct")){g("kt-cpct").textContent=md==="idle"?"—":Math.round(m.conf*100)+"%"; g("kt-cpct").style.color=m.tc;}
        if(g("kt-cbar")){g("kt-cbar").style.width=Math.round(m.conf*100)+"%"; g("kt-cbar").style.background=m.bc;}
        if(g("kr1")) g("kr1").innerHTML=badge(wpm<20&&avgP>1500, wpm+"wpm/"+avgP+"ms");
        if(g("kr2")) g("kr2").innerHTML=badge(bsr>.25&&wpm<35,   bp+"%/"+wpm+"wpm");
        if(g("kr3")) g("kr3").innerHTML=badge(wpm<25&&bsr>.15,   wpm+"wpm/"+bp+"%");
        if(g("kr4")) g("kr4").innerHTML=badge(wpm>55&&bsr<.08,   wpm+"wpm/"+bp+"%");
        if(g("kr5")) g("kr5").innerHTML=badge(wpm>65,            wpm+"wpm");
    }
    var poll=setInterval(function(){
        var wrapper=document.getElementById("kt-textarea");
        if(!wrapper||!g("kt-wpm")||ready) return;
        var ta = wrapper.querySelector("textarea") || wrapper.querySelector("input");
        if(!ta) return;
        ready=true; clearInterval(poll);
        ta.addEventListener("keydown",function(e){
            var now=Date.now(),gap=now-KT.last;
            if(gap>100&&gap<8000) KT.pauses.push(gap);
            KT.last=now; KT.keys++;
            if(e.key==="Backspace") KT.bs++;
        });
        setInterval(tick,400);
    },300);
})();
</script>"""

# ─────────────────────────────────────────────────────────────
# UI — all tabs properly nested inside gr.Blocks
# ─────────────────────────────────────────────────────────────
with gr.Blocks(title="MindSync AI", css=CSS) as app:

    mood_state  = gr.State("")
    topic_state = gr.State("")   # remembers last topic for feedback buttons

    gr.HTML("""
<div id="mood-banner">
  <h1>🧠 MindSync AI</h1>
  <p>Personalized AI Tutor — colours adapt to your mood</p>
</div>
""")
    gr.HTML(GLOBAL_JS)

    # ── TAB 1: STUDY ──────────────────────────────────────────
    with gr.Tab("📚 Study"):

        student_name = gr.Textbox(label="Your Name", placeholder="e.g. Swarn")
        with gr.Row():
            feeling = gr.Textbox(
                label="How are you feeling right now?",
                placeholder="e.g. exhausted and confused...",
                scale=2
            )
            feeling_audio = gr.Audio(
                sources=["microphone"], 
                type="filepath", 
                label="🎤 Or speak how you feel", 
                scale=1
            )
        face_frame = gr.Image(
            sources=["webcam"],
            type="numpy",
            label="Live Face Feed (webcam)",
            streaming=True,
        )
        face_live_out = gr.Textbox(
            label="Realtime Face Emotion",
            value="🎥 Start webcam to detect emotion continuously",
            interactive=False,
        )
        with gr.Row():
            topic = gr.Textbox(
                label="What do you want to learn?",
                placeholder="e.g. Python lists, Photosynthesis...",
                scale=2
            )
            topic_audio = gr.Audio(
                sources=["microphone"], 
                type="filepath", 
                label="🎤 Or speak the topic", 
                scale=1
            )
        interests = gr.CheckboxGroup(choices=ALL_INTERESTS, label="Your Interests")

        gr.HTML("""
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:14px 0 4px;">
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;letter-spacing:.06em;font-weight:700;">WPM</div>
    <div id="live-wpm" style="font-size:28px;font-weight:900;color:#111;line-height:1.1;">0</div>
    <div style="font-size:10px;color:#bbb;">words / min</div>
  </div>
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;letter-spacing:.06em;font-weight:700;">Backspace</div>
    <div id="live-bs" style="font-size:28px;font-weight:900;color:#111;line-height:1.1;">0%</div>
    <div style="font-size:10px;color:#bbb;">of keystrokes</div>
  </div>
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;letter-spacing:.06em;font-weight:700;">Mood hint</div>
    <div id="live-mood" style="font-size:16px;font-weight:900;color:#111;line-height:1.2;">—</div>
    <div id="live-keys" style="font-size:10px;color:#bbb;">0 keys</div>
  </div>
</div>
<div id="tracker-bar"></div>
""")

        wpm_hidden          = gr.Textbox(value="0",   visible=False, elem_id="wpm-hidden")
        bsr_hidden          = gr.Textbox(value="0",   visible=False, elem_id="bsr-hidden")
        pause_hidden        = gr.Textbox(value="300", visible=False, elem_id="pause-hidden")
        face_emotion_hidden = gr.Textbox(value="",    visible=False, elem_id="face-emotion-hidden")
        face_conf_hidden    = gr.Textbox(value="0",   visible=False, elem_id="face-conf-hidden")
        mood_js_out         = gr.HTML(value="")

        run_btn = gr.Button("🚀 Start Learning", variant="primary")

        gr.HTML('<div style="margin-top:8px;"><span id="mood-pill">Mood will appear here</span></div>')

        mood_out        = gr.Textbox(label="Detected Mood", interactive=False)
        explanation_out = gr.Markdown(label="Explanation")

        # ── Feedback buttons ──────────────────────────────────
        gr.HTML('<div style="margin:10px 0 4px;font-size:13px;font-weight:700;color:#555;">Was this explanation helpful?</div>')
        with gr.Row(elem_classes="feedback-row"):
            feedback_good = gr.Button("👍 This helped!", variant="secondary")
            feedback_bad  = gr.Button("👎 Too hard / not helpful", variant="secondary")
        feedback_out = gr.Textbox(
            interactive=False, label="", visible=False,
            elem_id="feedback-out"
        )

        break_out = gr.Textbox(label="Break Suggestion", interactive=False)

        # ── Streaming face emotion ────────────────────────────
        face_frame.stream(
            fn=stream_face_emotion,
            inputs=[face_frame],
            outputs=[face_live_out, face_emotion_hidden, face_conf_hidden],
            stream_every=1.5,
            show_progress="hidden",
            queue=False,
        )

        # ── Run session: also stores topic in topic_state ─────
        def run_and_store(student_name, feeling_text, topic_val, interests,
                          face_frame, wpm_str, bsr_str, pause_str,
                          live_face_emotion, live_face_conf):
            results = run_study_session(
                student_name, feeling_text, topic_val, interests,
                face_frame, wpm_str, bsr_str, pause_str,
                live_face_emotion, live_face_conf,
            )
            # results = (mood_display, explanation, break_msg, mood, color_js)
            # Return results + topic_val for topic_state
            return results + (topic_val,)

        feeling_audio.stop_recording(
            fn=transcribe_audio,
            inputs=[feeling_audio],
            outputs=[feeling]
        )
        
        topic_audio.stop_recording(
            fn=transcribe_audio,
            inputs=[topic_audio],
            outputs=[topic]
        )

        run_btn.click(
            fn=run_and_store,
            inputs=[
                student_name, feeling, topic, interests,
                face_frame, wpm_hidden, bsr_hidden, pause_hidden,
                face_emotion_hidden, face_conf_hidden,
            ],
            outputs=[mood_out, explanation_out, break_out, mood_state, mood_js_out, topic_state],
        )

        # ── Feedback button handlers ──────────────────────────
        feedback_good.click(
            fn=lambda sn, tp, md: save_feedback(1, sn, tp, md),
            inputs=[student_name, topic_state, mood_state],
            outputs=[feedback_out],
        )
        feedback_bad.click(
            fn=lambda sn, tp, md: save_feedback(0, sn, tp, md),
            inputs=[student_name, topic_state, mood_state],
            outputs=[feedback_out],
        )

    # ── TAB 2: STUDY PLAN ─────────────────────────────────────
    with gr.Tab("📅 Study Plan"):

        gr.Markdown("### Build your personalized study plan")

        with gr.Row():
            with gr.Column():
                plan_subject = gr.Textbox(
                    label="Subject", placeholder="e.g. Physics")
                plan_topics  = gr.Textbox(
                    label="All topics (comma separated)",
                    placeholder="Newton's Laws, Thermodynamics, Optics...")
                plan_weak    = gr.Textbox(
                    label="Weak topics (comma separated)",
                    placeholder="Newton's Laws, Optics...")
                plan_exam    = gr.Textbox(
                    label="Exam date (YYYY-MM-DD)",
                    placeholder="2026-05-15")
                plan_hours   = gr.Slider(
                    0.5, 8.0, value=2.0, step=0.5,
                    label="Daily study hours")
                plan_time    = gr.Dropdown(
                    choices=["morning", "afternoon", "evening", "night"],
                    value="evening", label="Preferred study time")
                plan_style   = gr.Dropdown(
                    choices=["videos", "reading", "practice problems"],
                    value="practice problems", label="Learning style")
                plan_btn     = gr.Button("🗓️ Create My Plan", variant="primary")

            with gr.Column():
                plan_out = gr.Textbox(
                    label="Your Study Plan",
                    interactive=False, lines=18)

        gr.Markdown("---")
        gr.Markdown("### Today's adaptive session")

        today_mood = gr.Dropdown(
            choices=["happy", "sad", "frustrated", "anxious", "focused"],
            value="focused", label="Your mood right now")
        today_btn  = gr.Button("📖 Show Today's Sessions", variant="primary")
        today_out  = gr.Textbox(
            label="Today's Plan", interactive=False, lines=8)

        gr.Markdown("---")
        gr.Markdown("### Record quiz score")

        with gr.Row():
            score_topic = gr.Textbox(
                label="Topic", placeholder="e.g. Newton's Laws")
            score_val   = gr.Textbox(
                label="Score (0-100)", placeholder="e.g. 75")

        score_btn    = gr.Button("💾 Save Score", variant="primary")
        score_out    = gr.Textbox(label="Result", interactive=False)
        complete_btn = gr.Button("✅ Mark Today Complete")
        complete_out = gr.Textbox(label="", interactive=False)

        plan_btn.click(
            fn=create_plan_ui,
            inputs=[plan_subject, plan_topics, plan_weak,
                    plan_exam, plan_hours, plan_time, plan_style],
            outputs=[plan_out],
        )
        today_btn.click(
            fn=todays_session_ui,
            inputs=[today_mood],
            outputs=[today_out],
        )
        score_btn.click(
            fn=record_score_ui,
            inputs=[score_topic, score_val],
            outputs=[score_out],
        )
        complete_btn.click(
            fn=mark_day_complete,
            inputs=[],
            outputs=[complete_out],
        )

    # ── TAB 3: QUIZ ───────────────────────────────────────────
    with gr.Tab("🧠 Quiz"):

        gr.Markdown("Quiz adapts to your last detected mood from the Study tab.")
        quiz_topic = gr.Textbox(label="Topic", placeholder="e.g. Python lists")
        quiz_btn   = gr.Button("🎯 Generate Quiz", variant="primary")
        quiz_out   = gr.Textbox(label="Quiz Question", interactive=False, lines=6)

        quiz_btn.click(
            fn=generate_quiz_ui,
            inputs=[quiz_topic, mood_state],
            outputs=[quiz_out],
        )

    # ── TAB 4: KEYSTROKE TEST ─────────────────────────────────
    with gr.Tab("⌨️ Keystroke Test"):

        gr.Markdown("Type freely — mood detected from keystrokes only, no text analysis.")

        gr.HTML("""
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:12px;">
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">WPM</div>
    <div id="kt-wpm" style="font-size:26px;font-weight:900;color:#111;">0</div>
  </div>
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">Backspace</div>
    <div id="kt-bs" style="font-size:26px;font-weight:900;color:#111;">0%</div>
  </div>
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">Avg pause</div>
    <div id="kt-pause" style="font-size:26px;font-weight:900;color:#111;">—</div>
    <div style="font-size:10px;color:#bbb;">ms</div>
  </div>
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">Keys</div>
    <div id="kt-total" style="font-size:26px;font-weight:900;color:#111;">0</div>
  </div>
</div>
<div id="kt-mood-box" style="display:flex;align-items:center;gap:14px;padding:16px 20px;
     background:#E3F2FD;border-radius:14px;margin-bottom:14px;transition:background 0.6s;">
  <div id="kt-icon" style="font-size:36px;line-height:1;">—</div>
  <div style="flex:1;">
    <div id="kt-name" style="font-size:17px;font-weight:800;color:#0D47A1;">Start typing...</div>
    <div id="kt-desc" style="font-size:12px;color:#1565C0;margin-top:3px;">Need 10+ keystrokes</div>
    <div style="height:5px;background:#BBDEFB;border-radius:3px;margin-top:10px;overflow:hidden;">
      <div id="kt-cbar" style="height:100%;width:0%;background:#1E88E5;border-radius:3px;
           transition:width .5s,background .6s;"></div>
    </div>
  </div>
  <div id="kt-cpct" style="font-size:22px;font-weight:900;color:#0D47A1;min-width:48px;text-align:right;">—</div>
</div>
<div style="font-size:12px;color:#666;font-weight:800;margin-bottom:8px;
     text-transform:uppercase;letter-spacing:.06em;">Rule breakdown</div>
<div style="border:1.5px solid #eee;border-radius:12px;overflow:hidden;margin-bottom:16px;">
  <div style="display:flex;justify-content:space-between;padding:9px 14px;
       border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">WPM &lt;20 + pause &gt;1500ms → 😔 sad</span>
    <span id="kr1" style="font-weight:700;color:#aaa;">—</span>
  </div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;
       border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">Backspace &gt;25% + WPM &lt;35 → 😤 frustrated</span>
    <span id="kr2" style="font-weight:700;color:#aaa;">—</span>
  </div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;
       border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">WPM &lt;25 + backspace &gt;15% → 😰 anxious</span>
    <span id="kr3" style="font-weight:700;color:#aaa;">—</span>
  </div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;
       border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">WPM &gt;55 + backspace &lt;8% → 🎯 focused</span>
    <span id="kr4" style="font-weight:700;color:#aaa;">—</span>
  </div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;font-size:12px;">
    <span style="color:#666;">WPM &gt;65 → 😄 happy</span>
    <span id="kr5" style="font-weight:700;color:#aaa;">—</span>
  </div>
</div>
""")

        gr.Textbox(
            elem_id="kt-textarea",
            label="Type here — watch mood update live",
            placeholder="Type anything: how you feel, random words... 10+ keys needed.",
            lines=5,
        )

    # ── TAB 5: DASHBOARD ──────────────────────────────────────
    with gr.Tab("📊 Dashboard"):

        dash_name = gr.Textbox(label="Your Name", placeholder="e.g. Swarn")
        dash_btn  = gr.Button("📈 Load My Stats", variant="primary")
        dash_out  = gr.Textbox(label="Your Progress", interactive=False, lines=8)

        dash_btn.click(
            fn=load_dashboard,
            inputs=[dash_name],
            outputs=[dash_out],
        )


if __name__ == "__main__":
    print("🚀 Starting MindSync AI...")
    app.launch()
