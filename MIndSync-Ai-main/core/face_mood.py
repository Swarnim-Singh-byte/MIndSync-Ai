try:
    from deepface import DeepFace
    _deepface_available = True
except ImportError:
    DeepFace = None
    _deepface_available = False

try:
    import cv2
    _cv2_available = True
except ImportError:
    cv2 = None
    _cv2_available = False

# Maps DeepFace emotion to tutor action
EMOTION_TO_ACTION = {
    'happy':    'advance_topic',
    'sad':      'encourage_student',
    'angry':    'take_a_break',
    'fear':     'reassure_student',
    'surprise': 'continue_normally',
    'disgust':  'change_teaching_style',
    'neutral':  'continue_normally',
}

def detect_face_mood(image_source):
    """
    image_source: path to image file OR numpy array from webcam
    """
    if not _deepface_available:
        return {
            'emotion': 'neutral',
            'confidence': 0.0,
            'action': EMOTION_TO_ACTION['neutral'],
        }
    try:
        result = DeepFace.analyze(
            img_path=image_source,
            actions=['emotion'],
            enforce_detection=False,  # don't crash if no face found
            silent=True,
        )
        if isinstance(result, list):
            result = result[0]
        emotion = result.get('dominant_emotion') or 'neutral'
        # Safely extract confidence; fallback to 0.0
        try:
            confidence = float(result['emotion'].get(emotion, 0.0))
        except Exception:
            confidence = 0.0
        action = EMOTION_TO_ACTION.get(emotion, EMOTION_TO_ACTION['neutral'])
        return {
            'emotion': emotion,
            'confidence': round(confidence, 1),
            'action': action,
        }
    except Exception as exc:
        # Don't let model errors crash the server; return a safe neutral response.
        print(f"DeepFace analyze error: {exc}")
        return {
            'emotion': 'neutral',
            'confidence': 0.0,
            'action': EMOTION_TO_ACTION['neutral'],
        }

def run_webcam_detector():
    # Live webcam loop
    if not _cv2_available:
        print("Missing dependency: opencv-python. Install it with: pip install opencv-python")
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open the webcam. Check camera permissions or try another device index.")
        raise SystemExit(1)

    frame_count = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Webcam opened, but no frame was captured.")
                break

            frame_count += 1

            # DeepFace is expensive, so analyze every 15th frame.
            if frame_count % 15 == 0:
                result = detect_face_mood(frame)
                print(result)
                label = f"{result['emotion']} ({result['confidence']}%) -> {result['action']}"
            else:
                label = "Detecting emotion..."

            cv2.putText(
                frame,
                label,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )
            cv2.imshow("Face Mood Detector", frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord('q'), 27):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run_webcam_detector()