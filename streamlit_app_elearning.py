"""
E-Learning RAG Chatbot — Streamlit UI (Udemy-style)
---------------------------------------------------
A clean, light course-platform interface for an internal AI-learning
assistant backed by an AWS API Gateway + Lambda + Bedrock Knowledge Base.

The API endpoint is editable from the "Settings" panel in the main area so
you can point the app at a different environment without touching the code.

Run:
    pip install -r requirements.txt
    streamlit run streamlit_app.py
"""

from __future__ import annotations

import re
import time
from datetime import datetime

import requests
import streamlit as st

# --------------------------------------------------------------------------- #
# Configuration - Change API Gateway Details
# --------------------------------------------------------------------------- #
DEFAULT_API_URL = (
    "https://2mxlv1v723.execute-api.us-east-1.amazonaws.com/prod/elearning"
)

APP_TITLE = "Tech Cloud Byte"
APP_TAGLINE = "Your organization's internal learning companion for building AI skills across every team."

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------------------------------- #
# Styling — Udemy-inspired: white surfaces, navy text, purple accent
# --------------------------------------------------------------------------- #
UDEMY_PURPLE = "#a435f0"
UDEMY_INK = "#1c1d1f"

CUSTOM_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{ font-family:'Inter',sans-serif !important; }}

.stApp {{ background:#ffffff !important; }}
#MainMenu, footer {{ visibility:hidden; }}
[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ padding-top:1.2rem !important; max-width:900px; }}

/* Hide sidebar entirely */
[data-testid="stSidebar"], [data-testid="collapsedControl"] {{ display:none !important; }}

/* ============ Top nav bar ============ */
.topnav {{
    display:flex; align-items:center; justify-content:space-between;
    padding:.85rem 1.2rem; border-radius:12px;
    background:#1c1d1f; color:#fff; margin-bottom:1.2rem;
    box-shadow:0 2px 10px rgba(0,0,0,0.08);
}}
.topnav .brand {{ display:flex; align-items:center; gap:.6rem; font-weight:800; font-size:1.15rem; letter-spacing:-.3px; }}
.topnav .brand .logo {{
    width:30px; height:30px; border-radius:8px; display:grid; place-items:center;
    background:{UDEMY_PURPLE}; font-size:1rem;
}}
.topnav .nav-links {{ display:flex; gap:1.3rem; font-size:.86rem; color:#d1d7dc; font-weight:500; }}
.topnav .nav-links span {{ cursor:default; }}
.topnav .pill {{
    font-size:.72rem; font-weight:700; padding:.28rem .7rem; border-radius:999px;
    background:rgba(255,255,255,0.12); border:1px solid rgba(255,255,255,0.22); color:#fff;
    display:inline-flex; align-items:center; gap:.4rem;
}}
.dot-live {{ width:8px;height:8px;border-radius:50%;background:#16c784;
    box-shadow:0 0 0 0 rgba(22,199,132,.6); animation:live 1.8s infinite; }}
@keyframes live {{ 0%{{box-shadow:0 0 0 0 rgba(22,199,132,.55)}} 70%{{box-shadow:0 0 0 7px rgba(22,199,132,0)}} 100%{{box-shadow:0 0 0 0 rgba(22,199,132,0)}} }}

/* ============ Hero banner ============ */
.hero {{
    background:linear-gradient(120deg,#2d2f31 0%,#1c1d1f 100%);
    border-radius:16px; padding:2.2rem 2.2rem; margin-bottom:1.4rem;
    position:relative; overflow:hidden;
    border:1px solid #e4e8eb;
}}
.hero::after {{
    content:"🎓"; position:absolute; right:1.6rem; top:50%; transform:translateY(-50%);
    font-size:5.5rem; opacity:.16;
}}
.hero .eyebrow {{ color:{UDEMY_PURPLE}; font-weight:800; font-size:.78rem; letter-spacing:1px; text-transform:uppercase; }}
.hero h1 {{ color:#fff; font-size:2.1rem; font-weight:800; margin:.4rem 0 0 0; letter-spacing:-.6px; max-width:80%; }}
.hero p {{ color:#d1d7dc; font-size:1.02rem; margin:.5rem 0 0 0; max-width:78%; }}
.hero .stars {{ margin-top:.9rem; color:#e59819; font-weight:700; font-size:.9rem; }}
.hero .stars span {{ color:#d1d7dc; font-weight:500; margin-left:.4rem; }}

/* ============ Section heading ============ */
.sec-head {{ color:{UDEMY_INK}; font-size:1.3rem; font-weight:800; margin:.2rem 0 .9rem 0; letter-spacing:-.4px; }}

/* ============ Chat bubbles as "cards" ============ */
[data-testid="stChatMessage"] {{
    background:#ffffff !important;
    border:1px solid #e4e8eb !important;
    border-radius:12px !important;
    padding:.85rem 1.1rem !important;
    margin-bottom:.75rem !important;
    box-shadow:0 2px 8px rgba(0,0,0,0.05) !important;
    animation:rise .3s ease both;
}}
@keyframes rise {{ from{{opacity:0;transform:translateY(8px)}} to{{opacity:1;transform:translateY(0)}} }}
[data-testid="stChatMessage"] p {{ color:{UDEMY_INK} !important; }}

/* ============ Chat input ============ */
[data-testid="stChatInput"] {{
    border-radius:10px !important;
    border:2px solid {UDEMY_INK} !important;
    background:#fff !important;
    box-shadow:none !important;
}}
[data-testid="stChatInput"] textarea {{ color:{UDEMY_INK} !important; }}

/* ============ Buttons (Udemy solid purple / outline) ============ */
div[data-testid="stButton"] > button {{
    background:{UDEMY_PURPLE} !important; color:#fff !important;
    border:none !important; border-radius:8px !important;
    font-weight:700 !important; font-size:.9rem !important;
    padding:.55rem 1rem !important; transition:all .15s ease !important;
    box-shadow:0 2px 6px rgba(164,53,240,0.28) !important;
}}
div[data-testid="stButton"] > button:hover {{
    background:#8710d8 !important; transform:translateY(-1px) !important;
    box-shadow:0 5px 14px rgba(164,53,240,0.38) !important;
}}

/* ============ Popover trigger (Settings) — light outline style ============ */
[data-testid="stPopover"] > button {{
    background:#fff !important; color:{UDEMY_INK} !important;
    border:1px solid #b2b6bd !important; box-shadow:none !important;
    font-weight:600 !important;
}}
[data-testid="stPopover"] > button:hover {{
    background:#f7f9fa !important; border-color:{UDEMY_INK} !important;
    transform:none !important; box-shadow:none !important;
}}

/* Inputs */
[data-testid="stTextInput"] input, [data-baseweb="select"] > div {{
    border-radius:8px !important; border-color:#b2b6bd !important;
}}

/* ============ Status pill ============ */
.status-pill {{ display:inline-flex; align-items:center; gap:.4rem; font-size:.82rem;
    padding:.3rem .8rem; border-radius:999px; font-weight:700; }}
.status-ok  {{ background:#e6f7ee; color:#0f7a48; border:1px solid #9be2bd; }}
.status-bad {{ background:#fdeaea; color:#b42318; border:1px solid #f4b5b0; }}
.status-idle{{ background:#f2f4f5; color:#6a6f73; border:1px solid #d1d7dc; }}

/* ============ Feature strip ============ */
.features {{ display:flex; gap:.8rem; margin:0 0 1.4rem 0; flex-wrap:wrap; }}
.feature {{
    flex:1; min-width:170px; background:#fff; border:1px solid #e4e8eb;
    border-radius:12px; padding:.9rem 1rem; box-shadow:0 1px 4px rgba(0,0,0,0.04);
}}
.feature .ico {{ font-size:1.3rem; }}
.feature .t {{ font-weight:700; color:{UDEMY_INK}; font-size:.95rem; margin-top:.3rem; }}
.feature .d {{ color:#6a6f73; font-size:.82rem; margin-top:.15rem; line-height:1.35; }}

.empty-hint {{ text-align:center; color:#6a6f73; font-size:.92rem; padding:1.4rem 0; }}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Session state
# --------------------------------------------------------------------------- #
def init_state() -> None:
    st.session_state.setdefault("api_url", DEFAULT_API_URL)
    st.session_state.setdefault("timeout", 60)
    st.session_state.setdefault("http_method", "POST")
    st.session_state.setdefault("messages", [])  # list[{role, content, ts}]
    st.session_state.setdefault("connection_status", "idle")  # idle|ok|bad


init_state()


# --------------------------------------------------------------------------- #
# Backend call
# --------------------------------------------------------------------------- #
def call_backend(prompt: str) -> tuple[str, list[dict]]:
    """Send the prompt to the API.

    Returns a tuple of (answer_text, citations) where citations is a list of
    {"title": str, "source": str, "snippet": str} dicts.
    """
    api_url = st.session_state.api_url.strip()
    timeout = int(st.session_state.timeout)
    method = st.session_state.http_method

    if not api_url:
        raise ValueError("API URL is empty. Set it in Settings.")

    if method == "GET":
        resp = requests.get(api_url, params={"prompt": prompt}, timeout=timeout)
    else:
        resp = requests.post(api_url, json={"prompt": prompt}, timeout=timeout)

    resp.raise_for_status()

    # Response may be raw JSON, or an API Gateway proxy wrapper where the
    # payload sits inside a stringified "body" field.
    data = resp.json()
    if isinstance(data, dict) and "body" in data and "answer" not in data:
        import json as _json

        try:
            data = _json.loads(data["body"])
        except (ValueError, TypeError):
            return str(data["body"]), []

    if isinstance(data, dict):
        answer = data.get("answer") or data.get("message") or str(data)
        return process_citations(
            answer, data.get("citations") or [], data.get("results") or []
        )
    return str(data), []


def extract_source(item: dict) -> str | None:
    """Find the real document URI for a retrieved result.

    Checks the structured ``location`` object first (s3/web/confluence/etc.),
    then common metadata keys. The retriever identifier (e.g. the KB ID) is
    NOT a document URL, so it is never used here.
    """
    # 1) Structured location object (same shape as the retrieve API).
    location = item.get("location", {}) or {}
    for loc in location.values():
        if isinstance(loc, dict):
            uri = loc.get("uri") or loc.get("url")
            if uri:
                return to_web_url(uri)

    # 2) Metadata — try the known keys, then any value that looks like a URI.
    meta = item.get("metadata", {}) or {}
    for key in (
        "_source_uri",  # this KB's HTTPS source URL (S3 / Confluence)
        "_document_id",  # e.g. s3://bucket/key
        "x-amz-bedrock-kb-source-uri",
        "source",
        "uri",
        "url",
    ):
        val = meta.get(key)
        if isinstance(val, str) and ("://" in val or val.startswith("s3")):
            return to_web_url(val)
    for val in meta.values():
        if isinstance(val, str) and ("://" in val or val.startswith("s3")):
            return to_web_url(val)

    return None


def extract_title(item: dict, source: str | None) -> str:
    """Pick a readable title for a source (S3 file, Confluence page, or web).

    Prefers a human title from metadata (common for Confluence pages), then
    falls back to the file name from an S3 key, then the URL host/tail.
    """
    from urllib.parse import unquote, urlparse

    meta = item.get("metadata", {}) or {}
    for key in ("_document_title", "title", "documentTitle", "name"):
        val = meta.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()

    if not source:
        return "Source"

    # S3 console URLs carry the object key in the ?prefix= query param.
    parsed = urlparse(source)
    if "prefix=" in (parsed.query or ""):
        key = parsed.query.split("prefix=", 1)[1].split("&", 1)[0]
        return unquote(key).split("/")[-1] or "Source"

    # For web/Confluence links, use the last readable path segment.
    tail = unquote(parsed.path.rstrip("/").split("/")[-1]) if parsed.path else ""
    if tail:
        return tail.replace("+", " ").replace("-", " ")
    return parsed.netloc or "Source"


def to_web_url(uri: str, region: str = "us-east-1") -> str:
    """Make a URI browser-clickable.

    ``s3://bucket/key`` -> an S3 console object URL (opens for AWS-logged-in
    users). ``http(s)`` URLs are returned unchanged.
    """
    if uri.startswith("s3://"):
        path = uri[len("s3://"):]
        bucket, _, key = path.partition("/")
        return (
            f"https://{region}.console.aws.amazon.com/s3/object/{bucket}"
            f"?region={region}&prefix={key}"
        )
    return uri


def process_citations(answer, raw_citations, results) -> tuple[str, list[dict]]:
    """Handle all citation logic at the UI level.

    Takes the raw Bedrock ``citations`` and ``results`` from the Lambda and:
      1. inserts [1], [2]... markers into the answer at each citation's endIndex
      2. resolves each citation's source via references[].resultIndex
    Returns (answer_with_markers, [{title, source, snippet}]).
    """
    citations = []
    inserts = []  # (position_in_answer, "[n]")
    number_by_source = {}  # dedupe: same document -> same citation number

    for cite in raw_citations:
        # Resolve the supporting source item via the first reference index.
        idx = None
        for ref in cite.get("references", []):
            if isinstance(ref.get("resultIndex"), int):
                idx = ref["resultIndex"]
                break

        item = results[idx] if (idx is not None and 0 <= idx < len(results)) else {}
        source = extract_source(item)
        title = extract_title(item, source)
        snippet = (item.get("content", {}) or {}).get("text", "")[:300]

        # Reuse the number if we've already cited this document.
        key = source or title
        if key in number_by_source:
            n = number_by_source[key]
        else:
            citations.append({"title": title, "source": source, "snippet": snippet})
            n = len(citations)
            number_by_source[key] = n

        end = cite.get("endIndex")
        if isinstance(end, int):
            inserts.append((end, f"[{n}]"))

    # Apply markers right-to-left so earlier offsets stay valid.
    for pos, marker in sorted(inserts, reverse=True):
        pos = max(0, min(pos, len(answer)))
        answer = answer[:pos] + marker + answer[pos:]

    return answer, citations


def check_connection() -> None:
    """Lightweight probe to update the connection status pill."""
    try:
        call_backend("ping")
        st.session_state.connection_status = "ok"
    except Exception:  # noqa: BLE001 — status probe, any failure = bad
        st.session_state.connection_status = "bad"


# --------------------------------------------------------------------------- #
# Top navigation bar
# --------------------------------------------------------------------------- #
st.markdown(
    """
    <div class="topnav">
        <div class="brand"><span class="logo">🎓</span> Tech Cloud Byte</div>
        <div class="nav-links">
            <span>Learning Paths</span><span>My Progress</span><span>Company Knowledge Base</span>
        </div>
        <span class="pill"><span class="dot-live"></span> Assistant Online</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- #
# Hero banner
# --------------------------------------------------------------------------- #
st.markdown(
    f"""
    <div class="hero">
        <div class="eyebrow">Employee AI Enablement Program</div>
        <h1>{APP_TITLE}</h1>
        <p>{APP_TAGLINE}</p>
        <div class="stars">★★★★★ <span>Trusted by teams company-wide · Answers grounded in our internal knowledge base</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- #
# Feature strip
# --------------------------------------------------------------------------- #
st.markdown(
    """
    <div class="features">
        <div class="feature"><div class="ico">💬</div><div class="t">Ask your L&amp;D tutor</div>
            <div class="d">Get answers from an assistant trained on our company's approved AI learning materials.</div></div>
        <div class="feature"><div class="ico">📚</div><div class="t">Grounded in company knowledge</div>
            <div class="d">Every answer is retrieved from our internal knowledge base, not the open web.</div></div>
        <div class="feature"><div class="ico">📈</div><div class="t">Upskill on the job</div>
            <div class="d">Build practical AI skills at your own pace, aligned to your team's goals.</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- #
# Lesson / chat section header (with settings tucked into a popover)
# --------------------------------------------------------------------------- #
head_c1, head_c2, head_c3 = st.columns([3, 1, 1])
with head_c1:
    st.markdown('<div class="sec-head">💬 Your Learning Session</div>', unsafe_allow_html=True)
with head_c2:
    with st.popover("⚙️ Settings", use_container_width=True):
        st.text_input(
            "API endpoint",
            key="api_url",
            help="The API Gateway URL for the e-learning RAG backend. "
            "Change this to point at a different environment.",
        )
        sc1, sc2 = st.columns(2)
        with sc1:
            st.selectbox("Method", options=["POST", "GET"], key="http_method")
        with sc2:
            st.number_input(
                "Timeout (s)", min_value=5, max_value=300, step=5, key="timeout"
            )
        if st.button("🔌 Test connection", use_container_width=True):
            with st.spinner("Pinging backend..."):
                check_connection()

        status = st.session_state.connection_status
        status_map = {
            "ok": ("status-ok", "🟢 Connected"),
            "bad": ("status-bad", "🔴 Unreachable"),
            "idle": ("status-idle", "⚪ Not tested"),
        }
        cls, label = status_map[status]
        st.markdown(
            f'<span class="status-pill {cls}">{label}</span>', unsafe_allow_html=True
        )
with head_c3:
    if st.button("🗑️ Clear", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --------------------------------------------------------------------------- #
# Citation rendering
# --------------------------------------------------------------------------- #
def link_citations(text: str, citations: list[dict]) -> str:
    """Turn inline [n] markers into clickable markdown links to the source."""
    if not citations:
        return text

    def _repl(match: "re.Match") -> str:
        n = int(match.group(1))
        if 1 <= n <= len(citations):
            src = citations[n - 1].get("source")
            if src:
                return f"[\\[{n}\\]]({src})"
        return match.group(0)

    return re.sub(r"\[(\d+)\]", _repl, text)


def render_message(content: str, citations: list[dict], ts: str | None) -> None:
    """Render an assistant answer with linked citations and a Sources list."""
    st.markdown(link_citations(content, citations), unsafe_allow_html=True)

    if citations:
        with st.expander(f"📎 Sources ({len(citations)})"):
            for i, c in enumerate(citations, start=1):
                title = c.get("title") or "Source"
                source = c.get("source")
                snippet = c.get("snippet") or ""
                if source:
                    st.markdown(f"**[{i}] [{title}]({source})**")
                else:
                    st.markdown(f"**[{i}] {title}**")
                if snippet:
                    st.caption(snippet)

    if ts:
        st.caption(ts)


# --------------------------------------------------------------------------- #
# Render chat history
# --------------------------------------------------------------------------- #
if not st.session_state.messages:
    st.markdown(
        '<div class="empty-hint">👋 Welcome to Tech Cloud Byte! '
        'Ask a question below to start building your AI skills.</div>',
        unsafe_allow_html=True,
    )

for msg in st.session_state.messages:
    if msg["role"] == "user":
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(msg["content"])
            if msg.get("ts"):
                st.caption(msg["ts"])
    else:
        with st.chat_message("assistant", avatar="👩‍🏫"):
            render_message(msg["content"], msg.get("citations", []), msg.get("ts"))

# --------------------------------------------------------------------------- #
# Handle input
# --------------------------------------------------------------------------- #
prompt = st.chat_input("Ask about AI concepts, tools, or how they apply to your team's work...")

if prompt:
    ts = datetime.now().strftime("%H:%M")
    st.session_state.messages.append({"role": "user", "content": prompt, "ts": ts})

    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(prompt)
        st.caption(ts)

    with st.chat_message("assistant", avatar="👩‍🏫"):
        placeholder = st.empty()
        placeholder.markdown("🤔 _Thinking…_")
        citations: list[dict] = []
        try:
            answer, citations = call_backend(prompt)
            st.session_state.connection_status = "ok"
        except requests.exceptions.Timeout:
            answer = "⏱️ The request timed out. Try increasing the timeout in Settings."
            st.session_state.connection_status = "bad"
        except requests.exceptions.RequestException as exc:
            answer = f"⚠️ Could not reach the backend.\n\n`{exc}`"
            st.session_state.connection_status = "bad"
        except Exception as exc:  # noqa: BLE001
            answer = f"⚠️ Something went wrong.\n\n`{exc}`"

        # Typewriter effect (plain text stream, then final linked render).
        shown = ""
        for word in answer.split(" "):
            shown += word + " "
            placeholder.markdown(shown + "▌")
            time.sleep(0.012)
        placeholder.empty()

        a_ts = datetime.now().strftime("%H:%M")
        render_message(answer, citations, a_ts)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "ts": a_ts, "citations": citations}
    )
    st.rerun()
