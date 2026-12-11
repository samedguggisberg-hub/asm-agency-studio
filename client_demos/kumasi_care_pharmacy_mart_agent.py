import datetime
import hashlib
import hmac
import html
import logging
import os
import re
import time
import zipfile
from decimal import Decimal
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Kumasi Care Pharmacy & Mart \u2014 AI Concierge & Sales Suite", page_icon="🚀", layout="wide")

st.markdown(
    '''<style>
    :root, html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        color-scheme: dark !important;
        -webkit-text-size-adjust: 100%;
    }
    @media (max-width: 768px) {
        .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; min-width: 0 !important; }
        input:not([type="checkbox"]):not([type="radio"]), textarea, select { font-size: 16px !important; min-height: 44px !important; }
        button, [role="tab"], .stLinkButton > a, summary { min-width: 44px !important; min-height: 44px !important; }
        [data-testid="stExpander"] summary { box-sizing: border-box !important; min-height: 44px !important; }
        .stCheckbox label, .stRadio label { min-height: 44px !important; }
        [data-testid="stHorizontalBlock"] { flex-direction: column !important; } [data-testid="stColumn"] { width: 100% !important; flex: 1 1 100% !important; }
    }
    </style>''',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    /* === ASM_FORCE_CENTER_FIX === */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        width: 100% !important;
        max-width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    [data-testid="stMainBlockContainer"], section[data-testid="stMain"] > div.block-container, .block-container {
        width: 100% !important;
        max-width: 1280px !important;
        margin-left: auto !important;
        margin-right: auto !important;
        padding: 1.5rem 2rem 3rem 2rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
        border: 1px solid rgba(20, 184, 166, 0.32) !important;
        border-radius: 18px !important;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35) !important;
        padding: 1rem 1.15rem !important;
    }
    div[data-testid="stChatMessage"] {
        background: rgba(30, 41, 59, 0.65) !important;
        border: 1px solid rgba(148, 163, 184, 0.16) !important;
        border-radius: 16px !important;
        padding: 0.85rem 1rem !important;
        margin-bottom: 0.65rem !important;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background: linear-gradient(135deg, rgba(13, 148, 136, 0.25), rgba(15, 118, 110, 0.18)) !important;
        border-color: rgba(20, 184, 166, 0.45) !important;
        margin-left: 1.5rem !important;
    }
    div[data-testid="stColumn"] button[kind="secondary"] {
        border-radius: 999px !important;
        border: 1px solid rgba(20, 184, 166, 0.38) !important;
        background: rgba(13, 148, 136, 0.12) !important;
        color: #ccfbf1 !important;
    }
    div[data-testid="stChatInput"] > div {
        border-radius: 999px !important;
        border: 1px solid rgba(20, 184, 166, 0.45) !important;
        background: rgba(15, 23, 42, 0.95) !important;
    }
    
/* === Full-Width Centered Container === */
section[data-testid="stMain"] .block-container {
    max-width: 1260px !important;
    padding-top: 1.5rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    margin: 0 auto !important;
}
@media (max-width: 768px) {
    section[data-testid="stMain"] .block-container {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        padding: 1rem 0.75rem 2rem !important;
    }
}

</style>
    """,
    unsafe_allow_html=True,
)

from cloud_memory import load_shared_memory, save_shared_memory

try:
    from cloud_memory import holds_secret_key
except ImportError:  # an older cloud_memory.py without the check
    def holds_secret_key():
        return False

from global_booking import (
    build_whatsapp_link,
    normalize_international_phone,
    render_global_confirmation_actions,
    send_owner_email_alert,
)
from pharmacy_cart import calculate_cart_total, format_currency
from sales_upload import EmptySalesUploadError, parse_sales_upload

CLIENT_ID = "kumasi_care_pharmacy_mart"
BUSINESS_NAME = "Kumasi Care Pharmacy & Mart"
INDUSTRY = "Retail Pharmacy & Healthcare BI"
LOCATION = "Adum, Kumasi, Ghana"
BUSINESS_WHATSAPP = "233554044168"
OWNER_EMAIL = ""
SERVICES_INFO = "- Prescription Refill & OTC Medicine — From GHS 20\n- Blood Pressure & Malaria Rapid Test — GHS 35\n- Skincare & Wellness Consultation — GHS 50\n- Same-Day Kumasi Rider Delivery — GHS 25\n- Operating Hours — Monday to Saturday, 8:00 AM – 9:00 PM"
CONVERSION_GOAL = "Quick Order & WhatsApp Checkout"
ACCENT_COLOR = "#0d9488"
CLIENT_URL = ""
WHITE_LABEL = False


def get_secret(name, default=""):
    val = os.environ.get(name, "").strip().strip('"').strip("'")
    if val:
        return val
    try:
        return str(st.secrets.get(name, default)).strip().strip('"').strip("'")
    except Exception:
        return default


OWNER_EMAIL = get_secret(f"{CLIENT_ID.upper()}_OWNER_EMAIL")


def _storage_status(source):
    source_text = str(source or "").strip()
    lowered = source_text.lower()
    if "supabase" in lowered:
        return "Supabase Cloud"
    if "json" in lowered or "csv" in lowered or "local" in lowered:
        return "Local JSON/CSV Backup"
    if lowered in {"empty", "no records"}:
        return "Local JSON/CSV Backup"
    return source_text or "Not yet determined"


def render_runtime_status():
    status_slot.caption("● ASM DigPro AI Assistant • Ready")


status_slot = st.empty()
render_runtime_status()


def call_groq_chat(system_prompt, messages, temperature=0.35, max_tokens=700):
    groq_key = get_secret("GROQ_API_KEY")
    if not groq_key:
        return None
    chat_url = GROQ_CHAT_URL
    headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
    for m_name in GROQ_MODELS:
        try:
            res = requests.post(
                chat_url,
                headers=headers,
                json={
                    "model": m_name,
                    "messages": [{"role": "system", "content": system_prompt}] + messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
                timeout=30,
            )
            if res.status_code == 200:
                choices = (res.json() or {}).get("choices") or []
                first = next(iter(choices), {})
                text = str(first.get("message", {}).get("content", "")).strip()
                if text:
                    st.session_state["pharmacy_engine_runtime"] = "Groq Cloud"
                    render_runtime_status()
                    return text
            logging.warning(
                "Groq chat request returned HTTP %s for configured model %s.",
                res.status_code,
                m_name,
            )
        except requests.RequestException as error:
            logging.warning("Groq chat request failed: %s", error)
        except (ValueError, AttributeError, TypeError) as error:
            logging.warning("Groq returned invalid chat data: %s", error)
    return None


GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS = [
    m.strip()
    for m in (get_secret("GROQ_MODELS") or "llama-3.1-8b-instant,llama-3.3-70b-versatile").split(",")
    if m.strip()
]
RATE_LIMIT_REPLY = (
    "We are getting a lot of messages right now. Please use the booking form or WhatsApp "
    "and the team will help you directly."
)
PIN_MAX_FAILS = 5
PIN_WINDOW_SECONDS = 300


def pin_matches(entered):
    entered_bytes = str(entered).encode("utf-8")
    override = get_secret(f"{CLIENT_ID.upper()}_PIN")
    return bool(override) and hmac.compare_digest(
        entered_bytes, override.encode("utf-8")
    )


@st.cache_resource
def _login_fail_log():
    # Wrong-PIN times, shared by every visitor of this running app.
    return []


def login_lock_remaining():
    now = time.time()
    log = _login_fail_log()
    log[:] = [t for t in log if now - t < PIN_WINDOW_SECONDS]
    if len(log) >= PIN_MAX_FAILS:
        return int(PIN_WINDOW_SECONDS - (now - log[0])) + 1
    return 0


def record_login_failure(attempt):
    # The same wrong text, left in the box while the page reruns, counts once.
    if st.session_state.get("_last_bad_pin") != attempt:
        st.session_state["_last_bad_pin"] = attempt
        _login_fail_log().append(time.time())


@st.cache_resource
def _rate_log():
    return {}


def allow_action(name, session_limit, shared_limit, window_seconds):
    # Counts actions per visitor session and across all visitors. A determined attacker can open
    # many sessions, so the shared limit is the real cap on AI cost and owner emails.
    now = time.time()
    key = "_rl_" + name
    mine = [t for t in st.session_state.get(key, []) if now - t < window_seconds]
    shared = _rate_log().setdefault(name, [])
    shared[:] = [t for t in shared if now - t < window_seconds]
    if len(mine) >= session_limit or len(shared) >= shared_limit:
        st.session_state[key] = mine
        return False
    mine.append(now)
    shared.append(now)
    st.session_state[key] = mine
    return True


def save_memory(client_id, memory_type, content):
    try:
        result = save_shared_memory(client_id, memory_type, content)
    except Exception as error:
        logging.warning("Could not save pharmacy request: %s", error)
        return False, "The request could not be saved."
    if isinstance(result, tuple) and len(result) == 2:
        saved, source = bool(result[0]), str(result[1])
    else:
        saved, source = bool(result), str(result)
    if saved:
        st.session_state["pharmacy_storage_runtime"] = _storage_status(source)
        load_public_memories.clear()
        render_runtime_status()
    return saved, source


PUBLIC_MEMORY_TYPE = "faq_or_price_update"


@st.cache_data(ttl=30, show_spinner=False)
def load_public_memories(client_id, limit):
    # Only owner-approved FAQ and price notes reach the AI and the public page.
    # Bookings (lead_log) and spreadsheet insights (analyst_log) are never loaded here.
    try:
        items, source = load_shared_memory(
            client_id=client_id, memory_type=PUBLIC_MEMORY_TYPE, limit=limit
        )
        return [str(x) for x in (items or [])], str(source)
    except Exception as error:
        return [], f"unavailable ({type(error).__name__})"


def transcribe_voice_note(audio_bytes: bytes, file_name: str = "voice.wav", mime_type: str = "audio/wav") -> str:
    groq_key = get_secret("GROQ_API_KEY")
    if not groq_key:
        st.session_state["voice_err_hint"] = "Voice input is temporarily unavailable. Please type your message below."
        return ""
    if not audio_bytes or len(audio_bytes) < 150:
        st.session_state["voice_err_hint"] = "Recording was too short — speak for 2–3 seconds and tap Stop."
        return ""
    hdr = audio_bytes[:4]
    if hdr == b"RIFF":
        fname, mtype = "voice.wav", "audio/wav"
    elif hdr == b"OggS":
        fname, mtype = "voice.ogg", "audio/ogg"
    elif hdr == b"\x1aE\xdf\xa3":
        fname, mtype = "voice.webm", "audio/webm"
    else:
        fname = (file_name or "voice.wav").strip()
        mtype = (mime_type or "audio/wav").strip()
    for w_model in ("whisper-large-v3-turbo", "whisper-large-v3"):
        for _attempt in range(2):
            try:
                res = requests.post(
                    GROQ_CHAT_URL.replace("/chat/completions", "/audio/transcriptions"),
                    headers={"Authorization": f"Bearer {groq_key}"},
                    files={"file": (fname, audio_bytes, mtype)},
                    data={"model": w_model, "response_format": "json"},
                    timeout=30,
                )
                if res.status_code == 200:
                    txt = str(res.json().get("text", "")).strip()
                    if txt:
                        st.session_state["voice_err_hint"] = ""
                        return txt
                elif res.status_code in (500, 502, 503):
                    continue
                else:
                    st.session_state["voice_err_hint"] = f"Voice API status {res.status_code} — please try again or type."
                    break
            except Exception as exc:
                st.session_state["voice_err_hint"] = f"Voice network error ({type(exc).__name__}) — try typing below."
    return ""

def synthesize_reply_audio(reply_text: str, lang_hint: str = ""):
    clean_txt = re.sub(r"[\*#_`>\[\]]+", "", str(reply_text or "")).strip()
    if not clean_txt:
        return None
    low = clean_txt.lower()
    if any(w in low for w in ("akwaaba", "yɛwɔ", "nnuro", "hyehyɛ", "ojekoo", "wòezɔ", "antire", "sannu", "wetin", "dey for you", "edur fofor")):
        return None
    voice = "en-GH-AbeoNeural"
    if any(w in low for w in ("bonjour", "voici", "bienvenue", "ordonnance", "livraison", "réservation")):
        voice = "fr-FR-HenriNeural"
    elif any(w in low for w in ("hola", "bienvenido", "recarga", "entrega", "reserva", "precios")):
        voice = "es-ES-AlvaroNeural"
    elif any(c in clean_txt for c in "ابتسعم"):
        voice = "ar-SA-HamedNeural"
    try:
        import asyncio
        import edge_tts
        async def _gen(v_name: str) -> bytes:
            comm = edge_tts.Communicate(clean_txt[:550], v_name)
            chunks = []
            async for ch in comm.stream():
                if ch["type"] == "audio":
                    chunks.append(ch["data"])
            return b"".join(chunks)
        try:
            audio_out = asyncio.run(_gen(voice))
        except Exception:
            audio_out = asyncio.run(_gen("en-US-AndrewNeural"))
        return audio_out if audio_out else None
    except Exception:
        return None

def ask_concierge(messages, live_updates):
    updates_block = "\n".join(f"- {u}" for u in live_updates) if live_updates else "- Standard hours and pricing apply."
    _lang_directive = "Detect the exact language or Ghanaian dialect the customer writes in (English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, French, Spanish, or Arabic) and reply 100% in that same language. If you do not recognize or support the language, reply in clear English by default."
    for _u in live_updates:
        if str(_u).startswith("IMPORTANT: Reply naturally in "):
            _lang_directive = str(_u) + " Write your entire response in that language."
            break
    system_prompt = (
        f"CRITICAL LANGUAGE INSTRUCTION: {_lang_directive}\n"
        f"You are the friendly, professional AI concierge for {BUSINESS_NAME} ({INDUSTRY}) in {LOCATION}.\n"
        f"Services, Prices & Hours:\n{SERVICES_INFO}\n\n"
        f"Live Business Updates & FAQs:\n{updates_block}\n\n"
        f"Primary Goal: {CONVERSION_GOAL}. Answer directly using only the prices and details above, "
        "and encourage visitors to use the booking form on the right to lock in their slot.\n"
        "Rules: You are an automated assistant. If the answer is not in the details above, say you are not sure "
        "and suggest contacting the business. Never invent prices, hours or availability. Do not give medical, "
        "legal or financial advice. Never share information about other customers or bookings.\n"
        "LANGUAGE RULE: Automatically detect the language or local dialect the customer writes in "
        "(such as English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, "
        "French, Spanish, or Arabic) and ALWAYS reply naturally in that exact same language unless "
        "an explicit reply language override is given in the live updates above."
    )
    ai_reply = call_groq_chat(system_prompt, messages, temperature=0.4, max_tokens=600)
    if ai_reply:
        return ai_reply
    st.session_state["pharmacy_engine_runtime"] = "Deterministic multilingual fallback"
    render_runtime_status()
    from multilingual_fallback import multilingual_fallback
    return multilingual_fallback(BUSINESS_NAME, SERVICES_INFO, messages, live_updates)


def analyze_with_ai(summary_text, user_question, business_notes):
    sys_msg = (
        f"You are the dedicated AI Data & Chart Analyst for {BUSINESS_NAME} ({INDUSTRY}) in {LOCATION}.\n"
        f"Business Context:\n{SERVICES_INFO}\n\n"
        f"Live Agency/Client Notes:\n{business_notes}\n\n"
        "Give clear, concise insights using bullet points and exact numbers from the spreadsheet summary. "
        "Use only numbers that appear in the summary, and say when something cannot be determined from it."
    )
    ai_insight = call_groq_chat(
        sys_msg,
        [{"role": "user", "content": f"Spreadsheet Summary:\n{summary_text}\n\nQuestion: {user_question}"}],
        temperature=0.2,
        max_tokens=700,
    )
    if not ai_insight:
        st.session_state["pharmacy_engine_runtime"] = (
            "AI insights unavailable"
        )
        render_runtime_status()
        return "AI insights are temporarily unavailable. Please try again later."
    return ai_insight

client_link_html = (
    f' &bull; <a href="{html.escape(CLIENT_URL, quote=True)}" target="_blank" '
    'style="color:#ffffff; text-decoration:underline; font-weight:600;">🌐 Official Page</a>'
    if CLIENT_URL
    else ""
)

st.markdown(
    "<style>"
    "#MainMenu {visibility: hidden;}"
    "header[data-testid='stHeader'] {background: transparent;}"
    "footer {visibility: hidden;}"
    f".asm-hero {{padding: 24px 28px; border-radius: 16px; color: #ffffff; margin-bottom: 18px; background: linear-gradient(125deg, #0f172a 0%, #1e293b 45%, {ACCENT_COLOR} 100%);}}"
    ".asm-footer {margin-top: 36px; padding: 16px 0; border-top: 1px solid rgba(148, 163, 184, 0.22); text-align: center; font-size: 13px; color: #64748b;}"
    f".asm-footer a {{color: {ACCENT_COLOR}; text-decoration: none; font-weight: 600; margin: 0 8px;}}"
    "@media (max-width: 768px) { .asm-footer a, .asm-hero a { display: inline-flex; align-items: center; min-height: 44px; } }"
    "</style>"
    '<div class="asm-hero">'
    f'<p style="margin:0; font-size:12px; font-weight:700;">🚀 PRO BUSINESS SUITE &bull; {html.escape(INDUSTRY.upper())}</p>'
    f'<h1 style="margin:8px 0 4px; font-size:28px; color:#ffffff;">{html.escape(BUSINESS_NAME)}</h1>'
    f'<p style="margin:0; font-size:14.5px; color:#e2e8f0;">📍 {html.escape(LOCATION)}{client_link_html} &bull; AI Customer Concierge &amp; Sales Analytics</p>'
    "</div>",
    unsafe_allow_html=True,
)

owner_pin_entered = str(st.session_state.get("owner_portal_pin", "") or "")
owner_ok = False
owner_msg = ""
if owner_pin_entered:
    wait_seconds = login_lock_remaining()
    if wait_seconds:
        owner_msg = f"Too many wrong PIN attempts. Try again in about {wait_seconds} seconds."
    elif pin_matches(owner_pin_entered):
        owner_ok = True
    else:
        owner_msg = "Incorrect Staff PIN."
        record_login_failure(owner_pin_entered)

live_memories, mem_source = load_public_memories(CLIENT_ID, 15)
st.session_state["pharmacy_storage_runtime"] = _storage_status(mem_source)
render_runtime_status()
notes_block = "\n".join(f"- {n}" for n in live_memories) if live_memories else "- None"

tab_public, tab_analytics, tab_owner = st.tabs(
    [
        f"💬 Concierge & {CONVERSION_GOAL}",
        "📊 Sales & Chart Analytics Studio",
        "🔐 Receptionist & Owner Portal",
    ]
)

with tab_public:
    col_chat, col_form = st.columns([1.3, 1])
    with col_chat:
        h_title, h_clear = st.columns([3, 1])
        h_title.subheader("💬 Ask Our Virtual Concierge")
        if h_clear.button("🗑️ Clear", key="clear_chat_btn", width="stretch"):
            st.session_state["chat_history"] = [
                {"role": "assistant", "content": f"Welcome to {BUSINESS_NAME}! How can I help you today?"}
            ]
            st.rerun()
        st.caption("Live catalog & pharmacy hours active")
        st.markdown('<div style="display:flex;align-items:center;justify-content:space-between;background:linear-gradient(90deg,rgba(13,148,136,0.25),rgba(15,23,42,0.95));border:1px solid rgba(45,212,191,0.32);border-radius:12px;padding:9px 14px;margin:4px 0 10px 0;"><div style="display:flex;align-items:center;gap:9px;"><span style="width:9px;height:9px;border-radius:50%;background:#10b981;box-shadow:0 0 8px #10b981;display:inline-block;"></span><span style="font-weight:600;color:#f8fafc;font-size:0.92rem;">Live Online Concierge</span></div><span style="font-size:0.8rem;color:#5eead4;background:rgba(13,148,136,0.2);border:1px solid rgba(45,212,191,0.3);border-radius:999px;padding:2px 10px;">🟢 Online 24/7</span></div>', unsafe_allow_html=True)
        chat_lang = "Auto-Detect Visitor Language"

        q1, q2, q3 = st.columns(3)
        quick_prompt = None
        if q1.button("💰 Services & Prices", width="stretch"):
            quick_prompt = "What services do you offer and what are your prices?"
        if q2.button("🕒 Hours & Location", width="stretch"):
            quick_prompt = "What are your opening hours and exact location?"
        if q3.button("🛵 Pickup & Delivery", width="stretch"):
            quick_prompt = "How do I place an order for pickup or delivery?"

        st.session_state.setdefault(
            "chat_history",
            [{"role": "assistant", "content": f"Welcome to {BUSINESS_NAME}! How can I help you today?"}],
        )
        box = st.container(height=340)
        with box:
            for m in st.session_state["chat_history"]:
                icon = "🤖" if m["role"] == "assistant" else "👤"
                st.chat_message(m["role"], avatar=icon).write(m["content"])

        in_col, mic_col = st.columns([2.2, 1], vertical_alignment="center")
        with in_col:
            typed_prompt = st.chat_input("Type or speak your question...")
        voice_prompt = None
        class _AudioPayload:
            def __init__(self, data, name="voice.webm", mime="audio/webm"):
                self._data = data
                self.name = name
                self.type = mime
            def getvalue(self):
                return self._data

        def press_and_hold_mic(key_prefix="concierge_voice_mic"):
            import base64
            import streamlit.components.v1 as components

            b64_key = f"{key_prefix}_b64_payload"
            if b64_key not in st.session_state:
                st.session_state[b64_key] = ""

            raw_b64 = st.text_input(
                "Voice payload",
                key=f"{key_prefix}_bridge",
                label_visibility="collapsed",
                placeholder="",
            )
            st.markdown(
                '<style>div[data-testid="stTextInput"]:has(input[aria-label="Voice payload"]){position:absolute;left:-9999px;height:0;overflow:hidden;opacity:0;}</style>',
                unsafe_allow_html=True,
            )

            ptt_html = """
            <div style="font-family:sans-serif;">
              <button id="pttBtn" type="button"
                style="width:100%;padding:11px 14px;border-radius:12px;border:1px solid #0d9488;
                       background:linear-gradient(135deg,#0f172a,#111827);color:#f8fafc;
                       font-weight:700;font-size:14px;cursor:pointer;user-select:none;
                       -webkit-user-select:none;touch-action:none;transition:all 0.15s ease;">
                🎙️ Hold to Speak
              </button>
              <div id="pttFallbackNote" style="display:none;font-size:11px;color:#fbbf24;margin-top:4px;">
                Mic restricted in this browser — use tap recorder below.
              </div>
            </div>
            <script>
              const btn = document.getElementById("pttBtn");
              let mediaRecorder = null;
              let chunks = [];
              let stream = null;

              function sendToStreamlit(b64) {
                const inputs = window.parent.document.querySelectorAll('input[aria-label="Voice payload"]');
                if (!inputs.length) return;
                const inp = inputs[inputs.length - 1];
                const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                nativeSetter.call(inp, b64);
                inp.dispatchEvent(new Event("input", { bubbles: true }));
                inp.dispatchEvent(new Event("change", { bubbles: true }));
                inp.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", code: "Enter", keyCode: 13, bubbles: true }));
              }

              async function startHold(e) {
                e.preventDefault();
                try {
                  stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                  chunks = [];
                  mediaRecorder = new MediaRecorder(stream);
                  mediaRecorder.ondataavailable = (ev) => { if (ev.data.size > 0) chunks.push(ev.data); };
                  mediaRecorder.onstop = () => {
                    const blob = new Blob(chunks, { type: "audio/webm" });
                    const reader = new FileReader();
                    reader.onloadend = () => {
                      const b64 = reader.result.split(",")[1] || "";
                      sendToStreamlit(b64);
                    };
                    reader.readAsDataURL(blob);
                    if (stream) stream.getTracks().forEach(t => t.stop());
                  };
                  mediaRecorder.start();
                  btn.textContent = "🔴 Release to Send";
                  btn.style.background = "linear-gradient(135deg,#991b1b,#dc2626)";
                  btn.style.borderColor = "#f87171";
                } catch (err) {
                  btn.style.display = "none";
                  document.getElementById("pttFallbackNote").style.display = "block";
                }
              }

              function stopHold(e) {
                e.preventDefault();
                if (mediaRecorder && mediaRecorder.state === "recording") {
                  mediaRecorder.stop();
                  btn.textContent = "⏳ Sending...";
                  btn.style.background = "linear-gradient(135deg,#0f766e,#0d9488)";
                  btn.style.borderColor = "#2dd4bf";
                }
              }

              btn.addEventListener("pointerdown", startHold);
              btn.addEventListener("pointerup", stopHold);
              btn.addEventListener("pointercancel", stopHold);
            </script>
            """
            components.html(ptt_html, height=54)

            if raw_b64 and raw_b64 != st.session_state[b64_key]:
                st.session_state[b64_key] = raw_b64
                try:
                    return _AudioPayload(base64.b64decode(raw_b64), "voice.webm", "audio/webm")
                except Exception:
                    return None

            if hasattr(st, "audio_input") and st.toggle("Tap mic fallback", value=False, key=f"{key_prefix}_use_fb"):
                fb = st.audio_input("🎙️ Tap Mic", label_visibility="collapsed", key=f"{key_prefix}_fb")
                if fb is not None:
                    return fb
            return None

        with mic_col:
            if True:
                audio_note = press_and_hold_mic("concierge_voice_mic")
                if audio_note is not None:
                    raw_audio = audio_note.getvalue()
                    audio_sig = hashlib.sha256(raw_audio).hexdigest()
                    if st.session_state.get("last_voice_sig") != audio_sig:
                        st.session_state["last_voice_sig"] = audio_sig
                        with st.spinner("🎧 Listening..."):
                            voice_prompt = transcribe_voice_note(raw_audio, getattr(audio_note, "name", "voice.wav"), getattr(audio_note, "type", "audio/wav"))
                        if not voice_prompt:
                            st.warning(st.session_state.get("voice_err_hint") or "Could not hear clearly — try speaking for 2–3 seconds or type.")
        is_voice_turn = bool(voice_prompt and not typed_prompt)
        _raw_cand = (typed_prompt or voice_prompt or quick_prompt or '').strip()
        active_prompt = _raw_cand if len(re.sub(r'[\W_]+', '', _raw_cand)) >= 2 else None
        active_prompt = active_prompt[:500] if active_prompt else active_prompt
        if active_prompt:
            st.session_state["chat_history"].append({"role": "user", "content": active_prompt})
            with box:
                st.chat_message("user", avatar="👤").write(active_prompt)
                with st.chat_message("assistant", avatar="🤖"):
                    with st.spinner("Checking details..."):
                        if allow_action("chat", 30, 300, 3600):
                            _lang_note = f"IMPORTANT: Reply naturally in {chat_lang}." if chat_lang != "Auto-Detect Visitor Language" else ""
                            _mem_with_lang = ([_lang_note] + list(live_memories)) if _lang_note else live_memories
                            reply = ask_concierge(st.session_state["chat_history"][-8:], _mem_with_lang)
                        else:
                            reply = RATE_LIMIT_REPLY
                        st.write(reply)
                        if is_voice_turn:
                            _auto_mp3 = synthesize_reply_audio(reply, chat_lang)
                            if _auto_mp3:
                                st.session_state["last_reply_audio"] = _auto_mp3
                                st.session_state["last_reply_tts_text"] = ""
                                st.audio(_auto_mp3, format="audio/mp3", autoplay=True)
                            else:
                                st.session_state["last_reply_audio"] = None
                                st.session_state["last_reply_tts_text"] = re.sub(r"[\*#_`>\[\]]+", "", reply)[:320]
            st.session_state["chat_history"].append({"role": "assistant", "content": reply})
        if st.session_state.get("last_reply_audio"):
            st.audio(st.session_state["last_reply_audio"], format="audio/mp3")
        elif st.session_state.get("last_reply_tts_text"):
            import json as _json, streamlit.components.v1 as _tts_comp
            _spoken = _json.dumps(st.session_state["last_reply_tts_text"])
            _tts_comp.html(f"<script>try{{window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance({_spoken});u.rate=1.0;window.speechSynthesis.speak(u);}}catch(e){{}}</script>", height=0)
            st.session_state["last_reply_tts_text"] = ""
        _last_a = next((m["content"] for m in reversed(st.session_state.get("chat_history", [])) if m.get("role") == "assistant"), "")
        _wa_d = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
        if _last_a and _wa_d and len(st.session_state.get("chat_history", [])) > 1:
            _q_wa = build_whatsapp_link(
                _wa_d, f"Hi {BUSINESS_NAME}, following up on: {_last_a[:220]}"
            )
            st.link_button("📲 Continue This Inquiry on WhatsApp", _q_wa, width="stretch")

        with st.expander("📎 Attachments", expanded=False):
            st.info(
                "File attachments are not delivered by this demo. Please share files "
                "directly with the business over WhatsApp; do not upload sensitive files here."
            )

        wa_clean = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
        if wa_clean:
            direct_wa = build_whatsapp_link(
                wa_clean,
                f"Hello {BUSINESS_NAME}, I have a question from your website.",
            )
            st.link_button("📲 Prefer WhatsApp? Chat With Us Directly", direct_wa, width="stretch")

    with col_form:
        st.subheader(f"📅 {CONVERSION_GOAL}")
        with st.container(border=True):
            st.markdown("**Services & Hours**")
            st.markdown(SERVICES_INFO)
            _catalog_items = {}
            for _raw_ln in SERVICES_INFO.splitlines():
                _m_price = re.search(r"^[-•*]\s*(.+?)\s*[—:-]\s*(?:From\s*)?(?:GHS|₵)\s*(\d+(?:\.\d+)?)", _raw_ln.strip(), flags=re.I)
                if _m_price:
                    _label = f"{_m_price.group(1).strip()} (GHS {_m_price.group(2)})"
                    _catalog_items[_label] = Decimal(_m_price.group(2))
            if _catalog_items and re.sub(r"\D", "", BUSINESS_WHATSAPP or ""):
                st.divider()
                st.markdown("**🛒 Quick Order Cart & Instant WhatsApp Checkout**")
                _picked = st.multiselect(
                    "Select items / services to order:",
                    list(_catalog_items.keys()),
                    key="quick_order_cart_items",
                )
                if _picked:
                    _total_ghs = calculate_cart_total(_picked, _catalog_items)
                    _formatted_total = format_currency(_total_ghs, "GHS")
                    st.success(f"**Estimated Total: {_formatted_total}**")
                    _wa_num = re.sub(r"\D", "", BUSINESS_WHATSAPP)
                    _order_msg = (
                        f"Hello {BUSINESS_NAME}, I would like to place an order:\n"
                        + "\n".join(f"- {x}" for x in _picked)
                        + f"\nEstimated Total: {_formatted_total}"
                    )
                    _cart_wa_url = build_whatsapp_link(_wa_num, _order_msg)
                    st.link_button(f"📲 Send Order to WhatsApp ({_formatted_total})", _cart_wa_url, width="stretch")

        st.caption(f"Your details are used only to respond to this request. Contact {BUSINESS_NAME} to ask for them to be removed.")
        with st.form("booking_form", clear_on_submit=False):
            cust_name = st.text_input("Full Name", max_chars=80)
            cust_phone = st.text_input("International Phone / WhatsApp (e.g. 055... or +44...)", max_chars=30)
            pref_date = st.date_input("Preferred Pickup / Delivery Date", value=datetime.date.today() + datetime.timedelta(days=1), min_value=datetime.date.today())
            pref_time = st.time_input("Preferred Pickup / Delivery Time", value=datetime.time(10, 0))
            details = st.text_area("Order Items & Pickup or Delivery Address", height=90, max_chars=500)
            consent = st.checkbox(f"I agree that {BUSINESS_NAME} may store my name and phone number to respond to this request.", key="booking_consent")
            submitted = st.form_submit_button("✅ Confirm & Continue", width="stretch")

        if submitted:
            phone_digits = re.sub(r"\D", "", cust_phone)
            if not cust_name.strip() or not cust_phone.strip():
                st.warning("Please enter your full name and phone number.")
            elif not 8 <= len(phone_digits) <= 15:
                st.warning("Please enter a valid phone number, for example 0241234567 or +447700900077.")
            elif not consent:
                st.warning("Please tick the consent box so we can store your details and reply.")
            elif not allow_action("booking", 3, 40, 3600):
                st.warning("Too many requests right now. Please contact us on WhatsApp instead.")
            else:
                intl_phone = normalize_international_phone(cust_phone, default_country_code="233")
                formatted_phone = f"+{intl_phone}" if intl_phone else cust_phone.strip()
                appt_dt = datetime.datetime.combine(pref_date, pref_time)
                summary_text = (
                    f"Name: {cust_name.strip()} | Phone: {formatted_phone} | "
                    f"Date: {appt_dt.strftime('%Y-%m-%d %H:%M')} | Details: {details.strip() or 'General inquiry'}"
                )
                ok, backend_msg = save_memory(CLIENT_ID, "lead_log", summary_text)
                if ok:
                    st.success("Your request has been received.")
                    _rcpt_html = (
                        f"<html><body style='font-family:Arial,sans-serif;max-width:520px;margin:24px auto;padding:20px;border:1px solid #cbd5e1;border-radius:12px;'>"
                        f"<h2 style='margin:0 0 6px;color:#0f172a;'>{html.escape(BUSINESS_NAME)}</h2>"
                        f"<p style='margin:0 0 14px;color:#475569;font-size:13px;'>{html.escape(LOCATION)} &bull; Official Booking &amp; Order Receipt</p><hr/>"
                        f"<p><strong>Customer:</strong> {html.escape(cust_name.strip())}<br/>"
                        f"<strong>Phone / WhatsApp:</strong> {html.escape(formatted_phone)}<br/>"
                        f"<strong>Scheduled Date &amp; Time:</strong> {appt_dt.strftime('%Y-%m-%d %H:%M')}<br/>"
                        f"<strong>Service / Order Details:</strong> {html.escape(details.strip() or CONVERSION_GOAL)}</p><hr/>"
                        f"<p style='font-size:12px;color:#64748b;'>Generated automatically by ASM DigPro AI Concierge. Open in any browser and press Ctrl+P to save as PDF.</p>"
                        f"</body></html>"
                    )
                    st.download_button("🧾 Download Printable Receipt (Print / Save PDF)", data=_rcpt_html.encode("utf-8"), file_name=f"{CLIENT_ID}_receipt.html", mime="text/html", width="stretch")
                else:
                    logging.warning("Could not persist pharmacy request: %s", backend_msg)
                    st.error("We couldn't save your request just now. Please try WhatsApp or try again later.")
                try:
                    send_owner_email_alert(
                        owner_email=OWNER_EMAIL,
                        subject=f"New Request: {cust_name.strip()} — {BUSINESS_NAME}",
                        body_text=summary_text,
                    )
                except Exception as error:
                    print(f"Owner alert failed: {type(error).__name__}")
                try:
                    render_global_confirmation_actions(
                        business_name=BUSINESS_NAME,
                        business_whatsapp=BUSINESS_WHATSAPP,
                        location=LOCATION,
                        customer_name=cust_name.strip(),
                        customer_phone=formatted_phone,
                        service_summary=details.strip() or CONVERSION_GOAL,
                        appointment_dt=appt_dt,
                    )
                except Exception as error:
                    print(f"Confirmation actions failed: {type(error).__name__}")
                    st.info("Your request was received. The business will contact you.")

with tab_analytics:
    if not owner_ok:
        st.info("🔐 The sales analytics studio is private. Enter the staff PIN in the Receptionist & Owner Portal tab to unlock it.")
    else:
        st.subheader("📊 Sales & Operations Chart Studio")
        up_col, sample_col = st.columns([2, 1])
        with up_col:
            uploaded = st.file_uploader("Upload CSV or Excel (.xlsx) Report:", type=["csv", "xlsx"])
        with sample_col:
            sample_csv = (
                "Date,Branch,Product,Units_Sold,Revenue_GHS\n"
                "2026-11-01,Adum,Vitamin C Pack,45,1350\n"
                "2026-11-02,Ahodwo,Pain Relief Gel,30,1200\n"
                "2026-11-03,Adum,First Aid Kit,18,2700\n"
                "2026-11-04,Bantama,Blood Pressure Monitor,12,4200\n"
                "2026-11-05,Ahodwo,Vitamin C Pack,52,1560\n"
            )
            st.write("")
            st.download_button("📥 Download Sample Sales CSV", data=sample_csv.encode("utf-8"), file_name="sample_business_sales.csv", mime="text/csv", width="stretch")

        if uploaded:
            raw_upload = uploaded.getvalue()
            upload_fingerprint = hashlib.sha256(
                uploaded.name.encode("utf-8") + b"\0" + raw_upload
            ).hexdigest()
            cached_upload = st.session_state.get("pharmacy_sales_upload")
            read_failed = False
            try:
                if (
                    isinstance(cached_upload, dict)
                    and cached_upload.get("fingerprint") == upload_fingerprint
                ):
                    df = cached_upload["dataframe"].copy()
                else:
                    with st.spinner("Reading the uploaded report..."):
                        df = parse_sales_upload(uploaded.name, raw_upload)
                    st.session_state["pharmacy_sales_upload"] = {
                        "fingerprint": upload_fingerprint,
                        "dataframe": df,
                    }
            except (
                EmptySalesUploadError,
                ValueError,
                OSError,
                ImportError,
                zipfile.BadZipFile,
            ) as read_err:
                logging.warning("Could not read pharmacy report: %s", read_err)
                st.error("We couldn't read that report. Check that it is a valid CSV or Excel file and try again.")
                df = pd.DataFrame()
                read_failed = True
            if df.empty and len(df.columns) and not read_failed:
                st.info("The spreadsheet has headers but no data rows to analyze.")
            elif df.empty and not read_failed:
                st.info("Upload a non-empty CSV or Excel report to start the analysis.")

            if not df.empty:
                all_cols = df.columns.tolist()
                num_cols = df.select_dtypes(include="number").columns.tolist()
                c_x, c_y, c_type = st.columns(3)
                x_col = c_x.selectbox("Category / Date (X-Axis):", all_cols)
                y_col = c_y.selectbox("Metric / Value (Y-Axis):", num_cols if num_cols else all_cols)
                chart_type = c_type.selectbox("Chart Type:", ["Bar Chart", "Line Chart", "Area Chart"])

                k1, k2, k3, k4 = st.columns(4)
                k1.metric("📄 Total Records", f"{len(df):,}")
                if num_cols and y_col in num_cols:
                    total_val = df[y_col].sum()
                    avg_val = df[y_col].mean()
                    grouped_series = df.groupby(x_col)[y_col].sum()
                    top_cat = str(grouped_series.idxmax()) if not grouped_series.empty else "N/A"
                    currency = (
                        "GHS"
                        if "GHS" in str(y_col).upper()
                        else "USD"
                        if "USD" in str(y_col).upper()
                        else ""
                    )
                    k2.metric(
                        f"💰 Total {y_col}",
                        format_currency(Decimal(str(total_val)), currency),
                    )
                    k3.metric(
                        f"📊 Average {y_col}",
                        format_currency(Decimal(str(avg_val)), currency),
                    )
                    k4.metric(f"🏆 Top {x_col}", top_cat[:24])
                    chart_df = df.groupby(x_col, as_index=False)[y_col].sum().set_index(x_col)
                    if chart_type == "Bar Chart":
                        st.bar_chart(chart_df, width="stretch")
                    elif chart_type == "Line Chart":
                        st.line_chart(chart_df, width="stretch")
                    else:
                        st.area_chart(chart_df, width="stretch")
                else:
                    k2.metric("🔢 Columns", len(all_cols))
                    k3.metric("🏷️ Unique Categories", df[x_col].nunique())
                    k4.metric("📁 File", uploaded.name[:20])
                    st.bar_chart(df[x_col].value_counts().rename_axis(x_col).to_frame("Count"), width="stretch")

                st.markdown("#### 🤖 Ask AI Executive Analyst")
                q_cols = st.columns(3)
                preset_q = None
                if q_cols[0].button("🔍 Key Trends & Summary", width="stretch"):
                    preset_q = "Summarize the top 3 key trends, highest performers, and lowest performers in this dataset."
                if q_cols[1].button("💡 Revenue / Growth Ideas", width="stretch"):
                    preset_q = "Based on these numbers, what 3 practical actions can improve performance?"
                if q_cols[2].button("⚠️ Spot Anomalies", width="stretch"):
                    preset_q = "Are there any unusual spikes, drops, or missing values I should investigate?"

                custom_q = st.text_input("Or ask a custom question about your spreadsheet:")
                active_q = custom_q.strip() or preset_q
                if active_q:
                    stats_context = (
                        f"Columns: {all_cols}\nRow count: {len(df)}\n"
                        f"Numeric summary:\n{df.describe(include='all').to_string()[:2500]}\n\n"
                        f"Top grouped totals ({y_col} by {x_col}):\n"
                        f"{df.groupby(x_col)[y_col].sum().head(15).to_string() if (num_cols and y_col in num_cols) else df[x_col].value_counts().head(15).to_string()}"
                    )
                    with st.spinner("Analyzing spreadsheet..."):
                        insight = (
                analyze_with_ai(stats_context, active_q, notes_block)
                if allow_action("analysis", 20, 100, 3600)
                else "Too many analysis requests right now. Please try again later."
            )
                    with st.container(border=True):
                        st.markdown(insight)
                    wa_digits = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
                    if wa_digits:
                        wa_summary_url = build_whatsapp_link(
                            wa_digits,
                            f"📊 {BUSINESS_NAME} AI Report:\n{insight[:700]}",
                        )
                        st.link_button("📲 Share Executive Summary on WhatsApp", wa_summary_url)
                    save_memory(CLIENT_ID, "analyst_log", f"File: {uploaded.name} | Q: {active_q[:120]} -> {insight[:240]}")

                with st.expander("📋 Preview Raw Spreadsheet Rows", expanded=False):
                    st.dataframe(df, width="stretch")
        else:
            st.session_state.pop("pharmacy_sales_upload", None)
            st.info("Upload a CSV or Excel file above to view live KPIs, charts, and AI executive insights.")

with tab_owner:
    st.subheader(f"📋 {BUSINESS_NAME} — Receptionist & Owner Portal")
    if not get_secret(f"{CLIENT_ID.upper()}_PIN"):
        st.info("Owner access is not available. Please contact the business administrator.")
    st.text_input("Enter Staff / Owner PIN:", type="password", key="owner_portal_pin")
    if owner_pin_entered:
        if owner_ok:
            with st.expander("Owner diagnostics"):
                st.caption(
                    "AI provider: "
                    + st.session_state.get(
                        "pharmacy_engine_runtime", "No request has used AI yet."
                    )
                )
                st.caption(
                    "Record storage: "
                    + st.session_state.get(
                        "pharmacy_storage_runtime", "No request has been saved yet."
                    )
                )
            leads, source = load_shared_memory(client_id=CLIENT_ID, memory_type="lead_log", limit=100)
            m1, m2 = st.columns(2)
            m1.metric("📅 Total Bookings", len(leads))
            m2.metric("☁️ Live Sync Source", source)
            if leads:
                for idx, entry in enumerate(leads, start=1):
                    text_entry = str(entry)
                    phone_match = re.search(r"\+?\d{10,15}", text_entry)
                    cust_digits = re.sub(r"\D", "", phone_match.group(0)) if phone_match else ""
                    with st.container(border=True):
                        c_info, c_act = st.columns([3, 1])
                        with c_info:
                            st.markdown(f"**Booking #{idx}**")
                            st.write(text_entry)
                        with c_act:
                            if cust_digits:
                                reply_url = build_whatsapp_link(
                                    cust_digits,
                                    f"Hello! This is {BUSINESS_NAME} confirming your request ({text_entry}).",
                                )
                                st.link_button("💬 Reply on WhatsApp", reply_url, width="stretch")
                safe_rows = []
                for i, x in enumerate(leads, start=1):
                    cell = str(x).replace('"', "'")
                    if cell.startswith(("=", "+", "-", "@")):
                        cell = "'" + cell
                    safe_rows.append(f'{i},"{cell}"')
                csv_data = "Booking_Number,Details\n" + "\n".join(safe_rows)
                st.download_button("⬇️ Export Bookings (CSV / Excel)", data=csv_data.encode("utf-8"), file_name=f"{CLIENT_ID}_bookings.csv", mime="text/csv")
            else:
                st.info("No bookings recorded yet.")
        else:
            st.error(owner_msg or "Incorrect Staff PIN.")

if WHITE_LABEL:
    footer_html = f'<div class="asm-footer">&copy; {html.escape(BUSINESS_NAME)} &bull; All Rights Reserved</div>'
else:
    footer_html = (
        '<div class="asm-footer">'
        'Powered by <strong>ASM DigPro AI (Ghana)</strong> &bull; '
        '<a href="https://' + 'x.com/M_Abdul_Somed" target="_blank">X (Twitter)</a> &bull; '
        '<a href="https://' + 'selar.com/m/M_Abdul_Somed" target="_blank">Selar Store</a>'
        '</div>'
    )
st.markdown(footer_html, unsafe_allow_html=True)
