import os
import time
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
import docx     
from pptx import Presentation

# Load API key from .env file or Streamlit Cloud Secrets
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        import streamlit as st
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        pass

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing! Please add it to your .env file or Streamlit Secrets.")

model_name = "gemini-3.5-flash-lite"
client = genai.Client(api_key=api_key)


# Send question to Gemini AI and try 3 times if server is busy
def ask_zynox(prompt):
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            return response.text
        except Exception as e:
            time.sleep(2)

    return "ZynoX AI is currently busy due to high server traffic. Please try again in a few seconds."


# Read text from PDF, Word, and PowerPoint files
def extract_text_from_file(uploaded_file):
    file_name = uploaded_file.name.lower()
    extracted_text = ""

    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        for page in reader.pages:
            extracted_text += (page.extract_text() or "") + "\n"

    elif file_name.endswith(".docx"):
        doc = docx.Document(uploaded_file)
        for para in doc.paragraphs:
            extracted_text += para.text + "\n"

    elif file_name.endswith(".pptx"):
        prs = Presentation(uploaded_file)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    extracted_text += shape.text + "\n"
                    
    return extracted_text


# Quick test for AI connection
if __name__ == "__main__":
    reply = ask_zynox("Explain what Python is in 2 simple sentences.")
    print("ZynoX AI Reply:\n", reply)
