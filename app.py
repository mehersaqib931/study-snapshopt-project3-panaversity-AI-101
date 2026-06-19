import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI
import os
import time

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Smart Study Snapshot",
    page_icon="📚",
    layout="centered"
)

# ---------- COPY BUTTON FUNCTION (YOUR SOLUTION) ----------
def copy_button(text_to_copy, button_label="📋 Copy", button_color="#4CAF50"):
    """
    Creates a copy button that copies text to clipboard without page reload.
    
    Args:
        text_to_copy: The text to copy to clipboard
        button_label: Label on the button (default: "📋 Copy")
        button_color: Background color of button (default: "#4CAF50")
    """
    # Escape special characters for JavaScript
    escaped = text_to_copy.replace('\\', '\\\\').replace('`', '\\`').replace("'", "\\'").replace('"', '\\"').replace('\n', '\\n')
    
    # HTML component with JavaScript
    components.html(f"""
        <button onclick="
            const text = `{escaped}`;
            navigator.clipboard.writeText(text).then(() => {{
                this.innerText = '✅ Copied!';
                this.style.backgroundColor = '#2196F3';
                setTimeout(() => {{
                    this.innerText = '{button_label}';
                    this.style.backgroundColor = '{button_color}';
                }}, 2000);
            }}).catch(() => {{
                const textarea = document.createElement('textarea');
                textarea.value = text;
                document.body.appendChild(textarea);
                textarea.select();
                document.execCommand('copy');
                document.body.removeChild(textarea);
                this.innerText = '✅ Copied!';
                this.style.backgroundColor = '#2196F3';
                setTimeout(() => {{
                    this.innerText = '{button_label}';
                    this.style.backgroundColor = '{button_color}';
                }}, 2000);
            }});
        " style="
            cursor:pointer; 
            padding:6px 16px; 
            border-radius:6px; 
            border:none; 
            background:{button_color}; 
            color:white; 
            font-size:13px;
            transition: all 0.3s;
            float:right;
            margin-top:-15px;
        "
        onmouseover="this.style.transform='scale(1.05)'"
        onmouseout="this.style.transform='scale(1)'"
        >
            {button_label}
        </button>
    """, height=45)

# ---------- INITIALIZE SESSION STATE ----------
if 'processed' not in st.session_state:
    st.session_state.processed = False
if 'status_message' not in st.session_state:
    st.session_state.status_message = "Ready. Paste your text and click generate."
if 'show_results' not in st.session_state:
    st.session_state.show_results = False
if 'api_key_entered' not in st.session_state:
    st.session_state.api_key_entered = False
if 'file_uploaded' not in st.session_state:
    st.session_state.file_uploaded = False
if 'uploaded_file_name' not in st.session_state:
    st.session_state.uploaded_file_name = None
if 'is_processing' not in st.session_state:
    st.session_state.is_processing = False

# Store results in session state to prevent reruns
if 'summary_result' not in st.session_state:
    st.session_state.summary_result = None
if 'bullets_result' not in st.session_state:
    st.session_state.bullets_result = None
if 'quiz_result' not in st.session_state:
    st.session_state.quiz_result = None

# ---------- CUSTOM CSS ----------
st.markdown("""
    <style>
    .result-card {
        background-color: #f8f9fa;
        padding: 40px 20px 20px 20px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 4px solid #1a237e;
        position: relative;
    }
    .result-card.summary {
        border-left-color: #1a237e;
    }
    .result-card.bullets {
        border-left-color: #27ae60;
    }
    .result-card.quiz {
        border-left-color: #e67e22;
    }
    .result-card h4 {
        margin-top: 0;
        color: #1a237e;
    }
    .result-card.bullets h4 {
        color: #27ae60;
    }
    .result-card.quiz h4 {
        color: #e67e22;
    }
    
    .upload-area {
        background-color: #f0f4ff;
        padding: 15px;
        border-radius: 10px;
        border: 2px dashed #1a237e;
        margin: 10px 0;
    }
    
    .processing-indicator {
        background-color: #e8f0fe;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin: 20px 0;
    }
    .processing-indicator .emoji {
        font-size: 48px;
        animation: pulse 1.5s ease-in-out infinite;
    }
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.1); }
        100% { transform: scale(1); }
    }
    </style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
with st.sidebar:
    st.header("⚙️ Settings")
    
    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Get your key at https://platform.openai.com/api-keys"
    )
    
    model_choice = st.selectbox(
        "Select OpenAI Model",
        options=["gpt-3.5-turbo", "gpt-4-turbo-preview", "gpt-4"],
        index=0
    )
    
    if api_key:
        st.session_state.api_key_entered = True
        st.success("✅ API Key entered!")
    else:
        st.session_state.api_key_entered = False
        st.warning("⚠️ Please enter your API key")
    
    st.markdown("---")
    st.caption("Your API key is not stored. It's only used for this session.")
    
    with st.expander("📖 How to get OpenAI API Key"):
        st.markdown("""
        1. Go to [OpenAI Platform](https://platform.openai.com/)
        2. Sign up or log in
        3. Go to [API Keys](https://platform.openai.com/api-keys)
        4. Click "Create new secret key"
        5. Give it a name (e.g., "Study App")
        6. Copy your key (starts with sk-...)
        7. Paste it in the field above
        
        **Important:** OpenAI requires payment setup. 
        You'll need to add billing information.
        """)

# ---------- TITLE ----------
st.title("📚 Smart Study Snapshot")
st.markdown("Paste your text or upload a .txt file below. AI will summarize it and quiz you.")

# ---------- STATUS BAR ----------
status_placeholder = st.empty()
status_placeholder.info(f"📌 {st.session_state.status_message}")

# ---------- INPUT AREA ----------
st.markdown("### 📤 Upload a .txt file")
st.markdown("Or paste your text below:")

uploaded_file = st.file_uploader(
    "Choose a .txt file",
    type=['txt'],
    accept_multiple_files=False
)

if uploaded_file is not None:
    try:
        file_content = uploaded_file.read().decode('utf-8')
        
        if not file_content.strip():
            st.warning("⚠️ The uploaded file is empty.")
        else:
            st.session_state.uploaded_file_name = uploaded_file.name
            st.session_state.file_uploaded = True
            st.session_state.text_input = file_content
            
            st.success(f"✅ File '{uploaded_file.name}' loaded! ({len(file_content)} characters)")
            
            with st.expander("📄 File Details"):
                st.write(f"**Filename:** {uploaded_file.name}")
                st.write(f"**Size:** {len(file_content)} characters")
                st.write(f"**Preview:** {file_content[:200]}...")
    
    except UnicodeDecodeError:
        st.error("❌ Unable to read the file. Please make sure it's a valid .txt file.")
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")

if st.session_state.file_uploaded and st.session_state.uploaded_file_name:
    st.caption(f"📎 Currently loaded: {st.session_state.uploaded_file_name}")

input_text = st.text_area(
    "📝 Paste your text here",
    height=150,
    placeholder="Paste at least 50 characters of text...",
    key="text_input"
)

if input_text:
    char_count = len(input_text)
    if char_count < 50:
        st.caption(f"📏 {char_count}/50 characters (need at least 50)")
    else:
        st.caption(f"✅ {char_count} characters - ready to process!")

# ---------- BUTTONS ----------
col1, col2, col3 = st.columns(3)

with col1:
    generate_btn = st.button(
        "⚡ Generate Summary",
        type="primary",
        use_container_width=True,
        disabled=st.session_state.is_processing
    )

with col2:
    clear_btn = st.button(
        "🗑️ Clear All",
        use_container_width=True,
        disabled=st.session_state.is_processing
    )

with col3:
    if st.session_state.is_processing:
        st.info("⏳ Processing...")
    else:
        st.caption("Ready")

# ---------- CLEAR LOGIC ----------
if clear_btn:
    st.session_state.text_input = ""
    st.session_state.processed = False
    st.session_state.show_results = False
    st.session_state.status_message = "Cleared. Ready for new text."
    st.session_state.file_uploaded = False
    st.session_state.uploaded_file_name = None
    st.session_state.is_processing = False
    st.session_state.summary_result = None
    st.session_state.bullets_result = None
    st.session_state.quiz_result = None
    st.rerun()

# ---------- RESULTS PLACEHOLDER ----------
results_placeholder = st.empty()

# ---------- FUNCTION TO DISPLAY RESULTS WITH COPY ----------
def display_results_with_copy(summary, bullets, quiz):
    """
    Displays results with reusable copy button component.
    """
    st.markdown("---")
    st.subheader("📊 Your Study Snapshot")
    
    # Summary Section
    with st.container():
        col1, col2 = st.columns([6, 1])
        with col1:
            st.markdown("""
            <div class="result-card summary">
                <h4>📝 Summary</h4>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            copy_button(summary, "📋 Copy")
        
        st.info(summary)
    
    # Bullets Section
    with st.container():
        col1, col2 = st.columns([6, 1])
        with col1:
            st.markdown("""
            <div class="result-card bullets">
                <h4>🎯 Key Bullets</h4>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            copy_button(bullets, "📋 Copy")
        
        st.success(bullets)
    
    # Quiz Section
    with st.container():
        col1, col2 = st.columns([6, 1])
        with col1:
            st.markdown("""
            <div class="result-card quiz">
                <h4>🧠 Quiz</h4>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            copy_button(quiz, "📋 Copy")
        
        st.warning(quiz)
    
    # Copy All button
    st.markdown("---")
    all_content = f"""SUMMARY:
{summary}

BULLETS:
{bullets}

QUIZ:
{quiz}"""
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        copy_button(all_content, "📋 Copy All", button_color="#1a237e")
    
    st.success("✅ AI analysis complete! Review your study snapshot above.")

# ---------- FUNCTION TO CALL OPENAI API ----------
def call_openai_api(text, api_key, model):
    try:
        client = OpenAI(api_key=api_key)
        
        prompt = f"""
        You are a helpful study assistant. Analyze the following text:

        --- TEXT START ---
        {text}
        --- TEXT END ---

        Generate a response with EXACTLY these three sections:

        SUMMARY: Write a 3-sentence summary of the main idea.

        BULLETS: Write 5 key takeaways as bullet points (use hyphens).

        QUIZ: Write 3 multiple-choice questions to test knowledge of the text. 
        Provide the correct answer for each question clearly.

        Keep the formatting clean and easy to parse.
        """
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful study assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return f"ERROR: {str(e)}"

# ---------- FUNCTION TO PARSE AI RESPONSE ----------
def parse_ai_response(response):
    summary = "Could not parse summary."
    bullets = "Could not parse bullets."
    quiz = "Could not parse quiz."
    
    if "SUMMARY:" in response:
        parts = response.split("BULLETS:")
        if len(parts) > 0:
            summary = parts[0].replace("SUMMARY:", "").strip()
    
    if "BULLETS:" in response:
        parts = response.split("QUIZ:")
        if len(parts) > 0:
            bullets = parts[0].replace("BULLETS:", "").strip()
    
    if "QUIZ:" in response:
        parts = response.split("QUIZ:")
        if len(parts) > 1:
            quiz = parts[1].strip()
    
    if summary == "Could not parse summary.":
        summary = response
        bullets = "Parsing failed. Here is the raw AI response."
        quiz = "Please try again or check the formatting."
    
    return summary, bullets, quiz

# ---------- MAIN GENERATION LOGIC ----------
if generate_btn:
    st.session_state.is_processing = True
    
    st.session_state.status_message = "Starting analysis..."
    status_placeholder.info(f"📌 {st.session_state.status_message}")
    
    progress_bar = st.progress(0, text="Initializing...")
    progress_status = st.empty()
    
    with st.container():
        st.markdown("""
        <div class="processing-indicator">
            <div class="emoji">🧠</div>
            <h4>AI is analyzing your text...</h4>
            <p style="color: #666;">This may take 5-10 seconds depending on text length</p>
        </div>
        """, unsafe_allow_html=True)
    
    if not api_key:
        st.session_state.status_message = "⚠️ Please enter your OpenAI API key in the sidebar."
        status_placeholder.warning(f"📌 {st.session_state.status_message}")
        st.session_state.is_processing = False
        st.stop()
    
    if len(input_text) < 50:
        st.session_state.status_message = "⚠️ Please paste at least 50 characters."
        status_placeholder.warning(f"📌 {st.session_state.status_message}")
        st.session_state.is_processing = False
        st.stop()
    
    try:
        progress_bar.progress(20, text="Preparing your text...")
        progress_status.info("📝 Formatting your text for AI...")
        
        st.session_state.status_message = f"🧠 Connecting to OpenAI ({model_choice})..."
        status_placeholder.info(f"📌 {st.session_state.status_message}")
        
        time.sleep(0.5)
        progress_bar.progress(40, text="Sending to OpenAI...")
        progress_status.info("📤 Sending request to OpenAI...")
        
        progress_bar.progress(60, text="AI is thinking...")
        progress_status.info("🤖 AI is analyzing your text...")
        
        ai_response = call_openai_api(input_text, api_key, model_choice)
        
        progress_bar.progress(80, text="Processing AI response...")
        progress_status.info("📊 Parsing AI response...")
        
        if ai_response.startswith("ERROR:"):
            st.session_state.status_message = f"❌ {ai_response}"
            status_placeholder.error(f"📌 {st.session_state.status_message}")
            st.session_state.is_processing = False
            progress_bar.empty()
            progress_status.empty()
            st.stop()
        
        summary, bullets, quiz = parse_ai_response(ai_response)
        
        st.session_state.summary_result = summary
        st.session_state.bullets_result = bullets
        st.session_state.quiz_result = quiz
        
        progress_bar.progress(100, text="Complete!")
        progress_status.info("✨ Study snapshot ready!")
        
        st.session_state.processed = True
        st.session_state.show_results = True
        
        if st.session_state.file_uploaded and st.session_state.uploaded_file_name:
            source_info = f"from file '{st.session_state.uploaded_file_name}'"
        else:
            source_info = "from pasted text"
        
        st.session_state.status_message = f"✅ Success! Generated study snapshot {source_info} ({len(input_text)} characters) using {model_choice}."
        status_placeholder.success(f"📌 {st.session_state.status_message}")
        
        progress_bar.empty()
        progress_status.empty()
        st.session_state.is_processing = False
        
        st.empty()
        
        with results_placeholder.container():
            display_results_with_copy(summary, bullets, quiz)
            st.balloons()
    
    except Exception as e:
        progress_bar.empty()
        progress_status.empty()
        st.session_state.status_message = f"❌ Error: {str(e)}"
        status_placeholder.error(f"📌 {st.session_state.status_message}")
        st.session_state.is_processing = False
        st.stop()

# ---------- DISPLAY INSTRUCTIONS ----------
if not input_text and not generate_btn and not st.session_state.get('show_results', False) and not st.session_state.file_uploaded and not st.session_state.is_processing:
    st.info("💡 Paste your text above OR upload a .txt file, then click 'Generate Summary' to get started!")

# Show stored results if they exist
if st.session_state.show_results and st.session_state.summary_result:
    with results_placeholder.container():
        display_results_with_copy(
            st.session_state.summary_result,
            st.session_state.bullets_result,
            st.session_state.quiz_result
        )
        st.balloons()

if clear_btn:
    results_placeholder.empty()
    st.session_state.show_results = False

# ---------- FOOTER ----------
st.markdown("---")
st.caption("Step 8: Copy functionality with streamlit.components (no page reload)")

# ---------- DEBUG INFO ----------
with st.expander("🔧 Debug Info"):
    st.write("Session State:", st.session_state)
    st.write("Text length:", len(input_text) if input_text else 0)
    st.write("Processed:", st.session_state.processed)
    st.write("Show Results:", st.session_state.show_results)
    st.write("Is Processing:", st.session_state.is_processing)
    st.write("Summary Stored:", st.session_state.summary_result is not None)
    st.write("Bullets Stored:", st.session_state.bullets_result is not None)
    st.write("Quiz Stored:", st.session_state.quiz_result is not None)