
import sys
import os
from google import genai

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

text = sys.argv[1]

response = client.models.generate_content(
    model="gemini-pro",
    contents=f"""
Classify the student's mood into EXACTLY one word from:
happy, sad, frustrated, anxious, focused.

Text: {text}

Answer only one word.
"""
)

print(response.text.strip().lower())