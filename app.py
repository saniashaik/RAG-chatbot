import streamlit as st
import tempfile, os, time
from ingest import ingest_pdf
from RAG_chain import build_chain

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LUMINA · Document Intelligence",
    page_icon="🔍",
    layout="wide",
)

# ── Custom CSS — Classified Terminal Aesthetic ─────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Space+Mono:ital,wght@0,400;0,700;1,400&display=swap');

/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #080a0e !important;
    color: #c8a96e !important;
    font-family: 'Share Tech Mono', monospace !important;
}

[data-testid="stAppViewContainer"] {
    background-image:
        repeating-linear-gradient(
            0deg,
            transparent,
            transparent 2px,
            rgba(200,169,110,0.015) 2px,
            rgba(200,169,110,0.015) 4px
        ) !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0b0d12 !important;
    border-right: 1px solid rgba(200,169,110,0.2) !important;
    padding-top: 2rem !important;
}

[data-testid="stSidebar"]::before {
    content: "▌LUMINA SYS v2.1▐";
    display: block;
    font-family: 'Orbitron', monospace;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    color: rgba(200,169,110,0.4);
    text-align: center;
    padding: 0 1rem 1.5rem;
    border-bottom: 1px solid rgba(200,169,110,0.12);
    margin-bottom: 1.5rem;
}

/* ── Sidebar widgets ── */
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    font-family: 'Share Tech Mono', monospace !important;
    color: #c8a96e !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.08em !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    border: 1px dashed rgba(200,169,110,0.3) !important;
    border-radius: 4px !important;
    background: rgba(200,169,110,0.03) !important;
    padding: 0.5rem !important;
}

/* ── File uploader drag area ── */
[data-testid="stFileUploaderDropzone"] {
    background: rgba(200,169,110,0.04) !important;
    border: 1px dashed rgba(200,169,110,0.25) !important;
    border-radius: 4px !important;
}

/* ── Buttons ── */
[data-testid="stButton"] > button {
    width: 100% !important;
    background: transparent !important;
    border: 1px solid #c8a96e !important;
    color: #c8a96e !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.65rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.25em !important;
    padding: 0.6rem 1rem !important;
    border-radius: 2px !important;
    text-transform: uppercase !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
    position: relative !important;
    overflow: hidden !important;
}

[data-testid="stButton"] > button:hover {
    background: rgba(200,169,110,0.12) !important;
    box-shadow: 0 0 20px rgba(200,169,110,0.2), inset 0 0 20px rgba(200,169,110,0.05) !important;
}

[data-testid="stButton"] > button:active {
    background: rgba(200,169,110,0.2) !important;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 0.25rem 0 !important;
}

[data-testid="stChatMessageContent"] {
    font-family: 'Space Mono', monospace !important;
    font-size: 0.82rem !important;
    line-height: 1.7 !important;
    color: #d4b97a !important;
}

/* User message bubble */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
    background: rgba(200,169,110,0.07) !important;
    border-left: 2px solid #c8a96e !important;
    padding: 0.75rem 1rem !important;
    border-radius: 0 4px 4px 0 !important;
    color: #e8c98e !important;
}

/* Assistant message bubble */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageContent"] {
    background: rgba(100,180,255,0.04) !important;
    border-left: 2px solid rgba(100,200,255,0.4) !important;
    padding: 0.75rem 1rem !important;
    border-radius: 0 4px 4px 0 !important;
    color: #b8d4e8 !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] {
    background: #0b0d12 !important;
    border-top: 1px solid rgba(200,169,110,0.2) !important;
    padding: 1rem !important;
}

[data-testid="stChatInput"] textarea {
    background: rgba(200,169,110,0.04) !important;
    border: 1px solid rgba(200,169,110,0.25) !important;
    border-radius: 3px !important;
    color: #c8a96e !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.82rem !important;
    caret-color: #c8a96e !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: rgba(200,169,110,0.3) !important;
}

[data-testid="stChatInput"] textarea:focus {
    border-color: rgba(200,169,110,0.6) !important;
    box-shadow: 0 0 0 1px rgba(200,169,110,0.15) !important;
    outline: none !important;
}

/* ── Spinner ── */
[data-testid="stSpinner"] {
    color: #c8a96e !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.75rem !important;
}

/* ── Success / warning alerts ── */
[data-testid="stAlert"] {
    background: rgba(200,169,110,0.06) !important;
    border: 1px solid rgba(200,169,110,0.3) !important;
    border-radius: 3px !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.75rem !important;
    color: #c8a96e !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #080a0e; }
::-webkit-scrollbar-thumb { background: rgba(200,169,110,0.25); border-radius: 2px; }
::-webkit-scrollbar-thumb:hover { background: rgba(200,169,110,0.5); }

/* ── Avatar icons override ── */
[data-testid="stChatMessageAvatarUser"],
[data-testid="stChatMessageAvatarAssistant"] {
    background: transparent !important;
    border: 1px solid rgba(200,169,110,0.3) !important;
    border-radius: 2px !important;
}
</style>
""", unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="
    padding: 2rem 0 1.5rem;
    border-bottom: 1px solid rgba(200,169,110,0.15);
    margin-bottom: 1.5rem;
">
    <div style="
        font-family: 'Orbitron', monospace;
        font-size: 1.6rem;
        font-weight: 900;
        letter-spacing: 0.15em;
        color: #c8a96e;
        text-shadow: 0 0 30px rgba(200,169,110,0.3);
    ">◈ LUMINA</div>
    <div style="
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.7rem;
        letter-spacing: 0.35em;
        color: rgba(200,169,110,0.45);
        margin-top: 0.3rem;
        text-transform: uppercase;
    ">Operational Research · Analysis · Classification · Logic Engine</div>
    <div style="
        display: flex;
        gap: 1.5rem;
        margin-top: 0.8rem;
    ">
        <span style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;color:rgba(200,169,110,0.35);letter-spacing:0.1em;">
            STATUS: <span style="color:#6ef07c;">● ONLINE</span>
        </span>
        <span style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;color:rgba(200,169,110,0.35);letter-spacing:0.1em;">
            ENCRYPTION: AES-256
        </span>
        <span style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;color:rgba(200,169,110,0.35);letter-spacing:0.1em;">
            SESSION: ACTIVE
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Session state ───────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chain" not in st.session_state:
    st.session_state.chain = None
if "doc_name" not in st.session_state:
    st.session_state.doc_name = None

# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="
        font-family:'Orbitron',monospace;
        font-size:0.6rem;
        font-weight:700;
        letter-spacing:0.2em;
        color:rgba(200,169,110,0.5);
        text-transform:uppercase;
        margin-bottom:1rem;
    ">▸ Document Intake</div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader("LOAD FILE  [PDF]", type="pdf", label_visibility="visible")

    if uploaded:
        st.markdown(f"""
        <div style="
            font-family:'Share Tech Mono',monospace;
            font-size:0.68rem;
            color:rgba(200,169,110,0.5);
            padding:0.5rem 0;
            letter-spacing:0.05em;
        ">
            ▸ FILE: {uploaded.name}<br>
            ▸ SIZE: {uploaded.size / 1024:.1f} KB
        </div>
        """, unsafe_allow_html=True)

        if st.button("⬡  INGEST DOCUMENT"):
            with st.spinner("[ PARSING · CHUNKING · INDEXING ]"):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as f:
                    f.write(uploaded.getvalue())
                    tmp_path = f.name
                ingest_pdf(tmp_path)
                st.session_state.chain = build_chain()
                st.session_state.doc_name = uploaded.name
                st.session_state.messages = []
                os.unlink(tmp_path)
            st.success("▸ DOCUMENT INDEXED · READY")

    # ── Status panel ──
    st.markdown("""<div style="margin-top:2rem;border-top:1px solid rgba(200,169,110,0.1);padding-top:1.5rem;">""",
                unsafe_allow_html=True)

    status_color = "#6ef07c" if st.session_state.chain else "#ff4d4d"
    status_text  = "LOADED" if st.session_state.chain else "AWAITING"
    doc_display  = st.session_state.doc_name or "—"

    st.markdown(f"""
    <div style="font-family:'Share Tech Mono',monospace;font-size:0.68rem;line-height:2;color:rgba(200,169,110,0.5);">
        <div>VECTOR DB &nbsp;· <span style="color:{status_color};">{status_text}</span></div>
        <div>DOC &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;· <span style="color:#c8a96e;font-size:0.6rem;">{doc_display[:28]}</span></div>
        <div>QUERIES &nbsp;· <span style="color:#c8a96e;">{len(st.session_state.messages) // 2}</span></div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.chain and st.button("⬡  CLEAR SESSION"):
        st.session_state.messages = []
        st.session_state.chain    = None
        st.session_state.doc_name = None
        st.rerun()

# ── Empty state ─────────────────────────────────────────────────────────────────
if not st.session_state.chain and not st.session_state.messages:
    st.markdown("""
    <div style="
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:center;
        padding: 5rem 2rem;
        gap: 1rem;
        opacity: 0.4;
    ">
        <div style="
            font-family:'Orbitron',monospace;
            font-size:3rem;
            color:#c8a96e;
            line-height:1;
        ">◈</div>
        <div style="
            font-family:'Share Tech Mono',monospace;
            font-size:0.75rem;
            letter-spacing:0.3em;
            color:#c8a96e;
            text-transform:uppercase;
        ">Awaiting Document Upload</div>
        <div style="
            font-family:'Share Tech Mono',monospace;
            font-size:0.65rem;
            letter-spacing:0.1em;
            color:rgba(200,169,110,0.6);
        ">Load a PDF via the sidebar panel to begin analysis</div>
    </div>
    """, unsafe_allow_html=True)

# ── Chat history ────────────────────────────────────────────────────────────────
for i, msg in enumerate(st.session_state.messages):
    prefix = "▸ QUERY" if msg["role"] == "user" else "◈ LUMINA"
    with st.chat_message(msg["role"]):
        st.markdown(f"""
        <div style="
            font-family:'Share Tech Mono',monospace;
            font-size:0.6rem;
            letter-spacing:0.2em;
            color:rgba(200,169,110,0.35);
            margin-bottom:0.3rem;
        ">{prefix} · MSG-{i+1:03d}</div>
        """, unsafe_allow_html=True)
        st.write(msg["content"])

# ── Chat input ──────────────────────────────────────────────────────────────────
if question := st.chat_input("QUERY THE DOCUMENT  ›"):
    if st.session_state.chain is None:
        st.warning("▸ NO DOCUMENT LOADED · Upload and ingest a PDF first.")
    else:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown("""
            <div style="
                font-family:'Share Tech Mono',monospace;
                font-size:0.6rem;
                letter-spacing:0.2em;
                color:rgba(200,169,110,0.35);
                margin-bottom:0.3rem;
            ">▸ QUERY RECEIVED</div>
            """, unsafe_allow_html=True)
            st.write(question)

        with st.chat_message("assistant"):
            st.markdown("""
            <div style="
                font-family:'Share Tech Mono',monospace;
                font-size:0.6rem;
                letter-spacing:0.2em;
                color:rgba(100,200,255,0.4);
                margin-bottom:0.3rem;
            ">◈ LUMINA · PROCESSING</div>
            """, unsafe_allow_html=True)
            with st.spinner("[ RETRIEVING · REASONING · COMPILING ]"):
                answer = st.session_state.chain.invoke(question)
            st.write(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})
        