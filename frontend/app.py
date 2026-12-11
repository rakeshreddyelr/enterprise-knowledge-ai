
import os
import requests
import streamlit as st


# ==================================================
# CONFIGURATION
# ==================================================

API_URL = st.secrets.get(
    "BACKEND_URL",
    os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
).rstrip("/")

st.set_page_config(
    page_title="Knowledge AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* ---------- GLOBAL ---------- */

.stApp {
    background: #F7F8FC;
    color: #172033;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

p, label, li {
    color: #344054;
}

/* ---------- SIDEBAR ---------- */

[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #253047;
}

[data-testid="stSidebar"] > div:first-child {
    background: #111827;
}

[data-testid="stSidebar"] * {
    color: #E5E7EB;
}

[data-testid="stSidebar"] hr {
    border-color: #334155;
}

.sidebar-brand {
    font-size: 23px;
    font-weight: 750;
    color: #FFFFFF !important;
    letter-spacing: -0.6px;
    margin-bottom: 2px;
}

.sidebar-caption {
    color: #94A3B8 !important;
    font-size: 13px;
    margin-bottom: 20px;
}

.sidebar-section {
    color: #FFFFFF !important;
    font-size: 14px;
    font-weight: 650;
    margin-top: 12px;
    margin-bottom: 10px;
}

/* ---------- SIDEBAR BUTTONS ---------- */

[data-testid="stSidebar"] .stButton > button {
    background: #4361EE;
    color: white !important;
    border: none;
    border-radius: 9px;
    min-height: 42px;
    font-weight: 600;
    transition: 0.2s ease;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: #3451D1;
    border: none;
}

/* ---------- SIDEBAR UPLOADER ---------- */

[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: #1F2937;
    border: 1px dashed #475569;
    border-radius: 10px;
    padding: 12px;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background: #374151;
    color: white !important;
}

/* ---------- MAIN HEADER ---------- */

.main-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 6px;
}

.main-title {
    font-size: 30px;
    font-weight: 750;
    color: #172033 !important;
    letter-spacing: -1px;
}

.main-subtitle {
    color: #667085 !important;
    font-size: 14px;
    margin-bottom: 25px;
}

/* ---------- STATUS ---------- */

.status-pill {
    display: inline-block;
    padding: 7px 13px;
    background: #E9F8EF;
    color: #16834A !important;
    border: 1px solid #C9EED7;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 650;
}

/* ---------- METRIC CARDS ---------- */

.metric-card {
    background: #FFFFFF;
    border: 1px solid #E8EBF2;
    border-radius: 12px;
    padding: 17px 18px;
    min-height: 92px;
}

.metric-label {
    color: #667085 !important;
    font-size: 12px;
    font-weight: 550;
}

.metric-value {
    color: #172033 !important;
    font-size: 24px;
    font-weight: 750;
    margin-top: 5px;
}

/* ---------- WELCOME CARD ---------- */

.welcome-card {
    background: linear-gradient(
        120deg,
        #172554 0%,
        #253D79 100%
    );
    padding: 32px;
    border-radius: 17px;
    margin-top: 20px;
    margin-bottom: 25px;
}

.welcome-title {
    color: #FFFFFF !important;
    font-size: 27px;
    font-weight: 750;
    margin-bottom: 9px;
}

.welcome-description {
    color: #D6E2FF !important;
    font-size: 14px;
    line-height: 1.7;
}

/* ---------- CHAT ---------- */

[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 1px solid #E9ECF3;
    border-radius: 13px;
    padding: 15px 18px;
    margin-bottom: 12px;
}

[data-testid="stChatMessage"] p {
    color: #253047;
    line-height: 1.75;
}


/* ---------- CHAT INPUT ---------- */

[data-testid="stChatInput"] {
    background: #FFFFFF;
    border: 1px solid #DCE2EC;
    border-radius: 14px;
}

[data-testid="stChatInput"] textarea {
    color: #DCE2EC !important;
}

/* ---------- NORMAL BUTTONS ---------- */

.stButton > button {
    border-radius: 9px;
    border: 1px solid #E1E6EF;
    min-height: 43px;
    font-weight: 550;
    color: #344054;
    background: #FFFFFF;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #4361EE;
    color: #3451D1;
}

/* ---------- EXPANDER ---------- */

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E6EAF1;
    border-radius: 10px;
}

/* ---------- TEXT INPUT ---------- */

.stTextInput input {
    border-radius: 9px;
}

/* ---------- HIDE STREAMLIT BRANDING ---------- */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SESSION STATE
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "uploaded_documents" not in st.session_state:
    st.session_state.uploaded_documents = []

if "uploaded_ids" not in st.session_state:
    st.session_state.uploaded_ids = set()

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_backend_status():

    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=3
        )

        return response.ok

    except requests.RequestException:
        return False


def upload_document(uploaded_file):

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type
        )
    }

    response = requests.post(
        f"{API_URL}/documents/upload",
        files=files,
        timeout=180
    )

    response.raise_for_status()

    return response.json()


def generate_embeddings():

    response = requests.post(
        f"{API_URL}/rag/generate-embeddings",
        timeout=600
    )

    response.raise_for_status()

    return response.json()


def ask_question(question, top_k):

    response = requests.post(
        f"{API_URL}/rag/agentic-ask",
        json={
            "question": question,
            "top_k": top_k
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()


def display_sources(sources):

    if not sources:
        return

    with st.expander(
        f"View sources ({len(sources)})",
        expanded=False
    ):

        for source in sources:

            filename = source.get(
                "filename",
                "Unknown document"
            )

            page = source.get("page_number")

            page_label = (
                f"Page {page}"
                if page is not None
                else "Page unavailable"
            )

            similarity = source.get(
                "similarity_score"
            )

            st.markdown(
                f"**{filename}**"
            )

            st.caption(
                f"{page_label}  ·  "
                f"Similarity: {similarity}"
            )

            st.divider()


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        '<div class="sidebar-brand">🧠 Knowledge AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-caption">'
        'Agentic Enterprise Knowledge Assistant'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">'
        'DOCUMENT MANAGEMENT'
        '</div>',
        unsafe_allow_html=True
    )

    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX or TXT",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help="Maximum file size: 20 MB per file."
    )

    if st.button(
        "↑  Upload documents",
        use_container_width=True
    ):

        if not uploaded_files:

            st.warning("Select at least one document.")

        else:

            success_count = 0

            for uploaded_file in uploaded_files:

                file_id = (
                    uploaded_file.name,
                    len(uploaded_file.getvalue())
                )

                if file_id in st.session_state.uploaded_ids:

                    continue

                try:

                    with st.spinner(
                        f"Uploading {uploaded_file.name}..."
                    ):

                        result = upload_document(
                            uploaded_file
                        )

                    st.session_state.uploaded_documents.append(
                        result
                    )

                    st.session_state.uploaded_ids.add(
                        file_id
                    )

                    success_count += 1

                except requests.RequestException as error:

                    st.error(
                        f"Failed: {uploaded_file.name}. {error}"
                    )

            if success_count:

                st.success(
                    f"{success_count} document(s) uploaded."
                )

            elif uploaded_files:

                st.info("These documents have already been uploaded in this session.")

    st.divider()

    st.markdown(
        '<div class="sidebar-section">'
        'KNOWLEDGE PROCESSING'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Generate vector embeddings for your uploaded documents."
    )

    if st.button(
        "Generate embeddings",
        use_container_width=True
    ):

        try:

            with st.spinner("Processing document chunks..."):

                result = generate_embeddings()

            st.success(
                f"{result.get('total_processed', 0)} chunks processed."
            )

        except requests.RequestException as error:

            st.error(f"Processing failed: {error}")

    st.divider()

    st.markdown(
        '<div class="sidebar-section">'
        'SEARCH CONFIGURATION'
        '</div>',
        unsafe_allow_html=True
    )

    top_k = st.slider(
        "Retrieved chunks (Top-K)",
        min_value=1,
        max_value=10,
        value=5
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">'
        'YOUR DOCUMENTS'
        '</div>',
        unsafe_allow_html=True
    )

    if st.session_state.uploaded_documents:

        for document in st.session_state.uploaded_documents:

            st.markdown(
                f"📄 {document['filename']}"
            )

    else:

        st.caption("No documents uploaded yet.")

    st.divider()

    if st.button(
        "Clear conversation",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

    st.markdown(
        """
        <div style="
            margin-top:25px;
            color:#94A3B8;
            font-size:11px;
            text-align:center;
        ">
            POWERED BY FASTAPI · LANGCHAIN · GROQ
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# MAIN HEADER
# ==================================================

backend_online = get_backend_status()

header_col, status_col = st.columns(
    [4, 1]
)

with header_col:

    st.markdown(
        '<div class="main-title">'
        'Enterprise Knowledge AI'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subtitle">'
        'Your intelligent assistant for enterprise knowledge.'
        '</div>',
        unsafe_allow_html=True
    )

with status_col:

    if backend_online:

        st.markdown(
            '<div class="status-pill">'
            '●  System online'
            '</div>',
            unsafe_allow_html=True
        )

    else:

        st.error("Backend offline")


# ==================================================
# METRICS
# ==================================================

metric1, metric2, metric3 = st.columns(3)

with metric1:

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">UPLOADED DOCUMENTS</div>
            <div class="metric-value">
                {len(st.session_state.uploaded_documents)}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with metric2:

    st.markdown(
        """
        <div class="metric-card">
            <div class="metric-label">SUPPORTED FORMATS</div>
            <div class="metric-value">PDF · DOCX · TXT</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with metric3:

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">RETRIEVAL CONFIGURATION</div>
            <div class="metric-value">Top {top_k}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


st.write("")


# ==================================================
# WELCOME SECTION
# ==================================================

if not st.session_state.messages:

    st.markdown(
        """
        <div class="welcome-card">
            <div class="welcome-title">
                Your knowledge. One conversation away.
            </div>
            <div class="welcome-description">
                Upload your enterprise documents and ask questions
                in natural language. Get relevant answers backed
                by your own knowledge base.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### What would you like to know?")

    st.caption(
        "Select a suggested question or type your own."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Laptop replacement policy  →",
            use_container_width=True
        ):

            st.session_state.pending_question = (
                "What is the laptop replacement policy?"
            )

            st.rerun()

        if st.button(
            "Summarize a document  →",
            use_container_width=True
        ):

            st.session_state.pending_question = (
                "Summarize the uploaded document."
            )

            st.rerun()

    with col2:

        if st.button(
            "Employee leave policies  →",
            use_container_width=True
        ):

            st.session_state.pending_question = (
                "What are the employee leave policies?"
            )

            st.rerun()

        if st.button(
            "Important procedures  →",
            use_container_width=True
        ):

            st.session_state.pending_question = (
                "Explain the important procedures."
            )

            st.rerun()


# ==================================================
# CHAT HISTORY
# ==================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_sources(
                message.get("sources", [])
            )


# ==================================================
# CHAT INPUT
# ==================================================

question = st.chat_input(
    "Ask a question about your uploaded documents..."
)

if not question:

    question = st.session_state.pending_question

    st.session_state.pending_question = None


# ==================================================
# PROCESS QUESTION
# ==================================================

if question:

    st.session_state.messages.append({

        "role": "user",

        "content": question

    })

    with st.chat_message("user"):

        st.markdown(question)

    with st.chat_message("assistant"):

        if not backend_online:

            st.error(
                "Backend is unavailable. Please start FastAPI."
            )

        else:

            try:

                with st.spinner(
                    "Searching your knowledge base..."
                ):

                    result = ask_question(
                        question,
                        top_k
                    )

                answer = result.get(
                    "answer",
                    "No answer returned."
                )

                sources = result.get(
                    "sources",
                    []
                )

                retrieval_attempts = result.get("retrieval_attempts",1)

                st.markdown(answer)
                st.caption(f"Agentic RAG | Retrieval attempts: {retrieval_attempts}")

                display_sources(sources)

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer,

                    "sources": sources

                })

            except requests.RequestException as error:

                error_message = (
                    f"Unable to process your question: {error}"
                )

                st.error(error_message)

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": error_message,

                    "sources": []

                })
