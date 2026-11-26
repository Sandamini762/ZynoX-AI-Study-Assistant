# === 1. IMPORT LIBRARIES & AI ENGINE ===
# Import Streamlit to build the interactive web interface
import streamlit as st

# Import our custom backend functions from ai_engine.py
from ai_engine import ask_zynox, extract_text_from_file


# === 2. PAGE CONFIGURATION ===
# Set the browser tab title, icon, and clean centered layout
st.set_page_config(
    page_title="ZynoX AI - Academic Edition",   # Text shown on the browser tab
    page_icon=":material/school:",              # Standard academic icon on the tab
    layout="wide"                               # Use full screen width for sidebar + chat
)


# === 3. SIDEBAR NAVIGATION ===
# Build the left sidebar
with st.sidebar:
    st.title("ZynoX AI")
    st.caption("Academic Edition for IT Undergraduates")
    # Draw a clean horizontal line to separate the header from future controls
    st.divider()

    # Display the section title for uploading lecture notes
    st.subheader("YOUR MATERIALS")

    # Create a file uploader widget that accepts multiple PDF, Word, and PowerPoint files
    uploaded_files = st.file_uploader(
        "Upload your lecture notes here",
        type=["pdf", "docx", "pptx"],
        accept_multiple_files=True
    )

    # Store combined extracted lecture notes text in an empty variable by default
    notes_text = ""

    # Check if the student has uploaded one or more files
    if uploaded_files:
        # Loop through each uploaded file in the list
        for file in uploaded_files:
            # Extract readable text from the current PDF, Word, or PPT file
            file_text = extract_text_from_file(file)
            # Append the file name header and extracted text to the combined notes
            notes_text += f"\n--- File: {file.name} ---\n" + file_text

        # Display a green Status Badge confirming how many files were read successfully
        if notes_text.strip():
            st.success(f"Loaded {len(uploaded_files)} file(s) ({len(notes_text)} chars)")
        else:
            # Show a warning if none of the uploaded files contain readable text
            st.warning("No readable text found in the uploaded file(s).")

    st.divider()

    # Add a button to clear the chat history when switching topics
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# === 4. MAIN HEADER SECTION ===
# Display the main tutor header and welcome message
st.subheader("ZynoX - Interactive IT Tutor")
st.divider()
st.title("Hey there! How can ZynoX help you today?")
st.caption("Your AI-Powered Study Assistant for IT Modules.")


# === 5. CHAT INTERFACE & AI RESPONSE ===
# Initialize chat history in session state if it does not exist yet
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display all previous chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Create the chat input box at the bottom of the screen
user_question = st.chat_input("Ask ZynoX anything about your IT modules...")

# Check if the student typed and submitted a question
if user_question:
    # Display the student's question in the user chat bubble
    with st.chat_message("user"):
        st.write(user_question)

    # Save the student's question to chat history
    st.session_state.messages.append({"role": "user", "content": user_question})

    # Combine uploaded lecture notes with the student's question if a file was uploaded
    if notes_text.strip():
        final_prompt = f"""You are ZynoX AI, an expert IT Academic Tutor.
First, check if the answer to the student's question is in the provided Lecture Notes below.
- If it IS in the notes, answer clearly using the notes.
- If it is NOT in the notes, clearly start your answer with: "📝 Note: This topic is not covered in your uploaded lecture notes, here is a general explanation:" and then answer clearly.

--- LECTURE NOTES ---
{notes_text}

--- STUDENT QUESTION ---
{user_question}"""
        
    else:
        # Send only the general question if no lecture notes were uploaded
        final_prompt = user_question

    # Display the AI's response in an assistant chat bubble
    with st.chat_message("assistant"):
        # Show a loading spinner while waiting for the AI to respond
        with st.spinner("ZynoX is thinking..."):
            # Send the student's question to the AI backend and store the returned answer
            ai_reply = ask_zynox(final_prompt)
        st.write(ai_reply)

    # Save the AI's response to chat history
    st.session_state.messages.append({"role": "assistant", "content": ai_reply})

    