
import os
import streamlit as st
from google import genai


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError(
            "Gemini API key not found. "
            "Configure GEMINI_API_KEY in Codespaces "
            "or Streamlit secrets."
        )

    return genai.Client(api_key=api_key)


def analyze_document(text=None, image_bytes=None, mime_type="image/jpeg"):
    client = get_gemini_client()

    prompt = """
    You are MedAI, an AI medical document explainer.

    Explain the uploaded medical information in simple language.

    Include:
    1. Document type
    2. Important information found
    3. Explanation of medical terms
    4. Important values, if available
    5. Items the patient should discuss with their doctor

    Safety rules:
    - Do not diagnose diseases.
    - Do not prescribe medicines.
    - Do not recommend changing medication.
    - Never invent missing medical values.
    - Clearly mention uncertainty.
    - Explain that this is educational information,
      not a replacement for professional medical advice.
    """

    contents = [prompt]

    if text:
        contents.append("Document text:\n" + text)

    if image_bytes:
        contents.append(
            genai.types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type
            )
        )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents
    )

    return response.text
