# MindSync AI

MindSync AI is a Gradio-based study assistant that adapts to the user's mood using live webcam emotion, typing behavior, and text input.

The source code lives in the nested `MIndSync-Ai-main/` folder inside this workspace.

## Project Layout

```text
workspace-root/
├─ README.md
├─ requirements.txt
└─ MIndSync-Ai-main/
	├─ app.py
	├─ core/
	│  ├─ __init__.py
	│  ├─ face_mood.py
	│  ├─ mood_engine.py
	│  ├─ explainer.py
	│  ├─ break_system.py
	│  └─ keystroke_detector.py
	├─ scripts/
	│  ├─ 1_train_model.py
	│  └─ test_button.py
	├─ data/
	│  ├─ sessions.json
	│  └─ students.csv
	└─ __pycache__/
```

## What each area does

- `app.py`: main Gradio UI and app launcher.
- `core/face_mood.py`: live face emotion detection with DeepFace.
- `core/mood_engine.py`: combines text, typing, and face signals into one final mood.
- `core/explainer.py`: generates explanations and quizzes.
- `core/break_system.py`: break suggestions, XP, badges, and session storage.
- `core/keystroke_detector.py`: typing-based mood detection.
- `scripts/1_train_model.py`: trains the text mood classifier.
- `scripts/test_button.py`: isolated test for the Gradio JS/button wiring.
- `data/`: saved sessions and generated student data.

## Run the app

```bash
cd MIndSync-Ai-main
python app.py
```

## Optional training step

```bash
cd MIndSync-Ai-main
python scripts/1_train_model.py
```

## Notes

- The Study tab now uses a live webcam stream for continuous emotion detection.
- If you want to run the app, make sure the required Python dependencies are installed from `requirements.txt`.