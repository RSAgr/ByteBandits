"""Gemini generation shared by the panel and inline suggestions."""

import os


def generate_completion(prompt: str, api_key: str) -> str:
    from google import genai

    model = os.getenv("GEMINI_MODEL", "").strip() or "gemini-flash-latest"
    with genai.Client(api_key=api_key) as client:
        response = client.models.generate_content(model=model, contents=prompt)
        text = (response.text or "").strip()
    if not text:
        raise ValueError("Gemini returned no text. Try a different prompt or model.")
    return text
