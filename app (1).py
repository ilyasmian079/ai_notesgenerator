"""
AI Exam Paper Generator for Teachers
A production-ready Streamlit app powered by Groq API (LLaMA 3)
"""

import os
import json
import re
import streamlit as st
from groq import Groq

# ──────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Exam Paper Generator",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Custom CSS — Refined Academic Dark Theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Source+Sans+3:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root Variables ── */
:root {
    --bg-deep:    #0d1117;
    --bg-card:    #161b22;
    --bg-input:   #1c2330;
    --border:     #30363d;
    --border-accent: #3d6b9e;
    --gold:       #d4a843;
    --gold-light: #e8c56e;
    --teal:       #3ecfcf;
    --text-main:  #e6edf3;
    --text-muted: #8b949e;
    --text-dim:   #6e7681;
    --mcq-accent:   #58a6ff;
    --short-accent: #3fb950;
    --long-accent:  #d2a8ff;
    --bloom-bg:   #21262d;
}

/* ── Global Reset ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--bg-deep) !important;
    font-family: 'Source Sans 3', sans-serif;
    color: var(--text-main);
}

[data-testid="stSidebar"] {
    background-color: var(--bg-card) !important;
    border-right: 1px solid var(--border);
}

/* ── Sidebar Styling ── */
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] .stNumberInput label,
[data-testid="stSidebar"] .stTextArea label {
    color: var(--text-muted) !important;
    font-family: 'Source Sans 3', sans-serif;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] select,
[data-testid="stSidebar"] [data-baseweb="select"] {
    background-color: var(--bg-input) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-main) !important;
    border-radius: 6px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"]:focus-within {
    border-color: var(--border-accent) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1a3a5c, #24527a) !important;
    color: var(--gold-light) !important;
    border: 1px solid var(--border-accent) !important;
    border-radius: 8px !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    letter-spacing: 0.05em !important;
    padding: 0.6rem 1.4rem !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #24527a, #2d6898) !important;
    border-color: var(--gold) !important;
    box-shadow: 0 0 18px rgba(212, 168, 67, 0.2) !important;
    transform: translateY(-1px) !important;
}

/* ── Download Button ── */
.stDownloadButton > button {
    background: linear-gradient(135deg, #1a3d1a, #234f23) !important;
    color: #7ee87e !important;
    border: 1px solid #3fb950 !important;
    border-radius: 8px !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 600 !important;
    width: 100% !important;
}

/* ── Hero Header ── */
.hero-header {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 2rem;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.8rem;
    font-weight: 700;
    color: var(--gold);
    letter-spacing: -0.01em;
    margin: 0;
    line-height: 1.1;
}
.hero-subtitle {
    font-family: 'Source Sans 3', sans-serif;
    color: var(--text-muted);
    font-size: 1rem;
    margin-top: 0.5rem;
    font-weight: 300;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.hero-rule {
    display: inline-block;
    width: 60px;
    height: 2px;
    background: var(--gold);
    margin: 1rem auto 0;
}

/* ── Section Headers ── */
.section-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin: 2rem 0 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border);
}
.section-icon {
    font-size: 1.4rem;
}
.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.35rem;
    font-weight: 600;
    margin: 0;
}
.section-count {
    margin-left: auto;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--text-dim);
    background: var(--bg-card);
    padding: 0.2rem 0.6rem;
    border-radius: 20px;
    border: 1px solid var(--border);
}

/* ── Question Cards ── */
.q-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    position: relative;
    transition: border-color 0.15s;
}
.q-card:hover { border-color: var(--border-accent); }

.q-card.mcq   { border-left: 3px solid var(--mcq-accent); }
.q-card.short { border-left: 3px solid var(--short-accent); }
.q-card.long  { border-left: 3px solid var(--long-accent); }

.q-number {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    color: var(--text-dim);
    letter-spacing: 0.1em;
    margin-bottom: 0.4rem;
    text-transform: uppercase;
}
.q-text {
    font-size: 1rem;
    font-weight: 500;
    color: var(--text-main);
    line-height: 1.55;
    margin-bottom: 0.8rem;
}
.q-options {
    display: flex;
    flex-direction: column;
    gap: 0.35rem;
    margin-bottom: 0.75rem;
}
.q-option {
    font-size: 0.9rem;
    color: var(--text-muted);
    padding: 0.3rem 0.5rem;
    border-radius: 4px;
    background: var(--bg-input);
}
.q-option strong {
    color: var(--mcq-accent);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
}
.bloom-tag {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.18rem 0.55rem;
    border-radius: 20px;
    background: var(--bloom-bg);
    border: 1px solid var(--border);
    color: var(--text-muted);
}

/* ── Answer Key ── */
.answer-key-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1.4rem;
    margin-top: 0.5rem;
}
.answer-row {
    display: flex;
    align-items: flex-start;
    gap: 0.8rem;
    padding: 0.55rem 0;
    border-bottom: 1px solid var(--border);
    font-size: 0.9rem;
}
.answer-row:last-child { border-bottom: none; }
.answer-qnum {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--text-dim);
    min-width: 60px;
    padding-top: 0.1rem;
    flex-shrink: 0;
}
.answer-text { color: var(--text-main); line-height: 1.5; }

/* ── Info Bar ── */
.info-bar {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
    padding: 0.8rem 1rem;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    margin-bottom: 1.5rem;
}
.info-chip {
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--text-muted);
}
.info-chip span {
    color: var(--gold-light);
    font-weight: 600;
}

/* ── Sidebar Logo ── */
.sidebar-logo {
    text-align: center;
    padding: 1rem 0 0.5rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1rem;
}
.sidebar-logo-text {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--gold);
}
.sidebar-logo-sub {
    font-size: 0.7rem;
    color: var(--text-dim);
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

/* ── Bloom color map ── */
.bloom-Remember   { color: #79c0ff; border-color: #79c0ff; }
.bloom-Understand { color: #56d364; border-color: #56d364; }
.bloom-Apply      { color: #e3b341; border-color: #e3b341; }
.bloom-Analyze    { color: #f78166; border-color: #f78166; }
.bloom-Evaluate   { color: #d2a8ff; border-color: #d2a8ff; }
.bloom-Create     { color: #ffa657; border-color: #ffa657; }

/* ── Hide Streamlit branding ── */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Bloom's Taxonomy Emoji Map
# ──────────────────────────────────────────────
BLOOM_EMOJI = {
    "Remember": "🔵",
    "Understand": "🟢",
    "Apply": "🟡",
    "Analyze": "🔴",
    "Evaluate": "🟣",
    "Create": "🟠",
}

# ──────────────────────────────────────────────
# 1. Prompt Engineering
# ──────────────────────────────────────────────
def build_prompt(subject: str, grade: str, topics: str,
                 difficulty: str, n_mcq: int, n_short: int, n_long: int) -> str:
    """Craft a high-quality, structured prompt for the LLM."""
    return f"""You are an expert educational assessment designer specializing in K-12 and university-level examinations.

TASK: Generate a high-quality exam paper for the following specifications:
- Subject: {subject}
- Grade/Class Level: {grade}
- Topics: {topics}
- Difficulty Level: {difficulty}
- MCQs required: {n_mcq}
- Short Questions required: {n_short}
- Long Questions required: {n_long}

STRICT OUTPUT FORMAT: Respond ONLY with a valid JSON object — no markdown, no explanation, no preamble.

QUALITY REQUIREMENTS:
1. MCQs: Must have exactly 4 plausible options (A–D); only ONE is correct. Distractors should be educationally meaningful, not obviously wrong.
2. Short Questions: Should be answered in 3–5 sentences. Focus on conceptual understanding.
3. Long Questions: Should require in-depth analytical response (1–2 paragraphs). Include sub-parts if appropriate.
4. Bloom's Taxonomy: Tag EVERY question with exactly one level from: Remember, Understand, Apply, Analyze, Evaluate, Create. Distribute levels appropriately — avoid using the same level for all questions.
5. Answers: Provide complete, accurate model answers for ALL question types.
6. Language: Use clear, age-appropriate academic language for {grade}.
7. Difficulty calibration: {difficulty} level means {"straightforward recall and basic comprehension" if difficulty=="Easy" else "conceptual understanding and application" if difficulty=="Medium" else "deep analysis, evaluation, and synthesis"}.

JSON SCHEMA (follow exactly):
{{
  "mcqs": [
    {{
      "question": "Clear, unambiguous question text",
      "options": ["Option A text", "Option B text", "Option C text", "Option D text"],
      "answer": "Correct option text (must match one of the options exactly)",
      "blooms_level": "One of: Remember|Understand|Apply|Analyze|Evaluate|Create"
    }}
  ],
  "short_questions": [
    {{
      "question": "Question text",
      "answer": "Complete model answer in 3-5 sentences",
      "blooms_level": "One of: Remember|Understand|Apply|Analyze|Evaluate|Create"
    }}
  ],
  "long_questions": [
    {{
      "question": "Question text",
      "answer": "Comprehensive model answer",
      "blooms_level": "One of: Remember|Understand|Apply|Analyze|Evaluate|Create"
    }}
  ]
}}

Generate exactly {n_mcq} MCQs, {n_short} short questions, and {n_long} long questions. Output ONLY the JSON."""


# ──────────────────────────────────────────────
# 2. API Call
# ──────────────────────────────────────────────
def call_groq_api(prompt: str, api_key: str) -> str:
    """Call the Groq API and return the raw text response."""
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are an expert exam paper generator. Always respond with valid JSON only, no other text.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=4096,
    )
    return response.choices[0].message.content


# ──────────────────────────────────────────────
# 3. JSON Parsing
# ──────────────────────────────────────────────
def parse_exam_json(raw: str) -> dict:
    """Extract and validate JSON from the LLM response."""
    # Strip markdown code blocks if present
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    raw = raw.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        # Attempt to extract JSON object via regex
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            data = json.loads(match.group())
        else:
            raise ValueError("Could not parse JSON from API response.")

    # Validate required keys
    for key in ("mcqs", "short_questions", "long_questions"):
        if key not in data:
            raise ValueError(f"Missing key '{key}' in API response.")

    return data


# ──────────────────────────────────────────────
# 4. Plain-text Export Builder
# ──────────────────────────────────────────────
def build_txt_export(exam: dict, meta: dict) -> str:
    """Generate a clean plain-text version of the exam for download."""
    lines = []
    sep = "=" * 70

    lines += [
        sep,
        f"  AI-GENERATED EXAM PAPER",
        f"  Subject: {meta['subject']}  |  Class: {meta['grade']}  |  Difficulty: {meta['difficulty']}",
        f"  Topics: {meta['topics']}",
        sep, "",
    ]

    # MCQs
    if exam["mcqs"]:
        lines += ["SECTION A — MULTIPLE CHOICE QUESTIONS", "-" * 50]
        for i, q in enumerate(exam["mcqs"], 1):
            lines.append(f"\nQ{i}. {q['question']}  [{q['blooms_level']}]")
            opts = ["A", "B", "C", "D"]
            for j, opt in enumerate(q["options"]):
                lines.append(f"    {opts[j]}) {opt}")
        lines.append("")

    # Short Questions
    if exam["short_questions"]:
        lines += ["SECTION B — SHORT QUESTIONS", "-" * 50]
        for i, q in enumerate(exam["short_questions"], 1):
            lines.append(f"\nQ{i}. {q['question']}  [{q['blooms_level']}]")
        lines.append("")

    # Long Questions
    if exam["long_questions"]:
        lines += ["SECTION C — LONG QUESTIONS", "-" * 50]
        for i, q in enumerate(exam["long_questions"], 1):
            lines.append(f"\nQ{i}. {q['question']}  [{q['blooms_level']}]")
        lines.append("")

    # Answer Key
    lines += [sep, "  ANSWER KEY (Teacher's Copy)", sep]

    if exam["mcqs"]:
        lines.append("\n[MCQs]")
        for i, q in enumerate(exam["mcqs"], 1):
            lines.append(f"  Q{i}: {q['answer']}")

    if exam["short_questions"]:
        lines.append("\n[Short Questions]")
        for i, q in enumerate(exam["short_questions"], 1):
            lines.append(f"\n  Q{i}: {q['answer']}")

    if exam["long_questions"]:
        lines.append("\n[Long Questions]")
        for i, q in enumerate(exam["long_questions"], 1):
            lines.append(f"\n  Q{i}: {q['answer']}")

    return "\n".join(lines)


# ──────────────────────────────────────────────
# 5. UI Rendering Helpers
# ──────────────────────────────────────────────
OPTION_LABELS = ["A", "B", "C", "D"]

def render_bloom_tag(level: str) -> str:
    emoji = BLOOM_EMOJI.get(level, "⚪")
    css_class = f"bloom-{level}"
    return f'<span class="bloom-tag {css_class}">{emoji} {level}</span>'


def render_mcqs(mcqs: list):
    st.markdown(f"""
    <div class="section-header">
        <span class="section-icon">📋</span>
        <h2 class="section-title" style="color: var(--mcq-accent);">Multiple Choice Questions</h2>
        <span class="section-count">{len(mcqs)} Questions</span>
    </div>""", unsafe_allow_html=True)

    for i, q in enumerate(mcqs, 1):
        opts_html = "".join(
            f'<div class="q-option"><strong>{OPTION_LABELS[j]}.</strong> {opt}</div>'
            for j, opt in enumerate(q.get("options", []))
        )
        bloom = render_bloom_tag(q.get("blooms_level", ""))
        st.markdown(f"""
        <div class="q-card mcq">
            <div class="q-number">MCQ · {i:02d}</div>
            <div class="q-text">{q['question']}</div>
            <div class="q-options">{opts_html}</div>
            {bloom}
        </div>""", unsafe_allow_html=True)


def render_short_questions(questions: list):
    st.markdown(f"""
    <div class="section-header">
        <span class="section-icon">✏️</span>
        <h2 class="section-title" style="color: var(--short-accent);">Short Questions</h2>
        <span class="section-count">{len(questions)} Questions</span>
    </div>""", unsafe_allow_html=True)

    for i, q in enumerate(questions, 1):
        bloom = render_bloom_tag(q.get("blooms_level", ""))
        st.markdown(f"""
        <div class="q-card short">
            <div class="q-number">Short · {i:02d}</div>
            <div class="q-text">{q['question']}</div>
            {bloom}
        </div>""", unsafe_allow_html=True)


def render_long_questions(questions: list):
    st.markdown(f"""
    <div class="section-header">
        <span class="section-icon">📖</span>
        <h2 class="section-title" style="color: var(--long-accent);">Long Questions</h2>
        <span class="section-count">{len(questions)} Questions</span>
    </div>""", unsafe_allow_html=True)

    for i, q in enumerate(questions, 1):
        bloom = render_bloom_tag(q.get("blooms_level", ""))
        st.markdown(f"""
        <div class="q-card long">
            <div class="q-number">Long · {i:02d}</div>
            <div class="q-text">{q['question']}</div>
            {bloom}
        </div>""", unsafe_allow_html=True)


def render_answer_key(exam: dict):
    st.markdown("""
    <div class="section-header">
        <span class="section-icon">🔑</span>
        <h2 class="section-title" style="color: var(--gold);">Answer Key</h2>
        <span class="section-count">Teacher's Copy</span>
    </div>""", unsafe_allow_html=True)

    rows = []

    for i, q in enumerate(exam.get("mcqs", []), 1):
        rows.append(f"""
        <div class="answer-row">
            <span class="answer-qnum">MCQ {i:02d}</span>
            <span class="answer-text">{q.get('answer', '—')}</span>
        </div>""")

    for i, q in enumerate(exam.get("short_questions", []), 1):
        rows.append(f"""
        <div class="answer-row">
            <span class="answer-qnum">Short {i:02d}</span>
            <span class="answer-text">{q.get('answer', '—')}</span>
        </div>""")

    for i, q in enumerate(exam.get("long_questions", []), 1):
        rows.append(f"""
        <div class="answer-row">
            <span class="answer-qnum">Long {i:02d}</span>
            <span class="answer-text">{q.get('answer', '—')}</span>
        </div>""")

    st.markdown(f'<div class="answer-key-card">{"".join(rows)}</div>', unsafe_allow_html=True)


# ──────────────────────────────────────────────
# 6. Sidebar Inputs
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="sidebar-logo-text">📝 ExamForge AI</div>
        <div class="sidebar-logo-sub">Powered by LLaMA 3 · Groq</div>
    </div>""", unsafe_allow_html=True)

    st.markdown("#### 🎓 Exam Settings")

    subject = st.text_input("Subject", placeholder="e.g. Physics, Biology, History")
    grade   = st.text_input("Class / Grade Level", placeholder="e.g. Grade 10, Class 8, Year 12")
    topics  = st.text_area("Topics (comma-separated)",
                           placeholder="e.g. Newton's Laws, Friction, Gravity",
                           height=90)
    difficulty = st.selectbox("Difficulty Level", ["Easy", "Medium", "Hard"], index=1)

    st.markdown("---")
    st.markdown("#### 📊 Question Count")

    n_mcq   = st.number_input("Multiple Choice (MCQs)", min_value=0, max_value=30, value=5)
    n_short = st.number_input("Short Questions",        min_value=0, max_value=20, value=3)
    n_long  = st.number_input("Long Questions",         min_value=0, max_value=10, value=2)

    st.markdown("---")
    generate_btn = st.button("🚀 Generate Exam Paper", use_container_width=True)

    st.markdown("""
    <div style='margin-top:1.5rem; font-size:0.72rem; color:var(--text-dim); text-align:center; line-height:1.6;'>
        Set <code>GROQ_API_KEY</code> as an environment variable.<br>
        Questions are AI-generated; review before use.
    </div>""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# 7. Main Page
# ──────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <h1 class="hero-title">AI Exam Paper Generator</h1>
    <p class="hero-subtitle">Intelligent Assessment Design for Educators</p>
    <div class="hero-rule"></div>
</div>""", unsafe_allow_html=True)

# ── API Key Check ──
api_key = os.getenv("GROQ_API_KEY", "")
if not api_key:
    st.warning("⚠️  **GROQ_API_KEY not found.** Please set it as an environment variable before generating.", icon="🔐")

# ── Idle State ──
if not generate_btn:
    st.markdown("""
    <div style='text-align:center; padding: 4rem 2rem; color: var(--text-dim);'>
        <div style='font-size:3.5rem; margin-bottom:1rem;'>📝</div>
        <p style='font-family:"Playfair Display",serif; font-size:1.2rem; color:var(--text-muted);'>
            Fill in the sidebar and click <strong style='color:var(--gold);'>Generate Exam Paper</strong>
        </p>
        <p style='font-size:0.85rem; margin-top:0.5rem;'>
            Supports MCQs · Short Questions · Long Questions · Bloom's Taxonomy · Answer Key
        </p>
    </div>""", unsafe_allow_html=True)

# ── Generation Flow ──
if generate_btn:
    # Input validation
    errors = []
    if not subject.strip():    errors.append("Subject is required.")
    if not grade.strip():      errors.append("Class / Grade Level is required.")
    if not topics.strip():     errors.append("Topics are required.")
    if n_mcq + n_short + n_long == 0:
        errors.append("Set at least one question count > 0.")
    if not api_key:
        errors.append("GROQ_API_KEY environment variable is not set.")

    if errors:
        for e in errors:
            st.error(f"❌ {e}")
        st.stop()

    # Build meta dict for export
    meta = {
        "subject": subject, "grade": grade,
        "topics": topics, "difficulty": difficulty,
    }

    # Call API with spinner
    with st.spinner("🤖 Generating your exam paper with LLaMA 3… this may take 15–30 seconds."):
        try:
            prompt   = build_prompt(subject, grade, topics, difficulty, n_mcq, n_short, n_long)
            raw_resp = call_groq_api(prompt, api_key)
            exam     = parse_exam_json(raw_resp)
        except ValueError as ve:
            st.error(f"⚠️ JSON parsing error: {ve}")
            with st.expander("Raw API Response (for debugging)"):
                st.code(raw_resp if 'raw_resp' in dir() else "No response received.")
            st.stop()
        except Exception as ex:
            st.error(f"❌ API Error: {ex}")
            st.stop()

    # ── Info Bar ──
    st.markdown(f"""
    <div class="info-bar">
        <div class="info-chip">Subject: <span>{subject}</span></div>
        <div class="info-chip">Class: <span>{grade}</span></div>
        <div class="info-chip">Difficulty: <span>{difficulty}</span></div>
        <div class="info-chip">Topics: <span>{topics}</span></div>
        <div class="info-chip">Total Questions: <span>{len(exam.get('mcqs',[]))+len(exam.get('short_questions',[]))+len(exam.get('long_questions',[]))}</span></div>
    </div>""", unsafe_allow_html=True)

    # ── Render Sections ──
    if exam.get("mcqs"):
        render_mcqs(exam["mcqs"])

    if exam.get("short_questions"):
        render_short_questions(exam["short_questions"])

    if exam.get("long_questions"):
        render_long_questions(exam["long_questions"])

    # ── Answer Key ──
    st.markdown("---")
    render_answer_key(exam)

    # ── Download Button ──
    st.markdown("---")
    txt_content = build_txt_export(exam, meta)
    safe_name   = f"exam_{subject.replace(' ','_')}_{grade.replace(' ','_')}.txt"

    st.download_button(
        label="⬇️  Download Exam Paper (TXT)",
        data=txt_content,
        file_name=safe_name,
        mime="text/plain",
        use_container_width=True,
    )

    st.markdown("""
    <div style='text-align:center; font-size:0.75rem; color:var(--text-dim); margin-top:0.75rem;'>
        ✅ Exam generated successfully. Please review all questions before distributing.
    </div>""", unsafe_allow_html=True)
