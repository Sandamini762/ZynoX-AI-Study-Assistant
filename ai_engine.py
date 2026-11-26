# === 1. IMPORT REQUIRED LIBRARIES ===
# Import built-in os module to access operating system environment variables
import os

# Allow Python to pause for a few seconds if the AI server is busy
import time

# Get the tool that can open and read the .env file
from dotenv import load_dotenv

# Get the Google Gemini AI tool to connect with the AI
from google import genai

# Import tools to read text from PDF(.pdf), Word (.docx), and PowerPoint (.pptx) files
from pypdf import PdfReader
import docx     # Imported as a module so 'docx.Document' clearly identifies Word files
from pptx import Presentation


# === 2. API KEY & MODEL CONFIGURATION ===
# Open the .env file and load the secret keys into memory
load_dotenv()

# Get the secret API key from memory and save it in a variable
api_key = os.getenv("GEMINI_API_KEY")

# Check if the API key is missing in the .env file
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing! Please add it to your .env file.")

# Set the Gemini AI model name in one easy-to-change place
model_name = "gemini-3.5-flash-lite"

# Connect to Google Gemini AI using the secret API key
client = genai.Client(api_key=api_key)


# === 3. MAIN AI ENGINE FUNCTION (WITH RETRY & ERROR HANDLING) ===
# Create a reusable function to ask questions from ZynoX AI
def ask_zynox(prompt):
    # Try up to 3 times if the Google AI server is temporarily busy
    for attempt in range(3):
        # Safely attempt to connect and get a reply from Gemini AI
        try:
            # Send the question to Gemini AI and store the full reply
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            # Return only the readable text answer from the AI reply
            return response.text
        # If any server or network error happens, catch it here without crashing
        except Exception as e:
            # Wait for 2 seconds before trying the next attempt
            time.sleep(2)

    # Return a friendly message if all 3 attempts fail due to high server traffic
    return "ZynoX AI is currently busy due to high server traffic. Please try again in a few seconds."

# === 4. DOCUMENT TEXT EXTRACTOR ===
# Extract readable text from uploaded lecture notes
def extract_text_from_file(uploaded_file):
    # Convert the file name to lowercase so '.PDF', and '.pdf' both work
    file_name = uploaded_file.name.lower()

    # Create an empty string to collect all extracted text
    extracted_text = ""

    # Check if the uploaded file is a PDF document
    if file_name.endswith(".pdf"):
        # Load the PDF file into PdfReader
        reader = PdfReader(uploaded_file)

        # Loop through every page and append its text
        for page in reader.pages:
            extracted_text += (page.extract_text() or "") + "\n"

    # Check if the uploaded file is a Microsoft Word (.docx) document
    elif file_name.endswith(".docx"):
        # Load the Word document into docx.Document
        doc = docx.Document(uploaded_file)

        # Loop through every paragraph in the document and append its text
        for para in doc.paragraphs:
            extracted_text += para.text + "\n"

    # Check if the uploaded file is a PowerPoint (.pptx) presentation
    elif file_name.endswith(".pptx"):
        # Load the PowerPoint presentation file
        prs = Presentation(uploaded_file)

        # Loop through every slide in the presentation
        for slide in prs.slides:
            # Loop through every shape (text box, title,etc.) on the slide
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    extracted_text += shape.text + "\n"
                    
    # Return all the combined text back to the caller
    return extracted_text


# === 5. DIRECT ENGINE TEST ===
# Test the AI engine directly by asking a sample question
if __name__ == "__main__":
    reply = ask_zynox("Explain what Python is in 2 simple sentences.")
    print("ZynoX AI Reply:\n", reply)
