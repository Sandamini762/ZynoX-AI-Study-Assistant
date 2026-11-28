import streamlit as st
from ai_engine import ask_zynox, extract_text_from_file

# Page settings
st.set_page_config(
    page_title="ZynoX AI - Academic Edition",   
    page_icon=":material/school:",              
    layout="wide"                               
)

# Left sidebar for uploading study files
with st.sidebar:
    st.title(":material/auto_awesome: ZynoX AI")
    st.caption("Academic Edition for IT Undergraduates")
    st.divider()

    st.subheader("YOUR MATERIALS")
    uploaded_files = st.file_uploader(
        "Upload your lecture notes here",
        type=["pdf", "docx", "pptx"],
        accept_multiple_files=True
    )

    # Read and combine text from all uploaded files
    notes_text = ""

    if uploaded_files:
        for file in uploaded_files:
            file_text = extract_text_from_file(file)
            notes_text += f"\n--- File: {file.name} ---\n" + file_text

        if notes_text.strip():
            st.success(f"Loaded {len(uploaded_files)} file(s) ({len(notes_text)} chars)")
        else:
            st.warning("No readable text found in the uploaded file(s).")

    st.divider()

    # Clear chat messages button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    # Sidebar footer
    st.container(height=180, border=False)
    st.caption("ZynoX Academic System v1.0")


# Main page title and description
st.markdown("**ZynoX - Interactive IT Tutor**")
st.divider()
st.caption("A LITTLE CLARITY. A LOT OF POSSIBILITY.")
st.title(":material/auto_awesome: Hey there! How can ZynoX help you today?")
st.caption("Your AI-Powered Study Assistant for IT Modules.")

# Keep chat history in session
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input for user questions
user_question = st.chat_input("Ask ZynoX anything about your IT modules...")

if user_question:
    with st.chat_message("user"):
        st.write(user_question)
    st.session_state.messages.append({"role": "user", "content": user_question})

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
        final_prompt = user_question

    with st.chat_message("assistant"):
        with st.spinner("ZynoX is thinking..."):
            ai_reply = ask_zynox(final_prompt)
        st.write(ai_reply)

    st.session_state.messages.append({"role": "assistant", "content": ai_reply})

# Chat input footer
st.markdown("""
<style>
    [data-testid="stChatInput"] { margin-bottom: 24px; }
    .stElementContainer:has(.footer-marker) + .stElementContainer {
        position: fixed; bottom: 6px; left: 0; width: 100%; text-align: center; z-index: 999; pointer-events: none;
    }
</style>
<span class="footer-marker"></span>
""", unsafe_allow_html=True)
st.caption(":material/verified_user: Built for learning. Always verify important information with your course materials and lecturers.") 