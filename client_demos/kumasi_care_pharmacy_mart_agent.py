import datetime
import hashlib
import hmac
import html
import os
import re
import time
from urllib.parse import quote, urlunsplit
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Kumasi Care Pharmacy & Mart \u2014 AI Concierge & Sales Suite", page_icon="🚀", layout="wide")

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
    div[data-testid="column"] button[kind="secondary"] {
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
    normalize_international_phone,
    render_global_confirmation_actions,
    send_owner_email_alert,
)

CLIENT_ID = "kumasi_care_pharmacy_mart"
BUSINESS_NAME = "Kumasi Care Pharmacy & Mart"
INDUSTRY = "Retail Pharmacy & Healthcare BI"
LOCATION = "Adum, Kumasi, Ghana"
BUSINESS_WHATSAPP = "233554044168"
OWNER_EMAIL = "samedguggisberg@gmail.com"
SERVICES_INFO = "*   **Prescription Refill & OTC Medicine**: From GHS 20\n*   **Blood Pressure & Malaria Rapid Test**: GHS 35\n*   **Skincare & Wellness Consultation**: GHS 50\n*   **Same-Day Kumasi Rider Delivery**: GHS 25\n*   **Operating Hours**: Monday \u2013 Saturday, 8:00 AM \u2013 9:00 PM"
CONVERSION_GOAL = "Recommend Product & WhatsApp Order Handoff"
ACCENT_COLOR = "#0d9488"
STAFF_PIN_SALT = "c7f5651e374e2753"
STAFF_PIN_HASH = "d580fdaafe4af728eb102c7b8c6048ddbff9902029c2e7a7d765df040ba1784b"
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
                choices = res.json().get("choices") or []
                first = next(iter(choices), {})
                text = str(first.get("message", {}).get("content", "")).strip()
                if text:
                    return text
        except Exception:
            continue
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
    # A deployment secret named <CLIENT_ID>_PIN (plain text) overrides the PIN built into this file.
    entered_bytes = str(entered).encode("utf-8")
    override = get_secret(f"{CLIENT_ID.upper()}_PIN")
    if override:
        return hmac.compare_digest(entered_bytes, override.encode("utf-8"))
    digest = hashlib.pbkdf2_hmac("sha256", entered_bytes, STAFF_PIN_SALT.encode("utf-8"), 200_000).hex()
    return hmac.compare_digest(digest.encode("ascii"), STAFF_PIN_HASH.encode("ascii"))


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
        return False, f"Could not save ({type(error).__name__})."
    if isinstance(result, tuple) and len(result) == 2:
        return bool(result[0]), str(result[1])
    return bool(result), str(result)


PUBLIC_MEMORY_TYPE = "faq_or_price_update"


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
    if not groq_key or not audio_bytes or len(audio_bytes) < 400:
        return ""
    fname = (file_name or "voice.wav").strip()
    mtype = (mime_type or "audio/wav").strip()
    context_hint = f"{BUSINESS_NAME}, {LOCATION}, Ghana, GHS, delivery, appointment, price, Twi, Pidgin"
    for w_model in ("whisper-large-v3-turbo", "whisper-large-v3"):
        try:
            res = requests.post(
                "https://groq.com",
                headers={"Authorization": f"Bearer {groq_key}"},
                files={"file": (fname, audio_bytes, mtype)},
                data={
                    "model": w_model,
                    "prompt": context_hint,
                    "temperature": "0.0",
                    "response_format": "json",
                },
                timeout=30,
            )
            if res.status_code == 200:
                txt = str(res.json().get("text", "")).strip()
                if txt:
                    return txt
        except Exception:
            pass
    return ""

def synthesize_reply_audio(reply_text: str, lang_hint: str = "Auto-Detect Visitor Language"):
    clean_txt = re.sub(r"[\*#_`>\[\]]+", "", str(reply_text or "")).strip()
    if not clean_txt:
        return None
    try:
        from io import BytesIO
        from gtts import gTTS
        lang_code = "en"
        lh = (lang_hint or "").lower()
        if "french" in lh:
            lang_code = "fr"
        elif "spanish" in lh:
            lang_code = "es"
        elif "arabic" in lh:
            lang_code = "ar"
        buf = BytesIO()
        gTTS(text=clean_txt[:600], lang=lang_code, slow=False).write_to_fp(buf)
        buf.seek(0)
        return buf.getvalue()
    except Exception:
        return None

def ask_concierge(messages, live_updates):
    updates_block = "\n".join(f"- {u}" for u in live_updates) if live_updates else "- Standard hours and pricing apply."
    _lang_directive = "Detect the exact language or Ghanaian dialect the customer writes in (English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, French, Spanish, or Arabic) and reply 100% in that same language."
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
    last_q = str(messages[-1].get("content", "")).lower() if messages else ""
    _syn = {"nnuro":"prescription medicine","aduru":"prescription medicine","edur":"prescription medicine","tsɛ":"prescription medicine","atike":"prescription medicine","magani":"prescription medicine","tim":"prescription medicine","médicament":"prescription medicine","medicamento":"prescription medicine","دواء":"prescription medicine","malaria":"malaria rapid test","mogya":"blood pressure","tension":"blood pressure","anim":"skincare","honam":"skincare","peau":"skincare","piel":"skincare","fie":"delivery","livraison":"delivery","entrega":"delivery","توصيل":"delivery","dɔn":"hours","bere":"hours","heures":"hours","horario":"hours","ساعات":"hours"}
    _exp_q = last_q + " " + " ".join(v for k, v in _syn.items() if k in last_q)
    matched = [line.strip() for line in SERVICES_INFO.splitlines() if any(w in line.lower() for w in re.findall(r"[a-zA-Z0-9]+", _exp_q) if len(w) > 3)]
    _explicit = next((str(u).replace("IMPORTANT: Reply naturally in ", "").rstrip(".").lower() for u in live_updates if str(u).startswith("IMPORTANT: Reply naturally in ")), "")
    def _detect_lang():
        if _explicit: return _explicit
        if any(w in last_q for w in ("mepɛ","mepe","ɛyɛ","eye","sɛn","sen","asem","asɛm","nnuro","akwaaba","medaase")): return "twi"
        if any(w in last_q for w in ("edur","meda wo ase","mepa wo kyɛw")): return "fante"
        if any(w in last_q for w in ("ojekoo","te tɛŋŋ","shia","nyɛmi","tsɛ")): return "ga"
        if any(w in last_q for w in ("ŋdi","akpe","atike","nenye","wòezɔ")): return "ewe"
        if any(w in last_q for w in ("dasuba","antire","laafia","tim")): return "dagbani"
        if any(w in last_q for w in ("sannu","ina kwana","nawa ne","magani","yaya")): return "hausa"
        if any(w in last_q for w in ("abeg","dey","wahala","make i","wetin","una","chop")): return "pidgin"
        if any(w in last_q for w in ("bonjour","combien","prix","horaires","livraison","merci")): return "french"
        if any(w in last_q for w in ("hola","cuánto","cuanto","precio","horario","entrega","gracias")): return "spanish"
        if any(ch in last_q for ch in ("ا","ب","ت","س","ع","م")): return "arabic"
        return "english"
    _lang = _detect_lang()
    _REPL = {
        "Prescription Refill & OTC Medicine": {"twi":"Nnuro foforɔ (Prescription Refill) ne OTC nnuro","fante":"Edur fofor (Prescription Refill) nye OTC edur","ga":"Tsɛ hee (Prescription Refill) kɛ OTC tsɛi","ewe":"Atike yeye (Prescription Refill) kple OTC atikewo","dagbani":"Tim pala (Prescription Refill) mini OTC tima","hausa":"Sabunta Magani (Prescription Refill) da magungunan OTC","french":"Renouvellement d'ordonnance & médicaments sans ordonnance","spanish":"Recarga de recetas y medicamentos de venta libre","arabic":"تجديد الوصفات الطبية والأدوية المتاحة"},
        "Blood Pressure & Malaria Rapid Test": {"twi":"Mogya mu nhwehwɛmu (BP) ne Malaria Rapid Test","fante":"Mogya mu nhwehwɛmu (BP) nye Malaria Rapid Test","ga":"Lá mli kwɛmɔ (BP) kɛ Malaria Rapid Test","ewe":"Ʋu ƒe dodokpɔ (BP) kple Malaria Rapid Test","dagbani":"Ʒim zahimbu (BP) mini Malaria Rapid Test","hausa":"Gwajin Jini (BP) da gwajin Zazzabin Cizon Sauro (Malaria)","french":"Tension artérielle & Test rapide du paludisme","spanish":"Presión arterial y prueba rápida de malaria","arabic":"فحص ضغط الدم واختبار الملاريا السريع"},
        "Skincare & Wellness Consultation": {"twi":"Honam ani hwɛ ne apɔwmuden afotuo (Skincare)","fante":"Honam enyi hwɛ nye apɔwmudzen afotu","ga":"Hewolo nɔ kwɛmɔ kɛ gbɔmɔtso hewalɛnamɔ","ewe":"Ŋutilã dzikpɔkpɔ kple lãmesẽ aɖaŋuɖoɖo","dagbani":"Ningbuna zuɣu lihibu mini alaafee saawara","hausa":"Kula da Fata da shawarar lafiya","french":"Consultation soins de la peau & bien-être","spanish":"Consulta de cuidado de la piel y bienestar","arabic":"استشارة العناية بالبشرة والصحة"},
        "Same-Day Kumasi Rider Delivery": {"twi":"Nnuro a yɛde brɛ wo fie wɔ Kumasi da no ara (Delivery)","fante":"Edur a yɛde brɛ wo fie dɛm da no ara (Delivery)","ga":"Tsɛ ni akɛyahaa yɛ shia nakai gbi lɛ nɔŋŋ","ewe":"Atike tsɔtsɔ yi aƒeme gbe ma gbe ke","dagbani":"Tim zaŋ tahi yiŋa dindɔŋɔ maa ni","hausa":"Isar da sako gida a rana ɗaya (Delivery)","pidgin":"Same-Day Rider Delivery straight to your place","french":"Livraison express le jour même par coursier","spanish":"Entrega a domicilio el mismo día","arabic":"توصيل سريع في نفس اليوم"},
        "Operating Hours": {"twi":"Berɛ a yɛbue adwuma","fante":"Ber a yɛbue edwuma","ga":"Ŋmɛji ni wɔgbeleɔ","ewe":"Gaƒoƒo siwo me míeʋuna","dagbani":"Saha shɛli ti ni yoora","hausa":"Lokutan buɗe aiki","pidgin":"Opening Hours","french":"Heures d'ouverture","spanish":"Horario de atención","arabic":"ساعات العمل"},
        "Monday – Saturday": {"twi":"Dwoada kɔsi Memeneda","fante":"Dwowda kesi Memenda","ga":"Ju kɛyashi Hɔɔ","ewe":"Dzoɖa va se ɖe Memleɖa","dagbani":"Atani hali ni Asibiri","hausa":"Litinin – Asabar","french":"Lundi – Samedi","spanish":"Lunes – Sábado","arabic":"الإثنين – السبت"},
        "From GHS": {"twi":"Efi GHS","fante":"Fi GHS","ga":"Kɛjɛ GHS","ewe":"Tso GHS","dagbani":"Pili GHS","hausa":"Daga GHS","french":"À partir de GHS","spanish":"Desde GHS","arabic":"ابتداءً من GHS"},
    }
    _INTRO = {"twi":"Akwaaba! Nea yɛwɔ ne ne bo nie:","fante":"Akwaaba! Dza yɛwɔ nye ne bo nye yi:","ga":"Ojekoo! Nɔ ni wɔyɔɔ kɛ enyɔmɔ nii:","ewe":"Wòezɔ! Nu siwo le mía si kple woƒe asiwo enye esi:","dagbani":"Antire! Ti ni mali shɛli mini di daa m-bɔŋɔ:","hausa":"Sannu da zuwa! Ga abubuwan da muke da su da farashinsu:","pidgin":"We dey for you! Check de services and prices wey match wetin you ask:","french":"Bonjour ! Voici nos services et tarifs correspondants :","spanish":"¡Hola! Aquí tienes nuestros servicios y precios disponibles:","arabic":"مرحباً بك! إليك الخدمات والأسعار المتوفرة لدينا:"}
    _CTA = {"twi":"Wo pɛ sɛ wo kra bi a, hyehyɛ booking form no anaa mia WhatsApp button no.","fante":"Sɛ epɛ dɛ ekra bi a, hyehyɛ booking form no anaa mia WhatsApp button no.","ga":"Kɛ oosumɔ ni oshɛ eko lɛ, ŋmaa booking form lɛ mli aloo nyɛɛ WhatsApp button lɛ nɔ.","ewe":"Zi WhatsApp dzesi la dzi be yeaɖo de aƒeme.","dagbani":"Sabimi booking form maa bee ka a dihi WhatsApp maa zuɣu.","hausa":"Cika fom ɗin booking ko ka danna maɓallin WhatsApp.","pidgin":"Fill de booking form or tap de WhatsApp button make we sort you out sharp-sharp.","french":"Remplissez le formulaire de réservation ou cliquez sur le bouton WhatsApp.","spanish":"Completa el formulario de reserva o pulsa el botón de WhatsApp.","arabic":"يرجى تعبئة نموذج الحجز أو الضغط على زر واتساب."}
    _lk = next((k for k in _INTRO if k in _lang), "")
    if _lk:
        def _tr(s):
            t = s.lstrip("*- ").strip()
            for _e, _m in _REPL.items():
                if _lk in _m: t = t.replace(_e, _m[_lk])
            return "• " + t
        _rows = matched or [ln for ln in SERVICES_INFO.splitlines() if ln.strip()]
        return _INTRO[_lk] + "
" + "
".join(_tr(x) for x in _rows) + "

" + _CTA[_lk]
    if matched:
        return "Yes! Here are our matching details:
" + "
".join(matched)
    return f"Thank you for reaching out to {BUSINESS_NAME}!
{SERVICES_INFO}

Complete the booking form to schedule."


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
    return ai_insight or "Add GROQ_API_KEY in .streamlit/secrets.toml to enable AI text insights."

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
        if h_clear.button("🗑️ Clear", key="clear_chat_btn", use_container_width=True):
            st.session_state["chat_history"] = [
                {"role": "assistant", "content": f"Welcome to {BUSINESS_NAME}! How can I help you today?"}
            ]
            st.rerun()
        st.caption(f"Live knowledge synced from: {mem_source}")
        st.markdown('<div style="display:flex;align-items:center;justify-content:space-between;background:linear-gradient(90deg,rgba(13,148,136,0.25),rgba(15,23,42,0.95));border:1px solid rgba(45,212,191,0.32);border-radius:12px;padding:9px 14px;margin:4px 0 10px 0;"><div style="display:flex;align-items:center;gap:9px;"><span style="width:9px;height:9px;border-radius:50%;background:#10b981;box-shadow:0 0 8px #10b981;display:inline-block;"></span><span style="font-weight:600;color:#f8fafc;font-size:0.92rem;">Live Online Concierge</span></div><span style="font-size:0.8rem;color:#5eead4;background:rgba(13,148,136,0.2);border:1px solid rgba(45,212,191,0.3);border-radius:999px;padding:2px 10px;">⚡ Avg reply &lt; 2s</span></div>', unsafe_allow_html=True)
        chat_lang = st.radio(
            "🌍 Preferred Reply Language:",
            ["Auto-Detect Visitor Language", "English", "Asante Twi", "Ghanaian Pidgin"],
            horizontal=True,
            key="concierge_lang_choice",
        )

        q1, q2, q3 = st.columns(3)
        quick_prompt = None
        if q1.button("💰 Services & Prices", use_container_width=True):
            quick_prompt = "What services do you offer and what are your prices?"
        if q2.button("🕒 Hours & Location", use_container_width=True):
            quick_prompt = "What are your opening hours and exact location?"
        if q3.button("📅 How to Book", use_container_width=True):
            quick_prompt = "How do I book an appointment?"

        st.session_state.setdefault(
            "chat_history",
            [{"role": "assistant", "content": f"Welcome to {BUSINESS_NAME}! How can I help you today?"}],
        )
        box = st.container(height=340)
        with box:
            for m in st.session_state["chat_history"]:
                icon = "🤖" if m["role"] == "assistant" else "👤"
                st.chat_message(m["role"], avatar=icon).write(m["content"])

        in_col, mic_col = st.columns([2.2, 1])
        with in_col:
            typed_prompt = st.chat_input("Type or speak your question...")
        voice_prompt = None
        with mic_col:
            if hasattr(st, "audio_input"):
                audio_note = st.audio_input("🎙️ Speak", label_visibility="collapsed", key="concierge_voice_mic")
                if audio_note is not None:
                    raw_audio = audio_note.getvalue()
                    audio_sig = hashlib.sha256(raw_audio).hexdigest()
                    if st.session_state.get("last_voice_sig") != audio_sig:
                        st.session_state["last_voice_sig"] = audio_sig
                        with st.spinner("🎧 Listening..."):
                            voice_prompt = transcribe_voice_note(raw_audio, getattr(audio_note, "name", "voice.wav"), getattr(audio_note, "type", "audio/wav"))
                        if not voice_prompt:
                            st.warning("Could not hear clearly — try again or type.")
        is_voice_turn = bool(voice_prompt and not typed_prompt)
        active_prompt = typed_prompt or voice_prompt or quick_prompt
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
                                st.audio(_auto_mp3, format="audio/mp3", autoplay=True)
            st.session_state["chat_history"].append({"role": "assistant", "content": reply})

        wa_clean = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
        if wa_clean:
            direct_wa = urlunsplit(
                ("https", "wa.me", "/" + wa_clean, "text=" + quote(f"Hello {BUSINESS_NAME}, I have a question from your website."), "")
            )
            st.link_button("📲 Prefer WhatsApp? Chat With Us Directly", direct_wa, use_container_width=True)

    with col_form:
        st.subheader(f"📅 {CONVERSION_GOAL}")
        with st.container(border=True):
            st.markdown("**Services & Hours**")
            st.text(SERVICES_INFO)
            _catalog_items = {}
            for _raw_ln in SERVICES_INFO.splitlines():
                _m_price = re.search(r"\*\*([^*]+)\*\*.*?(?:GHS|₵)\s*(\d+(?:\.\d+)?)", _raw_ln, flags=re.I)
                if _m_price:
                    _label = f"{_m_price.group(1).strip()} (GHS {_m_price.group(2)})"
                    _catalog_items[_label] = float(_m_price.group(2))
            if _catalog_items and re.sub(r"\D", "", BUSINESS_WHATSAPP or ""):
                st.divider()
                st.markdown("**🛒 Quick Order Cart & Instant WhatsApp Checkout**")
                _picked = st.multiselect(
                    "Select items / services to order:",
                    list(_catalog_items.keys()),
                    key="quick_order_cart_items",
                )
                if _picked:
                    _total_ghs = sum(_catalog_items[x] for x in _picked)
                    st.success(f"**Estimated Total: GHS {_total_ghs:,.2f}**")
                    _wa_num = re.sub(r"\D", "", BUSINESS_WHATSAPP)
                    _order_msg = (
                        f"Hello {BUSINESS_NAME}, I would like to place an order:\n"
                        + "\n".join(f"- {x}" for x in _picked)
                        + f"\nEstimated Total: GHS {_total_ghs:,.2f}"
                    )
                    _cart_wa_url = urlunsplit(("https", "wa.me", "/" + _wa_num, "text=" + quote(_order_msg), ""))
                    st.link_button(f"📲 Send Order to WhatsApp (GHS {_total_ghs:,.2f})", _cart_wa_url, use_container_width=True)

        st.caption(f"Your details are used only to respond to this request. Contact {BUSINESS_NAME} to ask for them to be removed.")
        with st.form("booking_form", clear_on_submit=False):
            cust_name = st.text_input("Full Name", max_chars=80)
            cust_phone = st.text_input("International Phone / WhatsApp (e.g. 055... or +44...)", max_chars=30)
            pref_date = st.date_input("Preferred Date", value=datetime.date.today() + datetime.timedelta(days=1), min_value=datetime.date.today())
            pref_time = st.time_input("Preferred Time", value=datetime.time(10, 0))
            details = st.text_area("Service & Notes", height=90, max_chars=500)
            consent = st.checkbox(f"I agree that {BUSINESS_NAME} may store my name and phone number to respond to this request.", key="booking_consent")
            submitted = st.form_submit_button("✅ Confirm & Continue", use_container_width=True)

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
                    st.success(f"Request saved ({backend_msg})!")
                else:
                    st.error(f"Could not save lead: {backend_msg}")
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
            st.download_button("📥 Download Sample Sales CSV", data=sample_csv.encode("utf-8"), file_name="sample_business_sales.csv", mime="text/csv", use_container_width=True)

        if uploaded:
            try:
                df = pd.read_csv(uploaded) if uploaded.name.lower().endswith(".csv") else pd.read_excel(uploaded)
            except Exception as read_err:
                st.error(f"Could not read file: {read_err}")
                df = pd.DataFrame()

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
                    k2.metric(f"💰 Total {y_col}", f"{total_val:,.2f}")
                    k3.metric(f"📊 Average {y_col}", f"{avg_val:,.2f}")
                    k4.metric(f"🏆 Top {x_col}", top_cat[:24])
                    chart_df = df.groupby(x_col, as_index=False)[y_col].sum().set_index(x_col)
                    if chart_type == "Bar Chart":
                        st.bar_chart(chart_df, use_container_width=True)
                    elif chart_type == "Line Chart":
                        st.line_chart(chart_df, use_container_width=True)
                    else:
                        st.area_chart(chart_df, use_container_width=True)
                else:
                    k2.metric("🔢 Columns", len(all_cols))
                    k3.metric("🏷️ Unique Categories", df[x_col].nunique())
                    k4.metric("📁 File", uploaded.name[:20])
                    st.bar_chart(df[x_col].value_counts().rename_axis(x_col).to_frame("Count"), use_container_width=True)

                st.markdown("#### 🤖 Ask AI Executive Analyst")
                q_cols = st.columns(3)
                preset_q = None
                if q_cols[0].button("🔍 Key Trends & Summary", use_container_width=True):
                    preset_q = "Summarize the top 3 key trends, highest performers, and lowest performers in this dataset."
                if q_cols[1].button("💡 Revenue / Growth Ideas", use_container_width=True):
                    preset_q = "Based on these numbers, what 3 practical actions can improve performance?"
                if q_cols[2].button("⚠️ Spot Anomalies", use_container_width=True):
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
                        wa_summary_url = urlunsplit(("https", "wa.me", "/" + wa_digits, "text=" + quote(f"📊 {BUSINESS_NAME} AI Report:\n{insight[:700]}"), ""))
                        st.link_button("📲 Share Executive Summary on WhatsApp", wa_summary_url)
                    save_memory(CLIENT_ID, "analyst_log", f"File: {uploaded.name} | Q: {active_q[:120]} -> {insight[:240]}")

                with st.expander("📋 Preview Raw Spreadsheet Rows", expanded=False):
                    st.dataframe(df, use_container_width=True)
        else:
            st.info("Upload a CSV or Excel file above to view live KPIs, charts, and AI executive insights.")

with tab_owner:
    st.subheader(f"📋 {BUSINESS_NAME} — Receptionist & Owner Portal")
    c_demo_info, c_demo_btn = st.columns([3, 1.3])
    with c_demo_info:
        st.info("🧪 **Interactive Demo Mode:** Use Demo Staff / Owner PIN **`202699`** to test updating live prices, FAQs, and viewing leads.")
    with c_demo_btn:
        if st.button("🔓 Use Demo PIN (202699)", key="autofill_demo_pin", use_container_width=True):
            st.session_state["owner_portal_pin"] = "202699"
            st.rerun()
    st.text_input("Enter Staff / Owner PIN:", type="password", key="owner_portal_pin")
    if owner_pin_entered:
        if owner_ok:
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
                                reply_msg = quote(f"Hello! This is {BUSINESS_NAME} confirming your request ({text_entry}).")
                                reply_url = urlunsplit(("https", "wa.me", "/" + cust_digits, "text=" + reply_msg, ""))
                                st.link_button("💬 Reply on WhatsApp", reply_url, use_container_width=True)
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
