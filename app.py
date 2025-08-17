import streamlit as st
import PyPDF2
from ai_summary import summarize_text_plain, detect_key_points, answer_question_cloud

st.set_page_config(page_title="Contract AI Assistant", page_icon="📜", layout="wide")

# ------------------ CUSTOM CSS ------------------ #
st.markdown("""
<style>
/* Background */
.stApp {
    background: linear-gradient(135deg, #1f1c2c, #928DAB);
    font-family: 'Segoe UI', sans-serif;
    color: #EAEAEA;
}

/* Header */
.header {
    text-align: center;
    padding: 2rem 1rem;
}
.header h1 {
    font-size: 3.2rem;
    font-weight: 800;
    color: #00F5FF;
    text-shadow: 0 0 15px #00F5FF, 0 0 40px #0099FF;
    margin: 0;
}
.header p {
    font-size: 1.1rem;
    color: #D0D8E2;
    margin-top: 0.6rem;
}

/* Card */
.card {
    background: rgba(255, 255, 255, 0.07);
    border-radius: 18px;
    padding: 1.5rem;
    margin: 1rem 0;
    box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    backdrop-filter: blur(10px);
    transition: all 0.3s ease-in-out;
}
.card:hover {
    transform: scale(1.01);
    box-shadow: 0 0 25px rgba(0,245,255,0.4);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg,#00F5FF,#008CFF) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.7rem 2rem !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    box-shadow: 0 0 15px rgba(0,229,255,0.5);
    transition: all 0.25s ease-in-out;
}
.stButton > button:hover {
    transform: scale(1.06);
    box-shadow: 0 0 25px #00F5FF;
}

/* Section titles */
h2 {
    color: #00F5FF !important;
    font-weight: 700 !important;
    border-left: 4px solid #00F5FF;
    padding-left: 0.6rem;
    margin-top: 1.5rem;
}

/* Result box */
.result-box {
    background: rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 1rem;
    margin-top: 0.8rem;
    max-height: 320px;
    overflow-y: auto;
    color: #F0F4F8;
    line-height: 1.55;
    box-shadow: inset 0 0 10px rgba(0,229,255,0.25);
    font-size: 0.95rem;
}

/* File uploader + textarea */
.stFileUploader, .stTextArea {
    border-radius: 12px !important;
    background: rgba(255,255,255,0.05) !important;
}

/* Footer */
.footer {
    text-align: center;
    margin-top: 2.5rem;
    font-size: 0.9rem;
    color: #B0BEC5;
}
</style>
""", unsafe_allow_html=True)

# ------------------ HEADER ------------------ #
st.markdown('<div class="header"><h1>📜 Contract AI Assistant</h1><p>Simplify, analyze, and ask questions — all in one place.</p></div>', unsafe_allow_html=True)

# ------------------ INPUT ------------------ #
st.markdown('<div class="card">', unsafe_allow_html=True)
input_option = st.radio("📥 Choose input method:", ["Paste Text", "Upload File"], horizontal=True)
contract_text = ""

if input_option == "Paste Text":
    contract_text = st.text_area("✍️ Paste your contract text here:", height=180)
else:
    uploaded_file = st.file_uploader("📂 Upload contract (.txt or .pdf)", type=["txt", "pdf"])
    if uploaded_file:
        if uploaded_file.type == "application/pdf":
            reader = PyPDF2.PdfReader(uploaded_file)
            contract_text = "".join([page.extract_text() + "\n" for page in reader.pages])
        else:
            contract_text = uploaded_file.read().decode("utf-8")
st.markdown('</div>', unsafe_allow_html=True)

# ------------------ STATE ------------------ #
if "summary" not in st.session_state: st.session_state.summary = ""
if "clauses" not in st.session_state: st.session_state.clauses = []
if "risks" not in st.session_state: st.session_state.risks = []

# ------------------ ANALYZE ------------------ #
if st.button("🚀 Analyze Contract"):
    if not contract_text.strip():
        st.error("⚠️ Please enter or upload contract text.")
    else:
        with st.spinner("🔎 Analyzing your contract..."):
            st.session_state.summary = summarize_text_plain(contract_text)
            st.session_state.clauses, st.session_state.risks = detect_key_points(contract_text)
            st.success("✅ Done! Scroll down to see results.")

# ------------------ RESULTS ------------------ #
if st.session_state.summary:
    # Summary
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("## 📄 Simplified Summary")
    st.markdown(f'<div class="result-box">{st.session_state.summary}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Clauses + Risks
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("## 📑 Key Clauses")
        if st.session_state.clauses:
            for c in st.session_state.clauses: st.success("✔️ " + c)
        else: st.info("No clauses detected.")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("## ⚠️ Potential Risks")
        if st.session_state.risks:
            for r in st.session_state.risks: st.error("⚡ " + r)
        else: st.info("No risks detected.")
        st.markdown('</div>', unsafe_allow_html=True)

    # Q&A
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("## ❓ Ask a Question")
    question = st.text_input("What do you want to know about this contract?")
    if st.button("💬 Get Answer"):
        if question.strip():
            with st.spinner("💡 Thinking..."):
                answer, score = answer_question_cloud(question, st.session_state.summary)
                st.markdown(f"**Answer:** {answer}")
                st.markdown(f"**Confidence:** {score*100:.2f}%")
                if score < 0.65:
                    st.warning("⚠️ Low confidence — please confirm with a legal advisor.")
    st.markdown('</div>', unsafe_allow_html=True)

# ------------------ FOOTER ------------------ #
st.markdown('<p class="footer">⚡ Designed by DATAFLY TEAM...... | Professional AI Contract Assistant</p>', unsafe_allow_html=True)
