import streamlit as st
import requests
import datetime

# ─── Page Config ────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Code Generator Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Import Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Header gradient ── */
.main-header {
    background: linear-gradient(135deg, #7C3AED 0%, #2563EB 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.8rem;
    font-weight: 800;
    letter-spacing: -1px;
    margin-bottom: 0;
}
.sub-header {
    color: #94A3B8;
    font-size: 1.05rem;
    margin-top: -8px;
    margin-bottom: 24px;
}

/* ── Primary button ── */
div.stButton > button {
    width: 100%;
    border: none;
    border-radius: 10px;
    padding: 0.7rem 1.5rem;
    font-weight: 600;
    font-size: 1rem;
    background: linear-gradient(135deg, #7C3AED 0%, #2563EB 100%);
    color: #FFFFFF;
    transition: all 0.25s ease;
    box-shadow: 0 4px 14px rgba(124, 58, 237, 0.35);
}
div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(124, 58, 237, 0.5);
    color: #FFFFFF;
}

/* ── Code block styling ── */
pre {
    border-radius: 10px !important;
    border: 1px solid #334155 !important;
}

/* ── Sidebar polish ── */
section[data-testid="stSidebar"] {
    background: #1E293B;
    border-right: 1px solid #334155;
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stRadio label {
    color: #CBD5E1;
}

/* ── History card ── */
.history-card {
    background: #1E293B;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 12px;
}
.history-prompt {
    color: #A78BFA;
    font-weight: 600;
    font-size: 0.95rem;
}
.history-lang {
    color: #64748B;
    font-size: 0.8rem;
}

/* ── Stat card (top row) ── */
.stat-card {
    background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 20px 24px;
    text-align: center;
}
.stat-number {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #7C3AED 0%, #2563EB 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.stat-label {
    color: #94A3B8;
    font-size: 0.85rem;
    margin-top: 4px;
}

/* ── Copy button ── */
.copy-btn {
    display: inline-block;
    background: #334155;
    color: #E2E8F0;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 6px 18px;
    font-size: 0.85rem;
    cursor: pointer;
    transition: all 0.2s;
}
.copy-btn:hover {
    background: #475569;
}
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ─────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []

# ─── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")

    language = st.selectbox(
        "🌐 Programming Language",
        ("Python", "C", "C++", "Java", "JavaScript"),
        index=0,
    )

    explain = st.toggle("💡 Explain Code", value=False)

    st.markdown("---")
    st.markdown("## 📋 Prompt Templates")

    templates = {
        "✏️ Custom (Write your own)": "",
        "🔐 Login Page": "Create a responsive, modern login page with email and password fields, a 'Remember Me' checkbox, and a submit button. Center everything on the page with a card-style layout.",
        "📦 CRUD REST API": "Create a complete RESTful CRUD API for managing a 'products' resource (id, name, price, description). Include GET all, GET by id, POST, PUT, DELETE endpoints with proper error handling.",
        "🧭 Responsive Navbar": "Create a responsive navigation bar with a logo on the left, navigation links in the center, and a profile button on the right. Include a hamburger menu for mobile view.",
        "📊 Dashboard Layout": "Create a modern analytics dashboard layout with a sidebar navigation, header with search bar, stats cards row, and a main content area with a data table.",
        "🔍 Search Component": "Create a search component with autocomplete suggestions dropdown, debounced input, and keyboard navigation support.",
    }
    selected_template = st.selectbox("Choose a template", list(templates.keys()))

    st.markdown("---")
    st.markdown("### 🧠 Model Info")
    st.caption("**Model:** Qwen2.5-Coder-0.5B-Instruct")
    st.caption("Runs locally via Hugging Face 🤗")
    st.caption("First request downloads the model (~1 GB)")

    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()


# ─── Main Content ───────────────────────────────────────────────
st.markdown('<p class="main-header">🤖 AI Code Generator</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Describe what you want to build and get production-ready code instantly.</p>', unsafe_allow_html=True)

# ── Stats Row ──
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-number">{len(st.session_state.history)}</div>
        <div class="stat-label">Generations</div>
    </div>""", unsafe_allow_html=True)
with col2:
    langs_used = len(set(h["language"] for h in st.session_state.history)) if st.session_state.history else 0
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-number">{langs_used}</div>
        <div class="stat-label">Languages Used</div>
    </div>""", unsafe_allow_html=True)
with col3:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">5</div>
        <div class="stat-label">Supported Languages</div>
    </div>""", unsafe_allow_html=True)

st.markdown("")  # spacer

# ── Prompt Input ──
user_prompt = st.text_area(
    "💬 What do you want to build?",
    value=templates[selected_template],
    height=140,
    placeholder="e.g. Create a login page in Node.js with email and password...",
)

API_URL = "http://localhost:8000/generate-code"

generate_clicked = st.button("🚀 Generate Code")

if generate_clicked:
    if not user_prompt.strip():
        st.warning("⚠️ Please enter a prompt first.")
    else:
        with st.spinner("⏳ Generating code... (first request downloads the model, please wait)"):
            try:
                resp = requests.post(
                    API_URL,
                    json={"prompt": user_prompt, "language": language, "explain": explain},
                    timeout=300,
                )
                resp.raise_for_status()
                generated = resp.json()["generated_code"]

                st.session_state.history.append({
                    "prompt": user_prompt,
                    "language": language,
                    "code": generated,
                    "explain": explain,
                    "time": datetime.datetime.now().strftime("%I:%M %p"),
                })
                st.rerun()

            except requests.exceptions.ConnectionError:
                st.error("🔴 **Connection Error:** Could not connect to backend.\n\nMake sure the FastAPI server is running:\n```\nuvicorn backend.main:app --reload\n```")
            except requests.exceptions.Timeout:
                st.error("🔴 **Timeout:** The model took too long to respond. Try a simpler prompt.")
            except requests.exceptions.HTTPError as e:
                st.error(f"🔴 **Server Error ({e.response.status_code}):** {e.response.text}")
            except Exception as e:
                st.error(f"🔴 **Unexpected Error:** {str(e)}")

# ─── Display Latest Result ──────────────────────────────────────
if st.session_state.history:
    latest = st.session_state.history[-1]

    st.markdown("---")
    st.subheader(f"✅ Generated {latest['language']} Code")

    # Language mapping for syntax highlighting & file extensions
    lang_map = {
        "Python": ("python", "py"),
        "C": ("c", "c"),
        "C++": ("cpp", "cpp"),
        "Java": ("java", "java"),
        "JavaScript": ("javascript", "js"),
    }
    syntax_lang, file_ext = lang_map.get(latest["language"], ("text", "txt"))

    if latest["explain"]:
        st.markdown(latest["code"])
    else:
        st.code(latest["code"], language=syntax_lang)

    # Action buttons row
    btn_col1, btn_col2, btn_col3 = st.columns(3)
    with btn_col1:
        st.download_button(
            label="💾 Download Code",
            data=latest["code"],
            file_name=f"generated_code.{file_ext}",
            mime="text/plain",
        )
    with btn_col2:
        # Copy to clipboard via Streamlit component
        if st.button("📋 Copy to Clipboard"):
            st.code(latest["code"], language=syntax_lang)
            st.toast("✅ Code displayed — use Ctrl+A then Ctrl+C in the code block to copy!", icon="📋")
    with btn_col3:
        st.markdown(f"<small style='color:#64748B;'>Generated at {latest.get('time', '-')}</small>", unsafe_allow_html=True)


# ─── Chat History ────────────────────────────────────────────────
if st.session_state.history:
    st.markdown("---")
    st.subheader("🕰️ Chat History")

    for idx, item in enumerate(reversed(st.session_state.history)):
        with st.expander(f"**{item['language']}** — _{item['prompt'][:80]}{'...' if len(item['prompt']) > 80 else ''}_  •  {item.get('time', '')}"):
            lang_key = {
                "Python": "python", "C": "c",
                "C++": "cpp", "Java": "java", "JavaScript": "javascript",
            }.get(item["language"], "text")

            if item["explain"]:
                st.markdown(item["code"])
            else:
                st.code(item["code"], language=lang_key)

            ext = {"Python": "py", "C": "c", "C++": "cpp", "Java": "java", "JavaScript": "js"}.get(item["language"], "txt")
            st.download_button(
                label="💾 Download",
                data=item["code"],
                file_name=f"generated_{idx}.{ext}",
                mime="text/plain",
                key=f"dl_{idx}",
            )
