from __future__ import annotations

import base64
import io
import os
from pathlib import Path

# Reduce TensorFlow/oneDNN verbosity and disable oneDNN optimizations which
# can cause abrupt native-level exits in some environments. Set these before
# importing modules that may load TF (e.g., DeepFace).
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import numpy as np
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from PIL import Image

from core.break_system import get_student_stats, save_session, suggest_break
from core.explainer import explain_topic, generate_quiz
from core.face_mood import detect_face_mood
from core.mood_engine import MOOD_STYLES


ALL_INTERESTS = [
    "Naruto",
    "Attack on Titan",
    "Dragon Ball Z",
    "One Piece",
    "Harry Potter",
    "Marvel",
    "DC Comics",
    "Minecraft",
    "Cricket",
    "Football",
    "Bollywood",
    "Money Heist",
    "Friends",
    "Stranger Things",
    "Pokemon",
    "Among Us",
]

MOOD_LABELS = {
    "happy": "Happy",
    "sad": "Sad",
    "frustrated": "Frustrated",
    "anxious": "Anxious",
    "focused": "Focused",
    "neutral": "Neutral",
}

DEFAULT_MOOD = "focused"
FRONTEND_DIST = Path(__file__).resolve().parent / "frontend" / "dist"

app = Flask(
    __name__,
    static_folder=str(FRONTEND_DIST) if FRONTEND_DIST.exists() else None,
    static_url_path="",
)
CORS(app)


def _normalize_mood(value: str | None) -> str:
    mood = (value or DEFAULT_MOOD).strip().lower()
    return mood if mood in MOOD_STYLES else DEFAULT_MOOD


def _parse_float(value, fallback: float) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return fallback
    return parsed if parsed > 0 else fallback


def _parse_int(value, fallback: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return fallback


def _image_from_request() -> np.ndarray | None:
    if "face_image" in request.files:
        raw = request.files["face_image"].read()
        if not raw:
            return None
        image = Image.open(io.BytesIO(raw)).convert("RGB")
        return np.array(image)

    payload = request.get_json(silent=True) or {}
    image_data = payload.get("face_image_data_url")
    if not image_data:
        return None

    if "," in image_data:
        image_data = image_data.split(",", 1)[1]

    raw = base64.b64decode(image_data)
    image = Image.open(io.BytesIO(raw)).convert("RGB")
    return np.array(image)


def _mood_payload(mood: str) -> dict:
    style = MOOD_STYLES.get(mood, MOOD_STYLES[DEFAULT_MOOD])
    return {
        "key": mood,
        "label": MOOD_LABELS.get(mood, mood.title()),
        "emoji": style["emoji"],
        "tone": style["tone"],
        "bg": style["bg"],
        "task_length": style["task_length"],
    }


@app.get("/api/health")
def health() -> tuple[dict, int]:
    return jsonify({"status": "ok", "moods": list(MOOD_STYLES.keys())}), 200


@app.post("/api/test-camera")
def test_camera() -> tuple[dict, int]:
    """Test if camera stream is working without face detection.
    Just verifies an image was received and is decodable."""
    frame = _image_from_request()
    if frame is None:
        return jsonify({"success": False, "message": "No image received"}), 400
    return jsonify({
        "success": True,
        "message": "Camera working! Image received.",
        "shape": frame.shape
    }), 200


@app.get("/api/interests")
def interests() -> tuple[dict, int]:
    return jsonify({"interests": ALL_INTERESTS}), 200


@app.get("/api/moods")
def moods() -> tuple[dict, int]:
    return jsonify({"moods": {key: _mood_payload(key) for key in MOOD_STYLES}}), 200


@app.post("/api/face-mood")
def face_mood() -> tuple[dict, int]:
    frame = _image_from_request()
    if frame is None:
        return jsonify({"emotion": None, "confidence": 0, "action": None}), 200

    try:
        result = detect_face_mood(frame)
        return jsonify(result), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/study")
def study() -> tuple[dict, int]:
    payload = request.get_json(silent=True) or {}
    student_name = (payload.get("student_name") or "").strip()
    topic = (payload.get("topic") or "").strip()
    mood = _normalize_mood(payload.get("final_mood") or payload.get("mood"))
    interests = payload.get("interests") or []
    if not isinstance(interests, list):
        interests = []

    study_minutes = _parse_float(payload.get("study_minutes"), 30.0)
    quiz_score = _parse_int(payload.get("quiz_score"), 0)

    if not topic:
        return jsonify({"error": "topic is required"}), 400

    style = MOOD_STYLES.get(mood, MOOD_STYLES[DEFAULT_MOOD])
    explanation = explain_topic(
        topic=topic,
        mood=mood,
        tone=style["tone"],
        interests=interests if interests else ["general"],
    )

    break_hint = suggest_break(study_minutes, mood)
    break_msg = "✅ No break needed."
    if break_hint:
        break_msg = f"⏸️ {break_hint['label']} — {break_hint['tip']}"

    if student_name:
        save_session(student_name, mood, topic, study_minutes, quiz_score=quiz_score)

    return jsonify(
        {
            "mood": _mood_payload(mood),
            "explanation": explanation,
            "break_suggestion": break_msg,
            "saved": bool(student_name),
        }
    ), 200


@app.post("/api/quiz")
def quiz() -> tuple[dict, int]:
    payload = request.get_json(silent=True) or {}
    topic = (payload.get("topic") or "").strip()
    mood = _normalize_mood(payload.get("mood"))

    if not topic:
        return jsonify({"error": "topic is required"}), 400

    questions = generate_quiz(topic, mood, 1)
    return jsonify({"topic": topic, "mood": mood, "questions": questions}), 200


@app.get("/api/dashboard/<student_name>")
def dashboard(student_name: str) -> tuple[dict, int]:
    student_name = student_name.strip()
    if not student_name:
        return jsonify({"error": "student name is required"}), 400
    return jsonify({"student_name": student_name, "stats": get_student_stats(student_name)}), 200


@app.get("/")
def index():
    if FRONTEND_DIST.exists():
        index_file = FRONTEND_DIST / "index.html"
        if index_file.exists():
            return send_from_directory(FRONTEND_DIST, "index.html")

    return jsonify(
        {
            "message": "MindSync AI backend is running.",
            "next_step": "Build the React frontend in ./frontend and serve the Vite production bundle from frontend/dist.",
        }
    )


@app.get("/<path:path>")
def static_proxy(path: str):
    if FRONTEND_DIST.exists():
        candidate = FRONTEND_DIST / path
        if candidate.exists() and candidate.is_file():
            return send_from_directory(FRONTEND_DIST, path)
        index_file = FRONTEND_DIST / "index.html"
        if index_file.exists():
            return send_from_directory(FRONTEND_DIST, "index.html")
    return jsonify({"error": "not found"}), 404


if __name__ == "__main__":
    port = _parse_int(os.getenv("PORT"), 7860)
    # Run without the Flask reloader in development to avoid auto-restarts
    # masking real crashes. Start with debug off to keep the process stable.
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
