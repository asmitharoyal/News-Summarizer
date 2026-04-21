from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv(override=True)

import streamlit as st

from news_summarizer.llm_client import OllamaSummarizer
import importlib
import news_summarizer.storage
importlib.reload(news_summarizer.storage)

from news_summarizer.pdf_utils import extract_text_from_pdf, get_pdf_page_count
from news_summarizer.storage import list_uploaded_pdfs, save_uploaded_pdf, delete_pdf

UPLOAD_DIR = Path("uploads")
APP_TITLE = "Selective News Summarizer"


def apply_custom_css() -> None:
    st.markdown(
        """
        <style>
        :root {
            --portal-bg: #F8F9FB;
            --card-bg: #ffffff;
            --sidebar-bg: #f0ece2;
            --input-bg: #f3f4f6;
            --text-primary: #111827;
            --text-secondary: #6B7280;
            --accent: #b97a3e;
            --border: #E5E7EB;
            --user-bubble: #EEF2FF;
            --user-bubble-text: #1e3a8a;
            --ai-bubble: #F0FDF4;
            --ai-bubble-text: #14532d;
        }

        .stApp {
            background: var(--portal-bg) !important;
            font-family: 'Inter', 'Segoe UI', sans-serif;
            color: var(--text-primary) !important;
        }

        /* Global catch-all: force ALL text dark to prevent white-on-white */
        .stApp p, .stApp span, .stApp label, .stApp div,
        .stApp small, .stApp caption, .stApp li,
        [data-testid="stMarkdownContainer"] *,
        [data-testid="stText"] *,
        [data-testid="stCaption"] *,
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary span,
        [data-testid="stExpander"] summary p,
        [data-testid="stSelectbox"] *,
        [data-testid="stSlider"] * {
            color: var(--text-primary) !important;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 860px;
            margin: 0 auto;
            padding-top: 2rem;
            padding-bottom: 6rem;
        }

        /* Login page */
        .stApp:has(.login-page-marker),
        .stApp:has(.login-page-marker) .stMainBlockContainer {
            overflow: hidden !important;
        }
        .stApp:has(.login-page-marker) [data-testid="stMainBlockContainer"] {
            max-width: 100%; width: 100%;
            padding-top: 0; padding-bottom: 0;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: var(--sidebar-bg) !important;
            border-right: 1px solid var(--border);
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {
            color: var(--text-primary) !important;
        }
        [data-testid="stSidebar"] input {
            background: #ffffff !important;
            border: 1px solid var(--border) !important;
            border-radius: 8px !important;
            color: var(--text-primary) !important;
        }

        /* Headings */
        h1 { font-size: 1.75rem !important; font-weight: 800 !important; color: var(--text-primary) !important; letter-spacing: -0.5px; }
        h2 { font-size: 1.2rem !important; font-weight: 700 !important; color: var(--text-primary) !important; }
        h3 { font-size: 1rem !important; font-weight: 600 !important; color: var(--text-primary) !important; }

        /* Card container */
        .card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            margin-bottom: 1rem;
        }

        /* All inputs and textareas */
        .stTextInput > div > div > input,
        .stTextArea textarea,
        .stSelectbox [data-baseweb="select"] > div,
        .stNumberInput input {
            background: var(--input-bg) !important;
            border: 1px solid var(--border) !important;
            border-radius: 8px !important;
            color: var(--text-primary) !important;
        }

        /* Primary buttons */
        .stButton > button {
            background: var(--card-bg) !important;
            color: var(--text-primary) !important;
            border: 1.5px solid var(--border) !important;
            border-radius: 8px !important;
            padding: 0.5rem 1rem !important;
            font-weight: 600 !important;
            transition: all 0.15s ease-in-out;
        }
        .stButton > button:hover {
            border-color: var(--accent) !important;
            color: var(--accent) !important;
            box-shadow: 0 2px 8px rgba(185,122,62,0.15) !important;
        }

        /* Download button — subtle outline */
        .stDownloadButton > button {
            background: transparent !important;
            color: var(--text-secondary) !important;
            border: 1px dashed var(--border) !important;
            border-radius: 8px !important;
            font-weight: 500 !important;
            transition: all 0.15s ease-in-out;
        }
        .stDownloadButton > button:hover {
            border-color: var(--accent) !important;
            color: var(--accent) !important;
        }

        /* Chat input sticky footer */
        [data-testid="stChatInput"],
        [data-testid="stChatInput"] > div,
        [data-testid="stBottomBlockContainer"],
        [data-testid="stBottomBlockContainer"] > div {
            background: var(--portal-bg) !important;
            border-top: 1px solid var(--border) !important;
        }
        [data-testid="stChatInput"] textarea {
            background: var(--card-bg) !important;
            border: 1.5px solid var(--border) !important;
            border-radius: 10px !important;
            color: var(--text-primary) !important;
            font-size: 0.97rem !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: var(--text-secondary) !important;
        }

        /* User chat bubble */
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
            background: var(--user-bubble) !important;
            border: 1px solid #c7d2fe !important;
            border-radius: 15px;
            padding: 0.6rem 1rem;
            margin-bottom: 0.6rem;
        }
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) p,
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) span,
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) li {
            color: var(--user-bubble-text) !important;
        }

        /* AI / assistant chat bubble */
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
            background: var(--ai-bubble) !important;
            border: 1px solid #bbf7d0 !important;
            border-radius: 15px;
            padding: 0.6rem 1rem;
            margin-bottom: 0.6rem;
        }
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) p,
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) span,
        [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) li {
            color: var(--ai-bubble-text) !important;
        }

        /* Spinner */
        [data-testid="stSpinner"] span { color: var(--text-secondary) !important; }

        /* Expander */
        [data-testid="stExpander"] {
            background: var(--card-bg) !important;
            border: 1px solid var(--border) !important;
            border-radius: 10px !important;
            box-shadow: 0 1px 4px rgba(0,0,0,0.04);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    if "is_authenticated" not in st.session_state:
        st.session_state.is_authenticated = False
    if "auth_role" not in st.session_state:
        st.session_state.auth_role = ""
    if "auth_username" not in st.session_state:
        st.session_state.auth_username = ""


def expected_dummy_username(role: str) -> str:
    return os.getenv(f"DUMMY_{role.upper()}_USER", role)


def expected_dummy_pin(role: str) -> str:
    return os.getenv(f"DUMMY_{role.upper()}_PIN", f"{role}123")


def resolve_dummy_role(username: str, access_pin: str) -> str:
    normalized_username = username.strip().lower()
    normalized_pin = access_pin.strip()

    for role in ("admin", "user"):
        expected_username = expected_dummy_username(role).strip().lower()
        expected_pin = expected_dummy_pin(role).strip()
        if normalized_username == expected_username and normalized_pin == expected_pin:
            return role

    return ""


def render_login_screen() -> None:
    st.markdown('<div class="login-page-marker"></div>', unsafe_allow_html=True)
    st.markdown('<br>' * 5, unsafe_allow_html=True)

    left_spacer, center_column, right_spacer = st.columns([1, 2, 1])

    with center_column:
        with st.container():
            st.title(APP_TITLE)
            st.caption("Dummy login for prototype: admin uploads files, user reads and asks for summaries.")

            with st.form("dummy_login_form"):
                username = st.text_input("Username")
                access_pin = st.text_input("Access Pin", type="password")
                submitted = st.form_submit_button("Login", use_container_width=True)

            st.info("Dummy credentials -> admin/admin123 or user/user123")

            if submitted:
                resolved_role = resolve_dummy_role(username=username, access_pin=access_pin)
                if resolved_role:
                    st.session_state.is_authenticated = True
                    st.session_state.auth_role = resolved_role
                    st.session_state.auth_username = username.strip()
                    st.success(f"Logged in as {resolved_role}.")
                    st.rerun()
                st.error("Invalid dummy credentials.")


def render_sidebar() -> tuple[str, str, str, str]:
    with st.sidebar:
        st.header("Session")
        st.markdown(f"**Role:** {st.session_state.auth_role}")
        st.markdown(f"**User:** {st.session_state.auth_username}")
        if st.button("Logout", use_container_width=True):
            st.session_state.is_authenticated = False
            st.session_state.auth_role = ""
            st.session_state.auth_username = ""
            st.rerun()

        st.divider()
        st.header("AI Settings")
        # Defaulting to Cloud (Groq) since local Ollama is not installed
        ai_provider = st.selectbox("AI Provider", ["Cloud (Groq)", "Local (Ollama)"])
        
        ollama_host = ""
        groq_api_key = ""
        
        if ai_provider == "Local (Ollama)":
            ollama_host = st.text_input("Ollama Host", value="http://localhost:11434")
            model_name = st.text_input("Model Name", value="phi3:mini")
        else:
            groq_api_key_env = os.getenv("GROQ_API_KEY", "")
            groq_api_key = st.text_input("Groq API Key", value=groq_api_key_env, type="password")
            model_name = st.text_input("Model Name", value="llama-3.3-70b-versatile")

    return ai_provider, model_name, ollama_host, groq_api_key


def render_admin_dashboard() -> None:
    st.header("Admin Dashboard")
    st.caption("Only admin can upload PDFs in this prototype.")

    uploaded_file = st.file_uploader("Upload newspaper PDF", type=["pdf"], key="admin_pdf_uploader")
    if uploaded_file:
        try:
            saved_path = save_uploaded_pdf(uploaded_file, UPLOAD_DIR)
            page_count = get_pdf_page_count(saved_path)
            st.success(f"Uploaded: {saved_path.name} ({page_count} pages)")
        except Exception as exc:
            st.error(f"Upload failed: {exc}")

    files = list_uploaded_pdfs(UPLOAD_DIR)
    if not files:
        st.info("No PDFs uploaded yet.")
        return

    st.subheader("Uploaded Files")
    selected_name = st.selectbox("Inspect file", options=[pdf.name for pdf in files], key="admin_file_inspect")
    selected_path = UPLOAD_DIR / selected_name
    page_count = get_pdf_page_count(selected_path)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write(f"Selected file has {page_count} pages.")
    with col2:
        if st.button("Delete File", use_container_width=True):
            import time
            if delete_pdf(selected_path):
                st.success(f"Deleted {selected_name}")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Failed to delete file.")


def render_user_dashboard(ai_provider: str, model_name: str, ollama_host: str, groq_api_key: str) -> None:
    _, col, _ = st.columns([1, 5, 1])

    with col:
        st.title("News Summarizer")
        st.caption("Choose a document, set the page range, and chat with the AI.")
        st.divider()

        files = list_uploaded_pdfs(UPLOAD_DIR)
        if not files:
            st.warning("No PDF available yet. Ask an admin to upload one first.")
            return

        selected_name = st.selectbox("Document", options=[pdf.name for pdf in files], key="user_pdf_select")
        selected_path = UPLOAD_DIR / selected_name
        page_count = get_pdf_page_count(selected_path)
        st.session_state.selected_pdf_path = selected_path

        st.subheader("Page Range for Summary")
        if page_count > 1:
            start_page, end_page = st.slider(
                "Pages the AI will read:",
                min_value=1,
                max_value=page_count,
                value=(1, min(3, page_count)),
                label_visibility="collapsed",
            )
        else:
            start_page, end_page = 1, 1
            
        st.caption(f"AI will summarize pages {start_page} to {end_page} of {page_count} total.")

        with st.expander("View Raw Page Text"):
            if page_count > 1:
                view_page = st.slider("Page to preview:", min_value=1, max_value=page_count, value=start_page)
            else:
                view_page = 1
            try:
                page_text = extract_text_from_pdf(selected_path, view_page, view_page)
                if page_text.strip():
                    st.text_area("Content", value=page_text[:4000], height=260, label_visibility="collapsed")
                else:
                    st.info("No text on this page (may be scanned image).")
            except Exception as exc:
                st.error(f"Could not read page: {exc}")

        with selected_path.open("rb") as f:
            st.download_button(
                "Download PDF",
                data=f.read(),
                file_name=selected_path.name,
                mime="application/pdf",
                use_container_width=True,
            )

        st.divider()
        st.subheader("Chat with the AI")

        chat_key = f"chat_{selected_name}"
        if chat_key not in st.session_state:
            st.session_state[chat_key] = []

        for msg in st.session_state[chat_key]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if st.session_state[chat_key]:
            if st.button("Clear Chat", key=f"clear_{selected_name}"):
                st.session_state[chat_key] = []
                st.rerun()

        user_prompt = st.chat_input("Ask something about the selected pages...")
        if not user_prompt:
            return

        st.session_state[chat_key].append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    text = extract_text_from_pdf(selected_path, start_page, end_page)
                    if not text.strip():
                        answer = "No text found in the selected page range."
                    else:
                        if ai_provider == "Local (Ollama)":
                            from news_summarizer.llm_client import OllamaSummarizer
                            summarizer = OllamaSummarizer(host=ollama_host, model=model_name)
                        else:
                            from news_summarizer.llm_client import GroqSummarizer
                            summarizer = GroqSummarizer(api_key=groq_api_key, model=model_name)
                            
                        answer = summarizer.summarize(
                            text=text,
                            start_page=start_page,
                            end_page=end_page,
                            focus_query=user_prompt,
                        )
                except ValueError as ve:
                    answer = f"Configuration Error: {ve}"
                except Exception as exc:
                    answer = f"Summarization failed: {exc}"
            st.markdown(answer)

        st.session_state[chat_key].append({"role": "assistant", "content": answer})


def build_ui() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="centered")
    apply_custom_css()
    init_session_state()

    if not st.session_state.is_authenticated:
        render_login_screen()
        return

    ai_provider, model_name, ollama_host, groq_api_key = render_sidebar()

    if st.session_state.auth_role == "admin":
        render_admin_dashboard()
        return

    render_user_dashboard(
        ai_provider=ai_provider, 
        model_name=model_name, 
        ollama_host=ollama_host, 
        groq_api_key=groq_api_key
    )


if __name__ == "__main__":
    build_ui()
