# ============================================================
# MINDSYNC AI — GRADIO 6.13 FINAL (no js= tricks)
# JS writes directly into hidden textboxes every 500ms
# Python reads them as normal inputs — bulletproof
# Run: python3 app.py
# ============================================================

import gradio as gr
import speech_recognition as sr
from mood_engine import get_final_mood
from explainer import explain_topic, generate_quiz
from break_system import suggest_break, get_student_stats, save_session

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

# ─────────────────────────────────────────────────────────────
# BACKEND
# ─────────────────────────────────────────────────────────────
def transcribe_audio(audio_path):
    if not audio_path:
        return ""
    
    r = sr.Recognizer()
    try:
        # Gradio with format='wav' should provide a compatible WAV file
        with sr.AudioFile(audio_path) as source:
            audio_data = r.record(source)
            text = r.recognize_google(audio_data)
            return text
    except Exception as e:
        print(f"Audio transcription error: {e}")
        return ""

def transcribe_to_textbox(audio_path, current_text):
    if not audio_path:
        return current_text
    new_text = transcribe_audio(audio_path)
    if new_text:
        if current_text:
            return f"{current_text.strip()} {new_text}"
        return new_text
    return current_text

def run_study_session(student_name, feeling_text, topic, interests, wpm_str, bsr_str):
    if not topic.strip():
        return "⚠️ Please enter a topic.", "", "—", "", ""

    try:    wpm = float(wpm_str)
    except: wpm = 50.0
    try:    bsr = float(bsr_str)
    except: bsr = 0.1
    if wpm <= 0: wpm = 50.0
    if bsr <= 0: bsr = 0.1

    result     = get_final_mood(text=feeling_text, wpm=wpm,
                                backspace_rate=bsr, avg_pause_ms=300)
    mood       = result["mood"]
    tone       = result["tone"]
    emoji      = result["emoji"]
    confidence = result["confidence"]

    explanation = explain_topic(topic=topic, mood=mood, tone=tone,
                                interests=interests if interests else ["general"])

    break_hint = suggest_break(30, mood)
    break_msg  = "✅ No break needed."
    if break_hint:
        break_msg = f"⏸️ {break_hint['label']} — {break_hint['tip']}"

    if student_name:
        save_session(student_name, mood, topic, 30, quiz_score=0)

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
    return (
        f"📚 Sessions   : {stats['sessions']}\n"
        f"⭐ Total XP   : {stats['total_xp']}\n"
        f"📊 Avg score  : {stats['avg_score']}\n"
        f"🏅 Badge      : {badge_text}"
    )


# ─────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&display=swap');

* { font-family: 'Outfit', sans-serif !important; }
body { transition: background 1.2s cubic-bezier(0.4, 0, 0.2, 1); }

.gradio-container { max-width: 900px !important; margin: auto !important; padding: 2rem 1rem !important; }

/* Main Banner with Glassmorphism */
#mood-banner {
    background: linear-gradient(135deg, rgba(30, 136, 229, 0.9), rgba(66, 165, 245, 0.95)); 
    border-radius: 24px; padding: 2.5rem 3rem;
    margin-bottom: 2rem; color: white; 
    box-shadow: 0 10px 40px rgba(30, 136, 229, 0.25), inset 0 1px 0 rgba(255,255,255,0.2);
    backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    transition: all 0.9s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative; overflow: hidden; border: 1px solid rgba(255,255,255,0.1);
}
#mood-banner::before {
    content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 60%);
    transform: rotate(30deg); pointer-events: none;
}
#mood-banner h1 { font-size: 2.8rem !important; font-weight: 800 !important; letter-spacing: -0.03em;
    margin: 0 0 .5rem !important; color: white !important; text-shadow: 0 2px 10px rgba(0,0,0,0.1); }
#mood-banner p { margin: 0 !important; opacity: .9; font-size: 1.15rem; font-weight: 400; letter-spacing: 0.01em; }

/* Glass Tracker Boxes */
.tracker-box {
    background: rgba(255, 255, 255, 0.6); border-radius: 16px; padding: 18px 12px; text-align: center;
    border-top: 4px solid #1E88E5; 
    box-shadow: 0 4px 20px rgba(0,0,0,0.03), inset 0 1px 0 rgba(255,255,255,0.8);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    border-left: 1px solid rgba(255,255,255,0.4); border-right: 1px solid rgba(255,255,255,0.4);
}
.tracker-box:hover { transform: translateY(-4px); box-shadow: 0 10px 25px rgba(0,0,0,0.06); background: rgba(255, 255, 255, 0.8); }

#tracker-bar {
    height: 8px; border-radius: 8px; background: linear-gradient(90deg, #1E88E5, #42A5F5); width: 0%;
    transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1), background 0.8s ease; margin: 12px 0 24px;
    box-shadow: 0 2px 10px rgba(30, 136, 229, 0.3);
}

/* Pill badge */
#mood-pill {
    display: inline-block; padding: 8px 26px; border-radius: 30px;
    font-weight: 700; font-size: 16px; background: rgba(227, 242, 253, 0.85); color: #0D47A1;
    border: 2px solid rgba(30, 136, 229, 0.4); backdrop-filter: blur(6px);
    box-shadow: 0 4px 15px rgba(30, 136, 229, 0.1);
    transition: all 0.7s cubic-bezier(0.4, 0, 0.2, 1); margin-top: 8px;
}

/* Beautiful Inputs */
input[type=text], textarea {
    border-radius: 14px !important; border: 1.5px solid rgba(220, 220, 220, 0.9) !important;
    background: rgba(255, 255, 255, 0.85) !important;
    padding: 14px 18px !important; font-size: 15px !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.01) !important;
}
input[type=text]:focus, textarea:focus {
    border-color: #1E88E5 !important; background: #ffffff !important;
    box-shadow: 0 0 0 4px rgba(30, 136, 229, 0.15), inset 0 2px 4px rgba(0,0,0,0.01) !important; 
    transform: translateY(-1px);
}

/* Primary Button Animation */
button.primary {
    background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%) !important;
    color: white !important; border: none !important; border-radius: 16px !important;
    font-size: 17px !important; font-weight: 700 !important; letter-spacing: 0.02em !important;
    padding: 1.1rem 2rem !important; 
    box-shadow: 0 8px 25px rgba(30, 136, 229, 0.3), inset 0 1px 0 rgba(255,255,255,0.2) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
button.primary:hover { 
    transform: translateY(-3px) scale(1.01) !important; 
    box-shadow: 0 14px 30px rgba(30, 136, 229, 0.4), inset 0 1px 0 rgba(255,255,255,0.3) !important; 
}
button.primary:active { transform: translateY(1px) !important; }

/* Subtle Typography Polish */
label { font-weight: 600 !important; font-size: 14.5px !important; color: #444 !important; margin-bottom: 6px !important; letter-spacing: 0.01em; }
.markdown-text { line-height: 1.7 !important; color: #333 !important; }
"""

# ─────────────────────────────────────────────────────────────
# GLOBAL JS
# Key insight: instead of js= on button click (unreliable in Gr6),
# JS writes WPM/BSR directly into hidden <input> elements every 500ms.
# Gradio reads those inputs normally when button is clicked.
# ─────────────────────────────────────────────────────────────
GLOBAL_JS = """<script>
// ── Keystroke counters ──────────────────────────────────────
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
    if (wpm === 0)              return "— type more";
    if (bsr > 0.25 && wpm < 35) return "😤 Frustrated";
    if (wpm < 20)               return "😔 Sad";
    if (wpm < 25 && bsr > 0.15) return "😰 Anxious";
    if (wpm > 55 && bsr < 0.08) return "🎯 Focused";
    if (wpm > 65)               return "😄 Happy";
    return "🎯 Focused";
}

// ── Write WPM/BSR into hidden Gradio textbox inputs every 500ms ──
// Gradio renders textboxes as <input> or <textarea> inside a div
// We find them by their elem_id wrapper and set the value + fire input event
// so Gradio's reactive state picks up the new value.
function _writeToGradioTextbox(elemId, value) {
    var wrapper = document.getElementById(elemId);
    if (!wrapper) return false;
    var input = wrapper.querySelector("input, textarea");
    if (!input) return false;
    // Set value using native input value setter (React/Svelte compatible)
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
    // Fire events so Gradio's Svelte store updates
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
    return true;
}

// ── Study tab: update display boxes + write to hidden inputs ─
(function() {
    var displayReady = false, inputsReady = false;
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

            // Write into hidden Gradio textboxes
            _writeToGradioTextbox("wpm-hidden", wpm.toFixed(2));
            _writeToGradioTextbox("bsr-hidden", bsr.toFixed(4));
        }, 500);
    }, 300);
})();

// ── Keystroke test tab ───────────────────────────────────────
(function() {
    var KT = { start:Date.now(), keys:0, bs:0, pauses:[], last:Date.now() };
    var ready = false;
    var MOODS = {
        idle:       {icon:"—", name:"Start typing...",  desc:"Need 10+ keys",      bg:"#E3F2FD",tc:"#0D47A1",sc:"#1565C0",bc:"#1E88E5",conf:0},
        sad:        {icon:"😔",name:"Sad",               desc:"Slow + long pauses", bg:"#FFF9C4",tc:"#F57F17",sc:"#F9A825",bc:"#FFD54F",conf:.70},
        frustrated: {icon:"😤",name:"Frustrated",        desc:"High backspaces",    bg:"#FFF3E0",tc:"#E65100",sc:"#FB8C00",bc:"#FFCC80",conf:.72},
        anxious:    {icon:"😰",name:"Anxious",           desc:"Slow + editing",     bg:"#F3E5F5",tc:"#4A148C",sc:"#8E24AA",bc:"#CE93D8",conf:.65},
        focused:    {icon:"🎯",name:"Focused",            desc:"Clean steady typing",bg:"#E3F2FD",tc:"#0D47A1",sc:"#1E88E5",bc:"#90CAF9",conf:.75},
        happy:      {icon:"😄",name:"Happy",             desc:"Fast + confident",   bg:"#E8F5E9",tc:"#1B5E20",sc:"#43A047",bc:"#A5D6A7",conf:.68}
    };
    function g(id) { return document.getElementById(id); }
    function badge(pass, val) {
        return "<span style='color:"+(pass?"#43A047":"#aaa")+";font-weight:700'>"
               +val+(pass?" ✓":"")+"</span>";
    }
    function getMood(wpm, bsr, avgP) {
        if (KT.keys < 10)         return "idle";
        if (wpm<20 && avgP>1500)  return "sad";
        if (bsr>0.25 && wpm<35)   return "frustrated";
        if (wpm<25 && bsr>0.15)   return "anxious";
        if (wpm>55 && bsr<0.08)   return "focused";
        if (wpm>65)               return "happy";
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
        if(g("kt-name")){g("kt-name").textContent=m.name;g("kt-name").style.color=m.tc;}
        if(g("kt-desc")){g("kt-desc").textContent=m.desc;g("kt-desc").style.color=m.sc;}
        if(g("kt-cpct")){g("kt-cpct").textContent=md==="idle"?"—":Math.round(m.conf*100)+"%";g("kt-cpct").style.color=m.tc;}
        if(g("kt-cbar")){g("kt-cbar").style.width=Math.round(m.conf*100)+"%";g("kt-cbar").style.background=m.bc;}
        if(g("kr1")) g("kr1").innerHTML=badge(wpm<20&&avgP>1500,wpm+"wpm/"+avgP+"ms");
        if(g("kr2")) g("kr2").innerHTML=badge(bsr>.25&&wpm<35,  bp+"%/"+wpm+"wpm");
        if(g("kr3")) g("kr3").innerHTML=badge(wpm<25&&bsr>.15,  wpm+"wpm/"+bp+"%");
        if(g("kr4")) g("kr4").innerHTML=badge(wpm>55&&bsr<.08,  wpm+"wpm/"+bp+"%");
        if(g("kr5")) g("kr5").innerHTML=badge(wpm>65,           wpm+"wpm");
    }
    var poll=setInterval(function(){
        var ta=document.getElementById("kt-textarea");
        if(!ta||!g("kt-wpm")||ready) return;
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
# UI
# ─────────────────────────────────────────────────────────────
with gr.Blocks(title="MindSync AI", css=CSS) as app:

    mood_state = gr.State("")

    gr.HTML("""
<div id="mood-banner">
  <h1>🧠 MindSync AI</h1>
  <p>Personalized AI Tutor — colours adapt to your mood</p>
</div>
""")
    gr.HTML(GLOBAL_JS)

    # ── STUDY TAB ─────────────────────────────────────────────
    with gr.Tab("📚 Study"):

        student_name = gr.Textbox(label="Your Name", placeholder="e.g. Swarn")
        
        with gr.Row():
            feeling = gr.Textbox(label="How are you feeling right now? (Type)",
                                      placeholder="e.g. exhausted and confused...", scale=2)
            voice_audio = gr.Audio(sources=["microphone"], type="filepath", format="wav", label="Or say how you feel (Voice)", scale=1)

        with gr.Row():
            topic = gr.Textbox(label="What do you want to learn? (Type)",
                               placeholder="e.g. Python lists, Photosynthesis...", scale=2)
            voice_topic = gr.Audio(sources=["microphone"], type="filepath", format="wav", label="Or say the topic (Voice)", scale=1)
        interests    = gr.CheckboxGroup(choices=ALL_INTERESTS, label="Your Interests")
        
        voice_audio.change(
            fn=transcribe_to_textbox,
            inputs=[voice_audio, feeling],
            outputs=[feeling]
        )
        voice_topic.change(
            fn=transcribe_to_textbox,
            inputs=[voice_topic, topic],
            outputs=[topic]
        )

        # Live display
        gr.HTML("""
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:14px 0 4px;">
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;letter-spacing:.06em;font-weight:700;">WPM</div>
    <div id="live-wpm"  style="font-size:28px;font-weight:900;color:#111;line-height:1.1;">0</div>
    <div style="font-size:10px;color:#bbb;">words / min</div>
  </div>
  <div class="tracker-box">
    <div style="font-size:10px;color:#999;text-transform:uppercase;letter-spacing:.06em;font-weight:700;">Backspace</div>
    <div id="live-bs"   style="font-size:28px;font-weight:900;color:#111;line-height:1.1;">0%</div>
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

        # Hidden textboxes — JS writes into these, Python reads them
        wpm_hidden = gr.Textbox(value="0", visible=False, elem_id="wpm-hidden")
        bsr_hidden = gr.Textbox(value="0", visible=False, elem_id="bsr-hidden")
        mood_js_out = gr.HTML(value="")

        run_btn = gr.Button("🚀 Start Learning", variant="primary")

        gr.HTML('<div style="margin-top:8px;"><span id="mood-pill">Mood will appear here</span></div>')

        mood_out        = gr.Textbox(label="Detected Mood", interactive=False)
        explanation_out = gr.Markdown(label="Explanation")
        break_out       = gr.Textbox(label="Break Suggestion", interactive=False)

        # Simple direct click — no js= needed
        run_btn.click(
            fn=run_study_session,
            inputs=[student_name, feeling, topic, interests,
                    wpm_hidden, bsr_hidden],
            outputs=[mood_out, explanation_out, break_out,
                     mood_state, mood_js_out]
        )

    # ── QUIZ TAB ──────────────────────────────────────────────
    with gr.Tab("🧠 Quiz"):

        gr.Markdown("Quiz adapts to your last detected mood from the Study tab.")
        quiz_topic = gr.Textbox(label="Topic", placeholder="e.g. Python lists")
        quiz_btn   = gr.Button("🎯 Generate Quiz", variant="primary")
        quiz_out   = gr.Textbox(label="Quiz Question", interactive=False, lines=6)

        quiz_btn.click(
            fn=generate_quiz_ui,
            inputs=[quiz_topic, mood_state],
            outputs=[quiz_out]
        )

    # ── KEYSTROKE TEST TAB ────────────────────────────────────
    with gr.Tab("⌨️ Keystroke Test"):

        gr.Markdown("Type freely — mood detected from keystrokes only, no text analysis.")

        gr.HTML("""
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:12px;">
  <div class="tracker-box"><div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">WPM</div>
    <div id="kt-wpm" style="font-size:26px;font-weight:900;color:#111;">0</div></div>
  <div class="tracker-box"><div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">Backspace</div>
    <div id="kt-bs" style="font-size:26px;font-weight:900;color:#111;">0%</div></div>
  <div class="tracker-box"><div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">Avg pause</div>
    <div id="kt-pause" style="font-size:26px;font-weight:900;color:#111;">—</div>
    <div style="font-size:10px;color:#bbb;">ms</div></div>
  <div class="tracker-box"><div style="font-size:10px;color:#999;text-transform:uppercase;font-weight:700;">Keys</div>
    <div id="kt-total" style="font-size:26px;font-weight:900;color:#111;">0</div></div>
</div>
<div id="kt-mood-box" style="display:flex;align-items:center;gap:14px;padding:16px 20px;
     background:#E3F2FD;border-radius:14px;margin-bottom:14px;transition:background 0.6s;">
  <div id="kt-icon" style="font-size:36px;line-height:1;">—</div>
  <div style="flex:1;">
    <div id="kt-name" style="font-size:17px;font-weight:800;color:#0D47A1;">Start typing...</div>
    <div id="kt-desc" style="font-size:12px;color:#1565C0;margin-top:3px;">Need 10+ keystrokes</div>
    <div style="height:5px;background:#BBDEFB;border-radius:3px;margin-top:10px;overflow:hidden;">
      <div id="kt-cbar" style="height:100%;width:0%;background:#1E88E5;border-radius:3px;transition:width .5s,background .6s;"></div>
    </div>
  </div>
  <div id="kt-cpct" style="font-size:22px;font-weight:900;color:#0D47A1;min-width:48px;text-align:right;">—</div>
</div>
<div style="font-size:12px;color:#666;font-weight:800;margin-bottom:8px;text-transform:uppercase;letter-spacing:.06em;">Rule breakdown</div>
<div style="border:1.5px solid #eee;border-radius:12px;overflow:hidden;margin-bottom:16px;">
  <div style="display:flex;justify-content:space-between;padding:9px 14px;border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">WPM &lt;20 + pause &gt;1500ms → 😔 sad</span><span id="kr1" style="font-weight:700;color:#aaa;">—</span></div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">Backspace &gt;25% + WPM &lt;35 → 😤 frustrated</span><span id="kr2" style="font-weight:700;color:#aaa;">—</span></div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">WPM &lt;25 + backspace &gt;15% → 😰 anxious</span><span id="kr3" style="font-weight:700;color:#aaa;">—</span></div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;border-bottom:1px solid #f5f5f5;font-size:12px;">
    <span style="color:#666;">WPM &gt;55 + backspace &lt;8% → 🎯 focused</span><span id="kr4" style="font-weight:700;color:#aaa;">—</span></div>
  <div style="display:flex;justify-content:space-between;padding:9px 14px;font-size:12px;">
    <span style="color:#666;">WPM &gt;65 → 😄 happy</span><span id="kr5" style="font-weight:700;color:#aaa;">—</span></div>
</div>
""")
        gr.Textbox(
            elem_id="kt-textarea",
            label="Type here — watch mood update live",
            placeholder="Type anything: how you feel, random words... 10+ keys needed.",
            lines=5
        )

    # ── DASHBOARD TAB ─────────────────────────────────────────
    with gr.Tab("📊 Dashboard"):

        dash_name = gr.Textbox(label="Your Name", placeholder="e.g. Swarn")
        dash_btn  = gr.Button("📈 Load My Stats", variant="primary")
        dash_out  = gr.Textbox(label="Your Progress", interactive=False, lines=6)

        dash_btn.click(
            fn=load_dashboard,
            inputs=[dash_name],
            outputs=[dash_out]
        )


if __name__ == "__main__":
    print("🚀 Starting MindSync AI...")
    app.launch()
