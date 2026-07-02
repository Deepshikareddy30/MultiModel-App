import html
import streamlit as st

# Reuse the model logic, model list, and pricing from the CLI tool
from main import ask, MODELS, PRICES

# ----------------------------------------------------------------------------
# Page setup
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-Model Comparison Tool",
    page_icon="🤖",
    layout="wide",
)

# A distinct accent colour (start, end) for each model card, cycled by index
PALETTE = [
    ("#6366f1", "#8b5cf6"),  # indigo  -> violet
    ("#0ea5e9", "#06b6d4"),  # sky     -> cyan
    ("#10b981", "#22c55e"),  # emerald -> green
    ("#f59e0b", "#f97316"),  # amber   -> orange
]
ERROR_COLORS = ("#ef4444", "#f43f5e")  # red -> rose for failed cards

# ----------------------------------------------------------------------------
# Custom styling + motion
# ----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Animated gradient hero header */
    .hero {
        background: linear-gradient(120deg, #6366f1, #8b5cf6, #0ea5e9, #06b6d4);
        background-size: 300% 300%;
        animation: gradientShift 12s ease infinite;
        padding: 28px 32px;
        border-radius: 18px;
        color: white;
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.35);
        margin-bottom: 22px;
    }
    .hero h1 { margin: 0; font-size: 2.1rem; font-weight: 800; letter-spacing: -0.5px; }
    .hero p  { margin: 6px 0 0; opacity: 0.92; font-size: 1.02rem; }
    @keyframes gradientShift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Result card */
    .card {
        border-radius: 16px;
        padding: 0;
        background: #ffffff;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
        overflow: hidden;
        border: 1px solid rgba(0, 0, 0, 0.05);
        animation: floatIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    .card:hover {
        transform: translateY(-6px);
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.16);
    }
    @keyframes floatIn {
        from { opacity: 0; transform: translateY(18px) scale(0.98); }
        to   { opacity: 1; transform: translateY(0)    scale(1); }
    }

    /* Coloured card header */
    .card-head {
        padding: 14px 16px;
        color: white;
        font-weight: 700;
        font-size: 0.95rem;
        letter-spacing: 0.2px;
        word-break: break-word;
    }

    /* Card body holding the answer text */
    .card-body {
        padding: 16px;
        color: #1f2937;
        font-size: 0.92rem;
        line-height: 1.5;
        flex: 1;
        white-space: pre-wrap;
    }
    .card-error {
        padding: 22px 16px;
        text-align: center;
        color: #b91c1c;
        font-size: 0.9rem;
        line-height: 1.5;
    }
    .card-error .err-icon { font-size: 1.8rem; display: block; margin-bottom: 8px; }

    /* Metric pills row at the bottom of each card */
    .metrics { display: flex; gap: 8px; padding: 0 16px 16px; }
    .pill {
        flex: 1;
        border-radius: 12px;
        padding: 10px 12px;
        text-align: center;
        background: #f8fafc;
        border: 1px solid #eef2f7;
    }
    .pill .label { font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.6px; color: #64748b; }
    .pill .value { font-size: 1.05rem; font-weight: 700; color: #0f172a; margin-top: 2px; }

    /* Make the Compare button bold and gradient */
    .stButton > button {
        background: linear-gradient(120deg, #6366f1, #8b5cf6);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.55rem 1.4rem;
        font-weight: 700;
        font-size: 1rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        box-shadow: 0 6px 16px rgba(99, 102, 241, 0.35);
    }
    .stButton > button:hover:enabled { transform: translateY(-2px); box-shadow: 0 10px 22px rgba(99, 102, 241, 0.45); }
    .stButton > button:disabled { opacity: 0.55; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Hero header
# ----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>🤖 Multi-Model Comparison Tool</h1>
        <p>Ask one question. Compare LLMs side by side on answer, speed, and cost.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Inputs
# ----------------------------------------------------------------------------
with st.container():
    question = st.text_area(
        "Your question",
        height=120,
        placeholder="e.g. Explain how a transformer model works, in two sentences.",
    )
    selected_models = st.multiselect("Models to compare", MODELS, default=MODELS)
    st.caption("💡 Prices are illustrative estimates — always check OpenRouter for live rates before relying on them.")


def card_html(title, accent, body_html, latency=None, cost=None, is_error=False):
    """Build one result card as HTML with a coloured accent header."""
    start, end = accent
    head = (
        f'<div class="card-head" style="background:linear-gradient(120deg,{start},{end});">'
        f'{html.escape(title)}</div>'
    )
    if is_error:
        body = f'<div class="card-error"><span class="err-icon">⚠️</span>{body_html}</div>'
        metrics = ""
    else:
        body = f'<div class="card-body">{body_html}</div>'
        metrics = (
            '<div class="metrics">'
            f'<div class="pill"><div class="label">Latency</div><div class="value">{latency:.2f}s</div></div>'
            f'<div class="pill"><div class="label">Cost</div><div class="value">${cost:.5f}</div></div>'
            '</div>'
        )
    return f'<div class="card">{head}{body}{metrics}</div>'


# ----------------------------------------------------------------------------
# Run control
# ----------------------------------------------------------------------------
if "running" not in st.session_state:
    st.session_state.running = False


def start_run():
    st.session_state.running = True


st.button("🚀 Compare models", disabled=st.session_state.running, on_click=start_run)

if st.session_state.running:
    try:
        if not question.strip():
            st.warning("✍️ Please type a question first.")
        elif not selected_models:
            st.warning("📋 Please select at least one model.")
        else:
            results = []
            with st.spinner("Querying models..."):
                for model in selected_models:
                    # Each call isolated so one failure does not stop the others
                    try:
                        answer, latency, in_tok, out_tok, cost = ask(question, model)
                        results.append({
                            "model": model,
                            "answer": answer,
                            "latency": latency,
                            "cost": cost,
                            "error": None,
                        })
                    except Exception as e:
                        results.append({"model": model, "error": str(e)})

            st.markdown("### Results")
            columns = st.columns(len(results))
            for i, (col, r) in enumerate(zip(columns, results)):
                with col:
                    if r["error"]:
                        body = f"Request failed:<br><br>{html.escape(r['error'])}<br><br>The other answers are unaffected."
                        st.markdown(
                            card_html(r["model"], ERROR_COLORS, body, is_error=True),
                            unsafe_allow_html=True,
                        )
                    else:
                        accent = PALETTE[i % len(PALETTE)]
                        body = html.escape(r["answer"])
                        st.markdown(
                            card_html(r["model"], accent, body, latency=r["latency"], cost=r["cost"]),
                            unsafe_allow_html=True,
                        )
    finally:
        # Re-enable the button on the next interaction
        st.session_state.running = False
