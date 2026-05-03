import os
from groq import Groq

def transcribe_audio(file_path):
    """
    Transcribes an audio file using Groq's whisper-large-v3 model.
    """
    if not file_path:
        return ""
        
    api_key = os.environ.get("GROQ_API_KEY", "")
    if not api_key:
        return "⚠️ GROQ_API_KEY is not set. Cannot transcribe audio."

    try:
        client = Groq(api_key=api_key)
        with open(file_path, "rb") as file:
            transcription = client.audio.transcriptions.create(
                file=(os.path.basename(file_path), file.read()),
                model="whisper-large-v3",
                prompt="Specify context or leave empty",
                response_format="json",
                language="en",
                temperature=0.0
            )
            return transcription.text
    except Exception as e:
        return f"⚠️ Transcription failed: {e}"
