"""PaperLeaf Books - Paige chat app (Streamlit)."""
import asyncio
import hmac
import html
import os
import re
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")


def _secret(name: str, default: str = "") -> str:
    """Read a setting from Streamlit secrets (cloud) or the .env file (laptop)."""
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:  # no secrets file locally
        pass
    return os.environ.get(name, default)


# Make the key available to Google ADK / Gemini
for _k in ("GOOGLE_API_KEY",):
    _v = _secret(_k)
    if _v:
        os.environ[_k] = _v
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")

from paige import agent as paige_agent  # noqa: E402
from paige import tickets_store as tickets  # noqa: E402

st.set_page_config(page_title="PaperLeaf Books Support", page_icon="🍃", layout="wide")

SUGGESTIONS = [
    "🚚 How much does delivery cost?",
    "↩️ What is your return policy?",
    "📍 How do I track my order?",
    "💳 Is cash on delivery available?",
    "🎁 Can I gift wrap a book?",
    "📦 My book arrived damaged",
]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Nunito:wght@400;600;700&display=swap');
:root { --cream:#FBF6EA; --cream2:#F3EAD3; --green:#2F5D3A; --green2:#3F7A4D; --ink:#2B2A26; --muted:#7A7566; --line:#E3D8BC; }
html, body, [class*="css"], .stApp { font-family:'Nunito', sans-serif; color:var(--ink); }
.stApp { background: var(--cream); }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { visibility:hidden; }
header[data-testid="stHeader"] { background:transparent; }
/* keep the arrow that re-opens the side panel visible and easy to see */
[data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] { visibility:visible !important; }
[data-testid="stSidebarCollapsedControl"] button, [data-testid="stExpandSidebarButton"] { background:var(--green); color:#fff; border-radius:10px; }
[data-testid="stSidebarCollapsedControl"] svg, [data-testid="stExpandSidebarButton"] svg { color:#fff; fill:#fff; }
.ticketnote { margin-top:8px; padding:6px 10px; background:#E5F1E7; color:var(--green); border-radius:10px; font-size:.85rem; }
.block-container { padding-top:1.2rem; max-width:860px; }
h1,h2,h3,.brand { font-family:'Playfair Display', serif !important; color:var(--green); }

.hero { background:linear-gradient(135deg,var(--green) 0%,var(--green2) 100%); color:#fff; border-radius:20px;
  padding:22px 26px; display:flex; align-items:center; gap:16px; box-shadow:0 6px 22px rgba(47,93,58,.25); margin-bottom:14px; }
.hero .logo { font-size:40px; background:rgba(255,255,255,.15); border-radius:50%; width:64px; height:64px;
  display:flex; align-items:center; justify-content:center; }
.hero h1 { color:#fff !important; margin:0; font-size:1.7rem; line-height:1.1; }
.hero p { margin:2px 0 0; opacity:.9; font-size:.95rem; }
.dot { display:inline-block; width:9px; height:9px; background:#8BE59B; border-radius:50%; margin-right:6px; }

.row { display:flex; margin:10px 0; gap:10px; align-items:flex-end; }
.row.user { justify-content:flex-end; }
.avatar { width:34px; height:34px; border-radius:50%; background:var(--green); color:#fff; display:flex;
  align-items:center; justify-content:center; font-size:17px; flex-shrink:0; }
.bubble { max-width:78%; padding:12px 16px; border-radius:18px; line-height:1.5; font-size:1rem; box-shadow:0 1px 4px rgba(0,0,0,.06); }
.bubble.paige { background:#fff; border:1px solid var(--line); border-bottom-left-radius:5px; }
.bubble.user { background:var(--green); color:#fff; border-bottom-right-radius:5px; }

.stButton > button { background:#fff; color:var(--green); border:1.5px solid var(--green2); border-radius:999px;
  padding:6px 14px; font-weight:600; width:100%; transition:all .15s; }
.stButton > button:hover { background:var(--green); color:#fff; border-color:var(--green); }

[data-testid="stSidebar"] { background:var(--cream2); border-right:1px solid var(--line); }
.ticket { background:#fff; border:1px solid var(--line); border-left:5px solid var(--green2); border-radius:12px;
  padding:10px 12px; margin-bottom:10px; font-size:.88rem; }
.ticket.high { border-left-color:#C0392B; }
.ticket .id { font-weight:700; color:var(--green); letter-spacing:.3px; }
.badge { float:right; font-size:.7rem; font-weight:700; padding:2px 8px; border-radius:99px; background:#E5F1E7; color:var(--green); }
.badge.high { background:#FBE3DF; color:#C0392B; }
.muted { color:var(--muted); font-size:.85rem; }
.lock-card { background:#fff; border:1px solid var(--line); border-radius:20px; padding:30px; text-align:center;
  box-shadow:0 6px 22px rgba(0,0,0,.06); margin-top:40px; }
[data-testid="stChatInput"] { border-radius:999px; }
.stForm [data-testid="stFormSubmitButton"] button { background:var(--green); color:#fff; border-color:var(--green); }
.stForm [data-testid="stFormSubmitButton"] button:hover { background:var(--green2); }
.stTextInput input { background:#fff; color:var(--ink); }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def to_html(text: str) -> str:
    """Safe formatting: escape everything, then allow **bold** and line breaks."""
    safe = html.escape(text)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
    safe = re.sub(r"(?<!\*)\*(?!\s)([^*\n]+?)\*(?!\*)", r"<i>\1</i>", safe)
    return safe.replace("\n", "<br>")


def render_message(role: str, text: str, ticket_ids=None):
    if role == "user":
        st.markdown(f'<div class="row user"><div class="bubble user">{to_html(text)}</div></div>', unsafe_allow_html=True)
    else:
        card = ""
        if ticket_ids:
            card = ('<div class="ticketnote">🎫 Ticket saved: <b>' + html.escape(", ".join(ticket_ids)) +
                    '</b> · see "Open tickets" in the side panel</div>')
        st.markdown(
            f'<div class="row"><div class="avatar">🍃</div><div class="bubble paige">{to_html(text)}{card}</div></div>',
            unsafe_allow_html=True,
        )


def my_open_tickets() -> list:
    """Open tickets from every chat in this visit (newest first)."""
    rows = []
    for sid in st.session_state.my_sessions:
        rows += tickets.open_tickets(sid)
    return sorted(rows, key=lambda r: (r["time"], r["ticket_id"]), reverse=True)


def hero():
    st.markdown(
        '<div class="hero"><div class="logo">🍃</div><div><h1>PaperLeaf Books Support</h1>'
        '<p><span class="dot"></span>Paige is online · Ask about delivery, orders, payments and returns</p></div></div>',
        unsafe_allow_html=True,
    )


# ---------------- Passcode gate ----------------
PASSCODE = _secret("APP_PASSCODE", "paperleaf123")

if not st.session_state.get("unlocked"):
    hero()
    st.markdown('<div class="lock-card"><h2 style="margin-top:0">🔒 Enter passcode</h2>'
                '<p class="muted">This assistant is protected. Please enter the passcode to chat with Paige.</p></div>',
                unsafe_allow_html=True)
    with st.form("lock"):
        code = st.text_input("Passcode", type="password", label_visibility="collapsed", placeholder="Passcode")
        go = st.form_submit_button("Unlock", use_container_width=True)
    if go:
        if hmac.compare_digest(code.encode(), PASSCODE.encode()):
            st.session_state.unlocked = True
            st.rerun()
        else:
            st.error("That passcode isn't right. Please try again.")
    st.stop()

# ---------------- Chat state ----------------
if "session_id" not in st.session_state:
    st.session_state.session_id = paige_agent.new_session_id()
    st.session_state.my_sessions = [st.session_state.session_id]
    st.session_state.messages = [{"role": "assistant", "content": paige_agent.GREETING}]
    st.session_state.pending = None


def reset_chat():
    st.session_state.session_id = paige_agent.new_session_id()
    st.session_state.my_sessions.append(st.session_state.session_id)
    st.session_state.messages = [{"role": "assistant", "content": paige_agent.GREETING}]
    st.session_state.pending = None


# ---------------- Sidebar: support tickets ----------------
with st.sidebar:
    st.markdown('<h2 style="margin-bottom:0">🎫 Open tickets</h2>', unsafe_allow_html=True)
    st.markdown('<p class="muted">Tickets you raise with Paige appear here.</p>', unsafe_allow_html=True)
    my_tickets = my_open_tickets()
    if not my_tickets:
        st.markdown('<div class="ticket"><span class="muted">No open tickets. If you need a person, '
                    'just ask Paige.</span></div>', unsafe_allow_html=True)
    for t in my_tickets:
        high = t["priority"] == "high"
        st.markdown(
            f'<div class="ticket {"high" if high else ""}"><span class="badge {"high" if high else ""}">{html.escape(t["priority"].title())}</span>'
            f'<div class="id">{html.escape(t["ticket_id"])}</div>'
            f'{html.escape(t["reason"].capitalize())}<br>'
            f'<span class="muted">{html.escape(t["customer_message"])}</span><br>'
            f'<span class="muted">{html.escape(t["time"])} · {html.escape(t["status"].title())}</span></div>',
            unsafe_allow_html=True,
        )
    st.divider()
    if st.button("✨ Start a new chat"):
        reset_chat()
        st.rerun()

# ---------------- Main chat ----------------
hero()

for m in st.session_state.messages:
    render_message(m["role"], m["content"], m.get("tickets"))

if len(st.session_state.messages) == 1 and not st.session_state.pending:
    st.markdown('<p class="muted" style="margin:14px 0 6px">Try asking:</p>', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, s in enumerate(SUGGESTIONS):
        if cols[i % 2].button(s, key=f"sug{i}"):
            st.session_state.pending = s.split(" ", 1)[1]
            st.rerun()

typed = st.chat_input("Type your message to Paige…")
prompt = typed or st.session_state.pending
st.session_state.pending = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    render_message("user", prompt)
    before = {t["ticket_id"] for t in my_open_tickets()}
    with st.spinner("Paige is typing…"):
        reply = asyncio.run(paige_agent.ask_paige(st.session_state.session_id, prompt))
    new_ids = [t["ticket_id"] for t in my_open_tickets() if t["ticket_id"] not in before]
    st.session_state.messages.append({"role": "assistant", "content": reply, "tickets": new_ids})
    st.rerun()
