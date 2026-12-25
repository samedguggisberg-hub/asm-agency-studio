# Version: 3.9.2 (2026-12-25)
# - Standardized all active form labels, AI prompts, and Tab 2 Knowledge presets across Education, Corporate/Legal, Healthcare, Hospitality, Salons, and Retail.
# - Reframed Step 2 services field as 'Offerings, Fees & Operating Hours' with universal institutional examples.
# - Added Custom Institutional Brand Color picker and live accent swatch preview in Step 2.
# - Reframed Step 1 around universal institutional general booking presets and added tenant-configurable Receipt Code Prefix (with automatic institution initials fallback).
# - Added zero-dependency Printable Shop Counter QR Code Poster generator inside client Owner Portals (?staff=1).
# - Added unique Order/Booking Receipt Reference (ASM-YYYY-XXXX) in global_booking.py and 1-click WhatsApp Daily Closing Summary in Owner Portals.
# - Restricted Sales & KPIs tab to staff/owner view (?staff=1) so public visitors get a clean single-screen AI Concierge.
# - Cleaned Client Website placeholder and updated optional header link label to '🌐 Website'.
# - Removed redundant Ghana & Global badge from Agency Studio top bar; generated client agents automatically render the client's exact City & Country ({LOCATION}) in their hero banner.
# - Removed redundant Save & Launch local-port column from Step 4 so generated client agents present two clean download actions (.py and Deploy ZIP).
# - Made generated client agent launcher cloud-aware (explaining why localhost:8502 is local-only on Streamlit Cloud) and added --server.address 0.0.0.0 + port readiness verification for local launches.
# - Replaced stacked mobile metrics with compact 1-row pill strip and added non-overlapping mobile tab CSS & concise labels across Agency Studio and embedded client templates.
# - Added automatic # Version header sync for What's new banner and mobile non-overlapping tab CSS.
# - Added ?staff=1 private staff routing to generated client templates, Industry FAQ Starter Packs, outcome-led Feature Generator header, and 1-tap mobile proposal copy.
# - Updated service coverage metric from 'Kumasi & Global' to 'Ghana & Global' across Agency Studio and templates.
# - Removed Storefront CTA bar from Agency Studio top header and fixed embedded template storefront URLs.
# - Deduplicated PIN label from top command bar across Agency Studio and embedded templates.
# - Balanced 3 uniform st.metric cards in top command bar and placed full-width Storefront CTA directly below.
# - Fixed storefront CTA URL typo on command bar and aligned column proportions + footer links.
# - Upgraded Agency Studio with Executive Command Strip, outcome-focused tab labels, and 1-click copyable Client Demo Pitch & Share Links.
# Author: M_ Abdul_Somed
# Change Log: Removed 3 duplicate st.set_page_config() calls that caused StreamlitAPIException, fixed literal {{}} CSS braces, and verified security/timeout rules.
from browser_port_router import ensure_browser_port
ensure_browser_port(__file__)
import hashlib
import hmac
import io
import json
import os
import re
import secrets as pysecrets
import socket
import subprocess
import sys
import time
import zipfile
from urllib.parse import urlsplit, urlunsplit

import requests
import streamlit as st

st.set_page_config(page_title="ASM Agency Studio", page_icon="🧠", layout="wide")
st.markdown("""<style>html, body, [data-testid="stAppViewContainer"] { overflow-x: hidden !important; max-width: 100vw !important; } [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 14px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } img, svg, iframe, video, table { max-width: 100% !important; } @media (max-width: 768px) { .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; } input:not([type="checkbox"]):not([type="radio"]), textarea, select { font-size: 16px !important; min-height: 44px !important; } button, [role="tab"], .stLinkButton > a { min-height: 44px !important; } }</style>""", unsafe_allow_html=True)

st.markdown(
    '''<style>
    [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 14px !important; scrollbar-width: none; }
    [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; }
    :root, html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        color-scheme: dark !important;
        -webkit-text-size-adjust: 100%;
    }
    [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 12px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } @media (max-width: 768px) {
        .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; min-width: 0 !important; }
        input:not([type="checkbox"]):not([type="radio"]), textarea, select { font-size: 16px !important; min-height: 44px !important; }
        button, [role="tab"], .stLinkButton > a { min-width: 44px !important; min-height: 44px !important; }
        .stCheckbox label, .stRadio label { min-height: 44px !important; }
        [data-testid="stHorizontalBlock"] { flex-direction: column !important; } [data-testid="stColumn"] { width: 100% !important; flex: 1 1 100% !important; }
    }
    
[data-testid="stHeader"] {
    background: #090d16 !important;
    border-bottom: 1px solid rgba(148, 163, 184, 0.14) !important;
    z-index: 999 !important;
}
.block-container {
    padding-top: 3.4rem !important;
}

</style>''',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    /* Hide default Streamlit developer menu & footer for a clean commercial SaaS look */
    #MainMenu {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent;}
    footer {visibility: hidden;}

    /* Modern pill buttons & soft card shadows */
    .stButton > button, .stLinkButton > a {
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease-in-out !important;
    }
    .stButton > button:hover, .stLinkButton > a:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.12);
    }
    .asm-status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 999px;
        background: rgba(16, 185, 129, 0.18);
        color: #a7f3d0;
        border: 1px solid rgba(16, 185, 129, 0.35);
    }
    .asm-footer {
        margin-top: 36px;
        padding: 16px 0;
        border-top: 1px solid rgba(148, 163, 184, 0.22);
        text-align: center;
        font-size: 13px;
        color: #64748b;
    }
    .asm-footer a {
        color: #5eead4;
        text-decoration: none;
        font-weight: 600;
        margin: 0 8px;
    }
    
/* === ASM Modern SaaS Chatbot Interface === */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
    border: 1px solid rgba(20, 184, 166, 0.28) !important;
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
    backdrop-filter: blur(8px);
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.24), rgba(15, 118, 110, 0.18)) !important;
    border-color: rgba(20, 184, 166, 0.45) !important;
    margin-left: 2.5rem !important;
    flex-direction: row-reverse !important;
    text-align: right !important;
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
    margin-right: 1.5rem !important;
}
div[data-testid="stColumn"] button[kind="secondary"] {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.38) !important;
    background: rgba(13, 148, 136, 0.12) !important;
    color: #ccfbf1 !important;
    font-weight: 500 !important;
    transition: all 0.18s ease !important;
}
div[data-testid="stColumn"] button[kind="secondary"]:hover {
    background: rgba(13, 148, 136, 0.28) !important;
    border-color: #2dd4bf !important;
    transform: translateY(-1px);
}
div[data-testid="stChatInput"] > div {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.45) !important;
    background: rgba(15, 23, 42, 0.95) !important;
    box-shadow: 0 4px 18px rgba(13, 148, 136, 0.15) !important;
}



.asm-step-hdr { font-size: 13px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; color: #0d9488; margin: 14px 0 6px; }
.asm-tpl-card { background: rgba(17, 24, 39, 0.9); border: 1px solid rgba(56, 189, 248, 0.25); border-radius: 14px; padding: 14px 16px; margin-bottom: 8px; min-height: 92px; }
.asm-tpl-card.active { border: 2px solid #0d9488; background: rgba(13, 148, 136, 0.12); }
.asm-preview-box { background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); border: 1px solid rgba(13, 148, 136, 0.35); border-radius: 16px; padding: 18px 20px; margin: 12px 0; }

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


_agency_release_notes = [
    (
        f"v{(re.search(r'# Version:\s*([0-9]+\.[0-9]+\.[0-9]+)', open(__file__, encoding='utf-8-sig').read()).group(1))} (Latest)",
        "Added mobile-first 44px touch targets, dark-mode contrast hardening, and instant client demo launcher.",
    ),
    (
        "v2.1.0",
        "Added GHS 1,200 Starter & GHS 2,500 Pro AI Concierge service tiers, live ROI calculator, and WhatsApp booking links.",
    ),
]
if st.session_state.get("agency_updates_visible", True):
    u_col, h_col, d_col = st.columns([7.2, 1.1, 1.0])
    latest_v, latest_m = _agency_release_notes[0]
    u_col.markdown(
        f'<div style="padding:10px 14px;border:1px solid rgba(13,148,136,.45);'
        f'border-radius:12px;background:#090d16;color:#cbd5e1;">'
        f'<strong style="color:#5eead4;">What\'s new ({latest_v})</strong> {latest_m}</div>',
        unsafe_allow_html=True,
    )
    if h_col.button("History", key="agency_updates_history_btn", use_container_width=True):
        st.session_state["agency_updates_show_history"] = not st.session_state.get("agency_updates_show_history", False)
    if d_col.button("Dismiss", key="agency_updates_dismiss", use_container_width=True):
        st.session_state["agency_updates_visible"] = False
        st.session_state["agency_updates_show_history"] = False
        st.rerun()
    if st.session_state.get("agency_updates_show_history", False):
        for prev_v, prev_m in _agency_release_notes[1:]:
            st.markdown(
                f'<div style="padding:8px 14px;margin-top:4px;border:1px solid rgba(148,163,184,.25);'
                f'border-radius:10px;background:#0f172a;color:#94a3b8;font-size:0.9rem;">'
                f'<strong style="color:#e2e8f0;">{prev_v}:</strong> {prev_m}</div>',
                unsafe_allow_html=True,
            )
st.markdown(
    """
    <div style="display:flex;align-items:center;gap:14px;margin:4px 0 16px;">
      <svg width="48" height="48" viewBox="0 0 48 48" role="img"
           aria-label="AI agency studio">
        <rect x="1" y="1" width="46" height="46" rx="13" fill="#090d16"
              stroke="#0d9488" stroke-width="2"/>
        <path d="M14 13h8v8h-8zm12 0h8v8h-8zM14 27h8v8h-8zm12 0h8v8h-8z"
              fill="none" stroke="#5eead4" stroke-width="2"/>
        <path d="M22 17h4m-8 4v6m12-6v6m-8 4h4"
              fill="none" stroke="#0d9488" stroke-width="2"/>
      </svg>
      <div>
        <div style="color:#5eead4;font-size:12px;font-weight:700;letter-spacing:.08em;">
          ASM DIGPRO · AI AGENCY STUDIO
        </div>
        <div style="color:#f8fafc;font-size:24px;font-weight:750;">ASM Agency Studio</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=86400, show_spinner=False)
def get_live_ghs_to_usd_rate() -> float:
    try:
        r = requests.get("https://open.er-api.com/v6/latest/GHS/v6/latest/GHS", timeout=3)
        if r.status_code == 200:
            val = float((r.json().get("rates") or {}).get("USD") or 0)
            if 0 < val < 5:
                return val
    except Exception:
        pass
    return 0.085

def format_ghs_usd_tier(ghs_amount: int) -> str:
    usd = round(ghs_amount * get_live_ghs_to_usd_rate(), 2)
    usd_str = f"${round(usd)}" if abs(usd - round(usd)) < 0.02 else f"${usd:.2f}"
    return f"GHS {ghs_amount:,} ({usd_str} USD)"

def _read_secret(name):
    """Reads a setting from the environment first, then from Streamlit secrets."""
    value = os.environ.get(name, "").strip()
    if value:
        return value
    try:
        return str(st.secrets.get(name, "")).strip()
    except Exception:
        return ""


PIN_MAX_FAILS = 5
PIN_WINDOW_SECONDS = 300


@st.cache_resource
def _pin_fail_log():
    """Wrong-PIN times, shared by every visitor of this running app."""
    return []


def pin_lock_remaining():
    """Seconds left before PIN attempts are accepted again (0 when not locked)."""
    now = time.time()
    log = _pin_fail_log()
    log[:] = [t for t in log if now - t < PIN_WINDOW_SECONDS]
    if len(log) >= PIN_MAX_FAILS:
        return int(PIN_WINDOW_SECONDS - (now - log[0])) + 1
    return 0


studio_pin = _read_secret("STUDIO_MASTER_PIN")
allow_no_pin = _read_secret("ASM_ALLOW_NO_PIN") == "1"

if not studio_pin and not allow_no_pin:
    st.info("This studio is locked. Please contact your administrator to request access.")
    st.stop()

if studio_pin and not st.session_state.get("studio_unlocked"):
    wait_seconds = pin_lock_remaining()
    if wait_seconds:
        st.error(
            f"Too many wrong PIN attempts. Try again in about {wait_seconds} seconds."
        )
        st.stop()
    entered_master = st.text_input("🔐 Enter ASM Agency Master PIN:", type="password")
    if entered_master and hmac.compare_digest(
        entered_master.encode("utf-8"), studio_pin.encode("utf-8")
    ):
        st.session_state["studio_unlocked"] = True
        st.rerun()
    elif entered_master:
        if st.session_state.get("_last_bad_master") != entered_master:
            st.session_state["_last_bad_master"] = entered_master
            _pin_fail_log().append(time.time())
        st.error("Invalid Master PIN.")
    st.stop()


try:
    from cloud_memory import (
        issue_client_token,
        load_shared_memory,
        memory_mode,
        revoke_client_token,
        save_shared_memory,
    )
except ImportError as import_error:
    st.error(
        "Could not import the newest `cloud_memory`. Put the latest `cloud_memory.py` in the same folder as "
        f"this file and restart the app. ({import_error})"
    )
    st.stop()

OLLAMA_URL = "http://localhost:11434/api/chat"
GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"
MAX_MODEL_TRIES = 4  # a failing key must not make the page wait through every model
DEFAULT_CLIENT_ID = "asm_digpro"

MAX_NAME_CHARS = 100
MAX_SERVICES_CHARS = 2000
MAX_MEMORY_CHARS = 2000
MAX_UPGRADE_CHARS = 1500


# --- HELPERS ---
def make_client_slug(business_name):
    """Creates a clean, database-safe client_id slug from a business name."""
    name = str(business_name or "").strip()
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    if slug:
        return slug[:60]
    if name:
        return "client_" + hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
    return "default_agency"


def get_groq_key(typed_key):
    """Uses the sidebar key first, then secrets.toml, then the GROQ_API_KEY variable."""
    key = (typed_key or "").strip()
    if key:
        return key
    try:
        key = str(st.secrets.get("GROQ_API_KEY", "")).strip()
    except Exception:
        key = ""
    return key or os.environ.get("GROQ_API_KEY", "").strip()


@st.cache_data(ttl=900, show_spinner=False)
def get_groq_chat_models(api_key):
    response = requests.get(
        GROQ_MODELS_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=15,
    )
    if response.status_code != 200:
        raise RuntimeError(f"Groq model list returned HTTP {response.status_code}.")
    payload = response.json()
    return [
        str(item.get("id", "")).strip()
        for item in (payload.get("data", []) or [])
        if isinstance(item, dict)
        and str(item.get("id", "")).strip()
        and not any(
            skip in str(item.get("id", "")).lower()
            for skip in ("whisper", "guard", "tts", "embed")
        )
    ]


def run_llm(
    prompt,
    system_prompt="You are a practical AI agency architect.",
    provider="Ollama (Offline)",
    model="llama3.2:3b",
    api_key="",
):
    """Returns (success, text). When success is False the text is a short error message."""
    engine_label = (
        "Groq Cloud"
        if provider == "Groq (Cloud)"
        else "Local Ollama"
        if provider == "Ollama (Offline)"
        else provider
    )

    def finish(success, text):
        st.session_state["agency_engine_runtime"] = (
            engine_label if success else f"{engine_label} (request failed)"
        )
        return success, text

    model = (model or "").strip()
    if not model:
        return finish(False, "Enter a model name in the sidebar.")
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt},
    ]

    if provider == "Ollama (Offline)":
        try:
            res = requests.post(
                OLLAMA_URL,
                json={"model": model, "messages": messages, "stream": False},
                timeout=180,
            )
        except requests.exceptions.ConnectionError:
            return finish(False, (
                "Could not reach Ollama at localhost:11434. Open Ollama and make sure "
                "it is running. (Ollama cannot be reached from Streamlit Cloud.)"
            ))
        except requests.exceptions.RequestException as error:
            return finish(False, f"Ollama request failed: {error}")
        if res.status_code != 200:
            return finish(False, (
                f"Ollama returned HTTP {res.status_code}. "
                f"Check that the model '{model}' is installed."
            ))
        try:
            text = str(res.json().get("message", {}).get("content", "")).strip()
        except (ValueError, AttributeError):
            text = ""
        return finish(bool(text), text or "Ollama returned an empty answer.")

    if provider == "Groq (Cloud)":
        key = get_groq_key(api_key)
        if not key:
            return finish(
                False, "Enter your GROQ_API_KEY in the sidebar or in secrets.toml."
            )

        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }
        chat_endpoint = GROQ_CHAT_URL
        candidates = [model] if (model and model != "auto") else []
        try:
            for model_id in get_groq_chat_models(key):
                if model_id not in candidates:
                    candidates.append(model_id)
        except (
            requests.exceptions.RequestException,
            RuntimeError,
            ValueError,
            AttributeError,
            TypeError,
        ) as err:
            if not candidates:
                return finish(False, f"Could not load Groq models: {err}")

        if not candidates:
            return finish(
                False,
                "No active chat models were returned by Groq for your API key.",
            )

        candidates = candidates[:MAX_MODEL_TRIES]
        last_err = "Groq inference failed."
        for m_name in candidates:
            try:
                res = requests.post(
                    chat_endpoint,
                    headers=headers,
                    json={
                        "model": m_name,
                        "messages": messages,
                        "temperature": 0.3,
                        "max_tokens": 4096,
                    },
                    timeout=90,
                )
            except requests.exceptions.RequestException as error:
                last_err = f"Could not reach Groq: {error}"
                continue

            if res.status_code == 200:
                try:
                    choices_list = res.json().get("choices") or []
                    first_choice = next(iter(choices_list), {})
                    text = str(
                        first_choice.get("message", {}).get("content", "")
                    ).strip()
                except (ValueError, AttributeError):
                    text = ""
                if text:
                    return finish(True, text)
                last_err = f"Groq returned an empty message for {m_name}."
            else:
                detail = ""
                try:
                    detail = str(res.json().get("error", {}).get("message", ""))[:200]
                except (ValueError, AttributeError):
                    pass
                last_err = (
                    f"Groq returned HTTP {res.status_code} ({m_name}). {detail}".strip()
                )
        return finish(False, last_err)

    return finish(False, "Unsupported provider.")


def extract_code(raw_text):
    """Pulls Python code out of a model answer that may contain Markdown code fences."""
    text = raw_text or ""
    blocks = re.findall(
        r"```(?:python|py)?[ \t]*\r?\n(.*?)```", text, flags=re.DOTALL | re.IGNORECASE
    )
    if blocks:
        return max(blocks, key=len).strip()
    open_fence = re.search(
        r"```(?:python|py)?[ \t]*\r?\n(.*)$", text, flags=re.DOTALL | re.IGNORECASE
    )
    if open_fence:
        return open_fence.group(1).strip()
    return text.strip()


PLACEHOLDER_PATTERN = re.compile(r"__[A-Z][A-Z_]*[A-Z]__")


def find_unfilled_placeholders(template_text, replacements):
    """Names like __CLIENT_ID__ that the template contains but nothing fills in."""
    return sorted(
        {p for p in PLACEHOLDER_PATTERN.findall(template_text) if p not in replacements}
    )


def clean_url(raw):
    """Returns a web address that starts with http:// or https://, or "" if the text is not one."""
    text = (raw or "").strip()
    if not text:
        return ""
    if "://" not in text:
        text = "https://" + text
    try:
        parts = urlsplit(text)
        host = parts.hostname or ""
        parts.port  # raises ValueError for a bad port
    except ValueError:
        return ""
    if parts.scheme not in ("http", "https") or " " in text:
        return ""
    if "." not in host or not re.fullmatch(r"[A-Za-z0-9.-]+", host):
        return ""
    return text


def hash_pin(pin, salt):
    """Scrambled copy of the staff PIN. Only this goes into the generated file."""
    return hashlib.pbkdf2_hmac(
        "sha256", pin.encode("utf-8"), salt.encode("utf-8"), 200_000
    ).hex()


WEAK_PINS = {"123456", "1234567", "12345678", "654321", "000000", "111111", "121212", "password", "qwerty"}


def validate_build_inputs(name, services, pin, whatsapp_digits, owner_email, is_chart_mode):
    """Returns a short error message, or "" when the form is fine."""
    if not name or not services:
        return "Enter the client business name and services first."
    pin = (pin or "").strip()
    if len(pin) < 6:
        return "The staff PIN needs at least 6 characters."
    if pin.lower() in WEAK_PINS or len(set(pin)) == 1:
        return "That PIN is too easy to guess. Use the suggested one or choose another."
    if not is_chart_mode:
        if whatsapp_digits and not 8 <= len(whatsapp_digits) <= 15:
            return "The WhatsApp number must have 8 to 15 digits including the country code."
        if owner_email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", owner_email):
            return "The booking alert email does not look like an email address."
    return ""


@st.cache_resource
def _launched_agents():
    """Agents started from this page: slug -> {port, process}."""
    return {}


def find_free_port(start=8502, end=8600):
    for port in range(start, end):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    return None


def verify_python_syntax(code_text):
    """Checks that generated code is valid Python. It is compiled, never run, and no file is written."""
    if not (code_text or "").strip():
        return False, "The model returned no code."
    try:
        compile(code_text, "<generated>", "exec")
    except SyntaxError as error:
        return False, f"Syntax error on line {error.lineno}: {error.msg}"
    except (ValueError, RecursionError) as error:
        return False, f"The code could not be checked: {error}"
    return (
        True,
        "Syntax check passed. This does not prove the code works, so test it before using it.",
    )


@st.cache_data(ttl=30, show_spinner=False)
def _cached_load(client_id, memory_type, limit):
    # Errors are not cached: an exception inside a cached function is raised again on the next call.
    items, source = load_shared_memory(client_id=client_id, memory_type=memory_type, limit=limit)
    return list(items or []), str(source)


def clear_memory_cache():
    try:
        _cached_load.clear()
    except Exception as error:
        print(f"Cache clear failed: {type(error).__name__}")


def safe_load(client_id, memory_type=None, limit=20):
    """Loads memories (cached for 30 seconds). A broken backend gives an empty list instead of crashing the page."""
    try:
        items, source = _cached_load(client_id, memory_type, limit)
        return list(items), source
    except Exception as error:
        return [], f"unavailable ({type(error).__name__})"


def safe_save(**kwargs):
    """Saves a memory and returns (success, message). Never raises. Clears the read cache afterwards."""
    try:
        result = save_shared_memory(**kwargs)
    except Exception as error:
        return False, f"Could not save ({type(error).__name__})."
    finally:
        clear_memory_cache()
    if isinstance(result, tuple) and len(result) == 2:
        return bool(result[0]), str(result[1])
    return bool(result), str(result)


REQUIREMENTS_TEXT = (
    "# Keep the UI runtime aligned with the tested Streamlit release.\n"
    "streamlit==1.67.0\nrequests>=2.31\npandas>=2.0\nopenpyxl>=3.1\ngspread>=6.0\ngoogle-auth>=2.20\nedge-tts>=6.1\n"
)


def deploy_readme(agent_filename, slug):
    return f"""# Deploying {agent_filename}

1. Put every file from this ZIP in one folder (or one GitHub repository).
2. Install the libraries:  pip install -r requirements.txt
3. Copy secrets.toml.example to .streamlit/secrets.toml and fill in the values.
   On Streamlit Community Cloud, paste the same lines into the app's Secrets box instead. Never commit real secrets.
4. Run it:  streamlit run {agent_filename}

## Staff PIN
The file contains only a scrambled (hashed) copy of the staff PIN, so the PIN cannot be read from it.
To change the PIN without rebuilding, set {slug.upper()}_PIN in the secrets. Use at least 6 characters.
After 5 wrong PIN attempts the login locks for 5 minutes.

## Memory backend
The agent saves leads and notes through cloud_memory.py. Set SUPABASE_URL, SUPABASE_KEY and CLIENT_MEMORY_TOKEN
(the token comes from the studio's "Create database key" button), or the MYSQL_* values, or leave them out to use a local file.
SUPABASE_KEY must be the PUBLISHABLE key. Never put the secret (service_role) key in a client app.
If the owner portal or the logs say "Supabase failed", check the token first.

## Things to know before going live
- global_booking.py and multilingual_fallback.py must be next to the agent file. The concierge and full-suite agents do not start without it.
- Free hosting can put an app to sleep after a period with no visitors, so the first visitor may wait for it to wake up.
- The booking form collects names and phone numbers. Check the data-protection rules that apply in your country and
  give customers a way to ask for removal.
- Visitors are rate-limited (chat, bookings, analysis) to protect your AI quota. Limits restart when the app restarts.
"""


def secrets_example(slug):
    return f"""# Copy to .streamlit/secrets.toml. Replace every value. Delete lines you do not use.
GROQ_API_KEY = "your-groq-key"
# GROQ_MODELS = "llama-3.1-8b-instant,llama-3.3-70b-versatile"   # comma-separated, first one is tried first
{slug.upper()}_PIN = "choose-a-new-pin-of-6-or-more-characters"

SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-PUBLISHABLE-key"   # sb_publishable_... ; never the secret / service_role key
CLIENT_MEMORY_TOKEN = "token-made-in-the-studio-for-this-client"

# MYSQL_HOST = ""
# MYSQL_PORT = "3306"
# MYSQL_USER = ""
# MYSQL_PASSWORD = ""
# MYSQL_DATABASE = ""

# GOOGLE_SHEET_ID = ""
# [gcp_service_account]
# (paste the service-account JSON fields here)
"""


def render_db_key_panel(slug, key_prefix):
    """Make or switch off the database key for one client. The token is shown once and never stored."""
    with st.expander("🗝️ Database key for this client (Supabase)", expanded=False):
        st.caption(
            "Each client app should hold the PUBLIC key plus its own token. The token only opens this client's own "
            "leads. Never put the master (secret / service_role) key in a client app."
        )
        if memory_mode() != "admin":
            st.info("Tokens are made here with the master key. Add SUPABASE_URL and SUPABASE_KEY (master key) to this studio's secrets.")
            return
        c_make, c_off = st.columns(2)
        with c_make:
            make = st.button(
                "🗝️ Create / replace database key", key=f"{key_prefix}_issue_db_key", width="stretch"
            )
        with c_off:
            off = st.button(
                "🚫 Switch this client's key off", key=f"{key_prefix}_revoke_db_key", width="stretch"
            )
        if make:
            made, token_or_msg = issue_client_token(slug)
            if made:
                project_url = _read_secret("SUPABASE_URL") or "https://your-project.supabase.co"
                public_key = _read_secret("SUPABASE_PUBLIC_KEY") or "paste-the-publishable-key-here"
                st.success(
                    "Key created. Copy it now: it is shown only once and cannot be read back later. "
                    "Making a new one switches the old one off."
                )
                st.code(
                    f'SUPABASE_URL = {json.dumps(project_url)}\n'
                    f'SUPABASE_KEY = {json.dumps(public_key)}\n'
                    f'CLIENT_MEMORY_TOKEN = {json.dumps(token_or_msg)}',
                    language="toml",
                )
                if public_key.startswith("paste"):
                    st.caption(
                        "Replace the SUPABASE_KEY line with your project's publishable key (Supabase, Settings, API Keys). "
                        "Add SUPABASE_PUBLIC_KEY to this studio's secrets and it will be filled in for you."
                    )
            else:
                st.error(token_or_msg)
        if off:
            done, msg = revoke_client_token(slug)
            (st.success if done else st.error)(msg)


def detect_location_languages(location_text: str) -> list[str]:
    loc = (location_text or "").lower()
    if any(k in loc for k in ("kumasi", "antoa", "ejisu", "obuasi", "mampong", "konongo", "sunyani", "techiman", "ashanti", "bono")):
        return ["English", "Asante Twi", "Ghanaian Pidgin"]
    if any(k in loc for k in ("accra", "tema", "madina", "kasoa", "osu", "east legon", "spintex", "dansoman", "greater accra")):
        return ["English", "Ga", "Twi", "Ghanaian Pidgin"]
    if any(k in loc for k in ("takoradi", "sekondi", "cape coast", "tarkwa", "winneba", "elmina", "central", "western")):
        return ["English", "Fante", "Ghanaian Pidgin"]
    if any(k in loc for k in ("tamale", "bolgatanga", "wa", "yendi", "bawku", "northern", "savannah", "upper east", "upper west")):
        return ["English", "Dagbani", "Hausa", "Ghanaian Pidgin"]
    if any(k in loc for k in ("ho", "hohoe", "keta", "kpando", "aflao", "volta", "oti")):
        return ["English", "Ewe", "Ghanaian Pidgin"]
    if any(k in loc for k in ("koforidua", "nsawam", "nkawkaw", "akosombo", "eastern")):
        return ["English", "Akuapem Twi", "Ghanaian Pidgin"]
    if "ghana" in loc:
        return ["English", "Ghanaian Pidgin", "Twi"]
    return ["English", "French", "Spanish", "Arabic"]

def build_deploy_zip(agent_filename, agent_code):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    slug = agent_filename[: -len("_agent.py")] if agent_filename.endswith("_agent.py") else agent_filename
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(agent_filename, agent_code)
        zf.writestr("requirements.txt", REQUIREMENTS_TEXT)
        zf.writestr("README.md", deploy_readme(agent_filename, slug))
        zf.writestr("secrets.toml.example", secrets_example(slug))
        zf.writestr(".streamlit/config.toml", '[theme]\nbase = "dark"\nprimaryColor = "#0d9488"\nbackgroundColor = "#090d16"\nsecondaryBackgroundColor = "#0f172a"\ntextColor = "#f8fafc"\nfont = "sans serif"\nbaseFontSize = 16\n')
        for helper_file in ("cloud_memory.py", "global_booking.py", "multilingual_fallback.py"):
            helper_path = os.path.join(base_dir, helper_file)
            if os.path.exists(helper_path):
                zf.write(helper_path, arcname=helper_file)
        sales_upload_path = os.path.join(base_dir, "client_demos", "sales_upload.py")
        if os.path.exists(sales_upload_path):
            zf.write(sales_upload_path, arcname="sales_upload.py")
    buf.seek(0)
    return buf.getvalue()


# --- SIDEBAR: ENGINE & ACTIVE CLIENT MEMORY ---
st.sidebar.header("⚙️ AI Engine & Memory")
provider = st.sidebar.selectbox("AI Engine:", ["Groq (Cloud)", "Ollama (Offline)"])
default_model = "llama-3.1-8b-instant" if provider == "Groq (Cloud)" else "llama3.2:3b"
model_name = st.sidebar.text_input(
    "Model:", value=default_model, key=f"model_{provider}"
)
api_key = ""
if provider == "Groq (Cloud)":
    api_key = st.sidebar.text_input(
        "Groq API Key (Optional if in secrets.toml):", type="password"
    )

st.sidebar.divider()
saved_agents, _ = safe_load(
    client_id="agency_portfolio", memory_type="client_agent", limit=50
)

known_slugs = [DEFAULT_CLIENT_ID]
for entry in saved_agents:
    match = re.search(r"client_id:\s*([a-z0-9_]+)", str(entry))
    if match and match.group(1) not in known_slugs:
        known_slugs.append(match.group(1))

selected_existing = st.sidebar.selectbox(
    "Quick-Select Saved Client:",
    ["(Type custom ID below)"] + known_slugs,
)
typed_client_id = st.sidebar.text_input(
    "Active Workspace / Client ID:",
    value=(
        DEFAULT_CLIENT_ID
        if selected_existing == "(Type custom ID below)"
        else selected_existing
    ),
    help="Isolates memories in Supabase, MySQL, and Google Sheets by client.",
).strip()

active_client_id = (
    make_client_slug(typed_client_id) if typed_client_id else DEFAULT_CLIENT_ID
)
if typed_client_id and active_client_id != typed_client_id:
    st.sidebar.caption(f"Using the safe ID: `{active_client_id}`")

mirror_to_sheets = st.sidebar.checkbox(
    "📊 Mirror New Memories to Google Sheets", value=True
)

if st.sidebar.button("🔄 Refresh memories", key="refresh_memories_btn", width="stretch"):
    clear_memory_cache()
    st.rerun()
learned_items, memory_source = safe_load(client_id=active_client_id, limit=15)
st.sidebar.caption(f"🗄️ Memory Backend: {memory_source}")
st.sidebar.metric("🧠 Active Client Memories", len(learned_items))
st.sidebar.metric("🏢 Built Client Agents", len(saved_agents))
# import datetime
# import hashlib
# import hmac
# import html
# import os
# import re
# import time
# from urllib.parse import quote, urlunsplit
# import requests
# import streamlit as st
#
# st.set_page_config(page_title=__PAGE_TITLE__, page_icon="🤖", layout="wide")
# st.markdown(
#     '''<style>
#     :root, html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
#         color-scheme: dark !important;
#         -webkit-text-size-adjust: 100%;
#     }}
#     [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 12px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } @media (max-width: 768px) {{
#         .block-container {{ padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; min-width: 0 !important; }}
#         input, textarea, select {{ font-size: 16px !important; }}
#         button, [role="tab"], .stLinkButton > a, summary {{ min-width: 44px !important; min-height: 44px !important; }}
#         [data-testid="stExpander"] summary {{ box-sizing: border-box !important; min-height: 44px !important; }}
#         [data-testid="stHorizontalBlock"] {{ flex-direction: column !important; }} [data-testid="stColumn"] {{ width: 100% !important; flex: 1 1 100% !important; }}
#     }}
#     </style>''',
#     unsafe_allow_html=True,
# )
#
# from cloud_memory import load_shared_memory, save_shared_memory
#
# try:
#     from cloud_memory import holds_secret_key
# except ImportError:  # an older cloud_memory.py without the check
#     def holds_secret_key():
#         return False
#
# from global_booking import (
#     build_whatsapp_link,
#     normalize_international_phone,
#     render_global_confirmation_actions,
#     render_owner_counter_qr,
#     send_owner_email_alert,
# )
#
# CLIENT_ID = __CLIENT_ID__
# BUSINESS_NAME = __BUSINESS_NAME__
# INDUSTRY = __INDUSTRY__
# LOCATION = __LOCATION__
# REPLY_LANGUAGES = __REPLY_LANGUAGES__
# BUSINESS_WHATSAPP = __BUSINESS_WHATSAPP__
# OWNER_EMAIL = __OWNER_EMAIL__
# SERVICES_INFO = __SERVICES_INFO__
# CONVERSION_GOAL = __CONVERSION_GOAL__
# ACCENT_COLOR = __ACCENT_COLOR__
# STAFF_PIN_SALT = __STAFF_PIN_SALT__
# STAFF_PIN_HASH = __STAFF_PIN_HASH__
# CLIENT_URL = __CLIENT_URL__
# RECEIPT_PREFIX = __RECEIPT_PREFIX__
# WHITE_LABEL = __WHITE_LABEL__
#
#
#
# def get_secret(name, default=""):
#     val = os.environ.get(name, "").strip().strip('"').strip("'")
#     if val:
#         return val
#     try:
#         return str(st.secrets.get(name, default)).strip().strip('"').strip("'")
#     except Exception:
#         return default
#
#
# GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
# GROQ_MODELS = [
#     m.strip()
#     for m in (get_secret("GROQ_MODELS") or "llama-3.1-8b-instant,llama-3.3-70b-versatile").split(",")
#     if m.strip()
# ]
# RATE_LIMIT_REPLY = (
#     "We are getting a lot of messages right now. Please use the booking form or WhatsApp "
#     "and the team will help you directly."
# )
# PIN_MAX_FAILS = 5
# PIN_WINDOW_SECONDS = 300
#
#
# def pin_matches(entered):
#     # A deployment secret named <CLIENT_ID>_PIN (plain text) overrides the PIN built into this file.
#     entered_bytes = str(entered).encode("utf-8")
#     override = get_secret(f"{{CLIENT_ID.upper()}}_PIN")
#     if override:
#         return hmac.compare_digest(entered_bytes, override.encode("utf-8"))
#     digest = hashlib.pbkdf2_hmac("sha256", entered_bytes, STAFF_PIN_SALT.encode("utf-8"), 200_000).hex()
#     return hmac.compare_digest(digest.encode("ascii"), STAFF_PIN_HASH.encode("ascii"))
#
#
# @st.cache_resource
# def _login_fail_log():
#     # Wrong-PIN times, shared by every visitor of this running app.
#     return []
#
#
# def login_lock_remaining():
#     now = time.time()
#     log = _login_fail_log()
#     log[:] = [t for t in log if now - t < PIN_WINDOW_SECONDS]
#     if len(log) >= PIN_MAX_FAILS:
#         return int(PIN_WINDOW_SECONDS - (now - log[0])) + 1
#     return 0
#
#
# def record_login_failure(attempt):
#     # The same wrong text, left in the box while the page reruns, counts once.
#     if st.session_state.get("_last_bad_pin") != attempt:
#         st.session_state["_last_bad_pin"] = attempt
#         _login_fail_log().append(time.time())
#
#
# @st.cache_resource
# def _rate_log():
#     return {{}}
#
#
# def allow_action(name, session_limit, shared_limit, window_seconds):
#     # Counts actions per visitor session and across all visitors. A determined attacker can open
#     # many sessions, so the shared limit is the real cap on AI cost and owner emails.
#     now = time.time()
#     key = "_rl_" + name
#     mine = [t for t in st.session_state.get(key, []) if now - t < window_seconds]
#     shared = _rate_log().setdefault(name, [])
#     shared[:] = [t for t in shared if now - t < window_seconds]
#     if len(mine) >= session_limit or len(shared) >= shared_limit:
#         st.session_state[key] = mine
#         return False
#     mine.append(now)
#     shared.append(now)
#     st.session_state[key] = mine
#     return True
#
#
# def save_memory(client_id, memory_type, content):
#     try:
#         result = save_shared_memory(client_id, memory_type, content)
#     except Exception as error:
#         return False, f"Could not save ({{type(error).__name__}})."
#     if isinstance(result, tuple) and len(result) == 2:
#         saved, message = bool(result[0]), str(result[1])
#     else:
#         saved, message = bool(result), str(result)
#     if saved:
#         load_public_memories.clear()
#     return saved, message
#
#
# PUBLIC_MEMORY_TYPE = "faq_or_price_update"
#
#
# @st.cache_data(ttl=30, show_spinner=False)
# def load_public_memories(client_id, limit):
#     # Only owner-approved FAQ and price notes reach the AI and the public page.
#     # Bookings (lead_log) and spreadsheet insights (analyst_log) are never loaded here.
#     try:
#         items, source = load_shared_memory(
#             client_id=client_id, memory_type=PUBLIC_MEMORY_TYPE, limit=limit
#         )
#         return [str(x) for x in (items or [])], str(source)
#     except Exception as error:
#         return [], f"unavailable ({{type(error).__name__}})"
#
#
# def transcribe_voice_note(audio_bytes: bytes, file_name: str = "voice.wav", mime_type: str = "audio/wav") -> str:
#     groq_key = get_secret("GROQ_API_KEY")
#     if not groq_key:
#         st.session_state["voice_err_hint"] = "Voice input is temporarily unavailable. Please type your message below."
#         return ""
#     if not audio_bytes or len(audio_bytes) < 150:
#         st.session_state["voice_err_hint"] = "Recording was too short — speak for 2–3 seconds and tap Stop."
#         return ""
#     hdr = audio_bytes[:4]
#     if hdr == b"RIFF":
#         fname, mtype = "voice.wav", "audio/wav"
#     elif hdr == b"OggS":
#         fname, mtype = "voice.ogg", "audio/ogg"
#     elif hdr == b"\x1aE\xdf\xa3":
#         fname, mtype = "voice.webm", "audio/webm"
#     else:
#         fname = (file_name or "voice.wav").strip()
#         mtype = (mime_type or "audio/wav").strip()
#     for w_model in ("whisper-large-v3-turbo", "whisper-large-v3"):
#         for _attempt in range(2):
#             try:
#                 res = requests.post(
#                     GROQ_CHAT_URL.replace("/chat/completions", "/audio/transcriptions"),
#                     headers={{"Authorization": f"Bearer {{groq_key}}"}},
#                     files={{"file": (fname, audio_bytes, mtype)}},
#                     data={{"model": w_model, "response_format": "json"}},
#                     timeout=30,
#                 )
#                 if res.status_code == 200:
#                     txt = str(res.json().get("text", "")).strip()
#                     if txt:
#                         st.session_state["voice_err_hint"] = ""
#                         return txt
#                 elif res.status_code in (500, 502, 503):
#                     continue
#                 else:
#                     st.session_state["voice_err_hint"] = f"Voice API status {{res.status_code}} — please try again or type."
#                     break
#             except Exception as exc:
#                 st.session_state["voice_err_hint"] = f"Voice network error ({{type(exc).__name__}}) — try typing below."
#     return ""
#
# def synthesize_reply_audio(reply_text: str, lang_hint: str = ""):
#     clean_txt = re.sub(r"[\*#_`>\[\]]+", "", str(reply_text or "")).strip()
#     if not clean_txt:
#         return None
#     low = clean_txt.lower()
#     if any(w in low for w in ("akwaaba", "yɛwɔ", "nnuro", "hyehyɛ", "ojekoo", "wòezɔ", "antire", "sannu", "wetin", "dey for you", "edur fofor")):
#         return None
#     voice = "en-GH-AbeoNeural"
#     if any(w in low for w in ("bonjour", "voici", "bienvenue", "ordonnance", "livraison", "réservation")):
#         voice = "fr-FR-HenriNeural"
#     elif any(w in low for w in ("hola", "bienvenido", "recarga", "entrega", "reserva", "precios")):
#         voice = "es-ES-AlvaroNeural"
#     elif any(c in clean_txt for c in "ابتسعم"):
#         voice = "ar-SA-HamedNeural"
#     try:
#         import asyncio
#         import edge_tts
#         async def _gen(v_name: str) -> bytes:
#             comm = edge_tts.Communicate(clean_txt[:550], v_name)
#             chunks = []
#             async for ch in comm.stream():
#                 if ch["type"] == "audio":
#                     chunks.append(ch["data"])
#             return b"".join(chunks)
#         try:
#             audio_out = asyncio.run(_gen(voice))
#         except Exception:
#             audio_out = asyncio.run(_gen("en-US-AndrewNeural"))
#         return audio_out if audio_out else None
#     except Exception:
#         return None
#
# def ask_concierge(messages, live_updates):
#     updates_block = "\n".join(f"- {{u}}" for u in live_updates) if live_updates else "- Standard hours and pricing apply."
#     _lang_directive = "Detect the exact language or Ghanaian dialect the customer writes in (English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, French, Spanish, or Arabic) and reply 100% in that same language. If you do not recognize or support the language, reply in clear English by default."
#     for _u in live_updates:
#         if str(_u).startswith("IMPORTANT: Reply naturally in "):
#             _lang_directive = str(_u) + " Write your entire response in that language."
#             break
#     system_prompt = (
#         f"CRITICAL LANGUAGE INSTRUCTION: {{_lang_directive}}\n"
#         f"You are the friendly, professional AI concierge for {{BUSINESS_NAME}} ({{INDUSTRY}}) in {{LOCATION}}.\n"
#         f"Services, Prices & Hours:\n{{SERVICES_INFO}}\n\n"
#         f"Live Business Updates & FAQs:\n{{updates_block}}\n\n"
#         f"Primary Goal: {{CONVERSION_GOAL}}. Answer directly using only the prices and details above, "
#         "and encourage visitors to use the booking form on the right to lock in their slot.\n"
#         "Rules: You are an automated assistant. If the answer is not in the details above, say you are not sure "
#         "and suggest contacting the business. Never invent prices, hours or availability. Do not give medical, "
#         "legal or financial advice. Never share information about other customers or bookings.\n"
#         "LANGUAGE RULE: Automatically detect the language or local dialect the customer writes in "
#         "(such as English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, "
#         "French, Spanish, or Arabic) and ALWAYS reply naturally in that exact same language unless "
#         "an explicit reply language override is given in the live updates above."
#     )
#     groq_key = get_secret("GROQ_API_KEY")
#     if groq_key:
#         chat_url = GROQ_CHAT_URL
#         headers = {{"Authorization": f"Bearer {{groq_key}}", "Content-Type": "application/json"}}
#         for m_name in GROQ_MODELS:
#             try:
#                 res = requests.post(
#                     chat_url,
#                     headers=headers,
#                     json={{
#                         "model": m_name,
#                         "messages": [{{"role": "system", "content": system_prompt}}] + messages,
#                         "temperature": 0.4,
#                         "max_tokens": 600,
#                     }},
#                     timeout=25,
#                 )
#                 if res.status_code == 200:
#                     choices = res.json().get("choices") or []
#                     first = next(iter(choices), {{}})
#                     text = str(first.get("message", {{}}).get("content", "")).strip()
#                     if text:
#                         return text
#             except Exception:
#                 continue
#
#     from multilingual_fallback import multilingual_fallback
#     return multilingual_fallback(BUSINESS_NAME, SERVICES_INFO, messages, live_updates)
#
# client_link_html = (
#     f' &bull; <a href="{{html.escape(CLIENT_URL, quote=True)}}" target="_blank" '
#     'style="color:#ffffff; text-decoration:underline; font-weight:600;">🌐 Website</a>'
#     if CLIENT_URL
#     else ""
# )
#
# st.markdown(
#     "<style>"
#     "#MainMenu {{visibility: hidden;}}"
#     "header[data-testid='stHeader'] {{background: transparent;}}"
#     "footer {{visibility: hidden;}}"
#     f".asm-hero {{padding: 24px 28px; border-radius: 16px; color: #ffffff; margin-bottom: 18px; background: linear-gradient(125deg, #0f172a 0%, #1e293b 45%, {{ACCENT_COLOR}} 100%);}}"
#     ".asm-footer {{margin-top: 36px; padding: 16px 0; border-top: 1px solid rgba(148, 163, 184, 0.22); text-align: center; font-size: 13px; color: #64748b;}}"
#     f".asm-footer a {{color: {{ACCENT_COLOR}}; text-decoration: none; font-weight: 600; margin: 0 8px;}}"
#     '''
# /* === ASM Modern SaaS Chatbot Interface === */
# div[data-testid="stVerticalBlockBorderWrapper"] {{
#     background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
#     border: 1px solid rgba(20, 184, 166, 0.28) !important;
#     border-radius: 18px !important;
#     box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35) !important;
#     padding: 1rem 1.15rem !important;
# }}
# div[data-testid="stChatMessage"] {{
#     background: rgba(30, 41, 59, 0.65) !important;
#     border: 1px solid rgba(148, 163, 184, 0.16) !important;
#     border-radius: 16px !important;
#     padding: 0.85rem 1rem !important;
#     margin-bottom: 0.65rem !important;
#     backdrop-filter: blur(8px);
# }}
# div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {{
#     background: linear-gradient(135deg, rgba(13, 148, 136, 0.24), rgba(15, 118, 110, 0.18)) !important;
#     border-color: rgba(20, 184, 166, 0.45) !important;
#     margin-left: 2.5rem !important;
#     flex-direction: row-reverse !important;
#     text-align: right !important;
# }}
# div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {{
#     margin-right: 1.5rem !important;
# }}
# div[data-testid="stColumn"] button[kind="secondary"] {{
#     border-radius: 999px !important;
#     border: 1px solid rgba(20, 184, 166, 0.38) !important;
#     background: rgba(13, 148, 136, 0.12) !important;
#     color: #ccfbf1 !important;
#     font-weight: 500 !important;
#     transition: all 0.18s ease !important;
# }}
# div[data-testid="stColumn"] button[kind="secondary"]:hover {{
#     background: rgba(13, 148, 136, 0.28) !important;
#     border-color: #2dd4bf !important;
#     transform: translateY(-1px);
# }}
# div[data-testid="stChatInput"] > div {{
#     border-radius: 999px !important;
#     border: 1px solid rgba(20, 184, 166, 0.45) !important;
#     background: rgba(15, 23, 42, 0.95) !important;
#     box-shadow: 0 4px 18px rgba(13, 148, 136, 0.15) !important;
# }}
#
# </style>'''
#     '<div class="asm-hero">'
#     f'<p style="margin:0; font-size:12px; font-weight:700;">🟢 AI CONCIERGE &bull; {{html.escape(INDUSTRY.upper())}}</p>'
#     f'<h1 style="margin:8px 0 4px; font-size:28px; color:#ffffff;">{{html.escape(BUSINESS_NAME)}}</h1>'
#     f'<p style="margin:0; font-size:14.5px; color:#e2e8f0;">📍 {{html.escape(LOCATION)}}{{client_link_html}}</p>'
#
#     "</div>",
#     unsafe_allow_html=True,
# )
#
# owner_pin_entered = str(st.session_state.get("owner_portal_pin", "") or "")
# owner_ok = False
# owner_msg = ""
# if owner_pin_entered:
#     wait_seconds = login_lock_remaining()
#     if wait_seconds:
#         owner_msg = f"Too many wrong PIN attempts. Try again in about {{wait_seconds}} seconds."
#     elif pin_matches(owner_pin_entered):
#         owner_ok = True
#     else:
#         owner_msg = "Incorrect Staff PIN."
#         record_login_failure(owner_pin_entered)
#
# live_memories, mem_source = load_public_memories(CLIENT_ID, 15)
# tab_public, tab_owner = st.tabs(["💬 Chat", "🔐 Owner"])
#
# with tab_public:
#     col_chat, col_form = st.columns([1.3, 1])
#     with col_chat:
#         h_title, h_clear = st.columns([3, 1])
#         h_title.subheader("💬 Ask Our Virtual Concierge")
#         if h_clear.button("🗑️ Clear", key="clear_chat_btn", width="stretch"):
#             st.session_state["chat_history"] = [
#                 {{"role": "assistant", "content": f"Welcome to {{BUSINESS_NAME}}! How can I help you today?"}}
#             ]
#             st.rerun()
#         chat_lang = "Auto-Detect Visitor Language"
#
#         q1, q2, q3 = st.columns(3)
#         quick_prompt = None
#         if q1.button("💰 Services & Prices", width="stretch"):
#             quick_prompt = "What services do you offer and what are your prices?"
#         if q2.button("🕒 Hours & Location", width="stretch"):
#             quick_prompt = "What are your opening hours and exact location?"
#         if q3.button("📅 How to Book", width="stretch"):
#             quick_prompt = "How do I book an appointment?"
#
#         st.session_state.setdefault(
#             "chat_history",
#             [{{"role": "assistant", "content": f"Welcome to {{BUSINESS_NAME}}! How can I help you today?"}}],
#         )
#         box = st.container(height=340)
#         with box:
#             for m in st.session_state["chat_history"]:
#                 icon = "🤖" if m["role"] == "assistant" else "👤"
#                 st.chat_message(m["role"], avatar=icon).write(m["content"])
#
#         chat_input_value = st.chat_input(
#             "Type a message or record audio...",
#             accept_audio=True,
#             audio_sample_rate=16000,
#         )
#         typed_prompt = chat_input_value.text.strip() if chat_input_value else ""
#         voice_prompt = None
#         audio_note = chat_input_value.audio if chat_input_value else None
#         if audio_note is not None:
#             with st.spinner("🎧 Listening..."):
#                 voice_prompt = transcribe_voice_note(
#                     audio_note.getvalue(),
#                     getattr(audio_note, "name", "voice.wav"),
#                     getattr(audio_note, "type", "audio/wav"),
#                 )
#             if not voice_prompt:
#                 st.warning(
#                     st.session_state.get("voice_err_hint")
#                     or "Could not hear clearly — try speaking for 2–3 seconds or type."
#                 )
#         is_voice_turn = bool(voice_prompt and not typed_prompt)
#         _raw_cand = (typed_prompt or voice_prompt or quick_prompt or '').strip()
#         active_prompt = _raw_cand if len(re.sub(r'[\W_]+', '', _raw_cand)) >= 2 else None
#         active_prompt = active_prompt[:500] if active_prompt else active_prompt
#         if active_prompt:
#             st.session_state["chat_history"].append({{"role": "user", "content": active_prompt}})
#             with box:
#                 st.chat_message("user", avatar="👤").write(active_prompt)
#                 with st.chat_message("assistant", avatar="🤖"):
#                     with st.spinner("Checking details..."):
#                         if allow_action("chat", 30, 300, 3600):
#                             _lang_note = f"IMPORTANT: Reply naturally in {{chat_lang}}." if chat_lang != "Auto-Detect Visitor Language" else ""
#                             _mem_with_lang = ([_lang_note] + list(live_memories)) if _lang_note else live_memories
#                             reply = ask_concierge(st.session_state["chat_history"][-8:], _mem_with_lang)
#                         else:
#                             reply = RATE_LIMIT_REPLY
#                         st.write(reply)
#                         if is_voice_turn:
#                             _auto_mp3 = synthesize_reply_audio(reply, chat_lang)
#                             if _auto_mp3:
#                                 st.session_state["last_reply_audio"] = _auto_mp3
#                                 st.session_state["last_reply_tts_text"] = ""
#                                 st.audio(_auto_mp3, format="audio/mp3", autoplay=True)
#                             else:
#                                 st.session_state["last_reply_audio"] = None
#                                 st.session_state["last_reply_tts_text"] = re.sub(r"[\*#_`>\[\]]+", "", reply)[:320]
#             st.session_state["chat_history"].append({{"role": "assistant", "content": reply}})
#         if st.session_state.get("last_reply_audio"):
#             st.audio(st.session_state["last_reply_audio"], format="audio/mp3")
#         elif st.session_state.get("last_reply_tts_text"):
#             import json as _json
#             _spoken = _json.dumps(st.session_state["last_reply_tts_text"]).replace("<", "\\u003c")
#             st.html(
#                 f"<script>try{{window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance({{_spoken}});u.rate=1.0;window.speechSynthesis.speak(u);}}catch(e){{}}</script>",
#                 unsafe_allow_javascript=True,
#             )
#             st.session_state["last_reply_tts_text"] = ""
#         _last_a = next((m["content"] for m in reversed(st.session_state.get("chat_history", [])) if m.get("role") == "assistant"), "")
#         _wa_d = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
#         if _last_a and _wa_d and len(st.session_state.get("chat_history", [])) > 1:
#             _q_wa = build_whatsapp_link(
#                 _wa_d, f"Hi {{BUSINESS_NAME}}, following up on: {{_last_a[:220]}}"
#             )
#             st.link_button("📲 Continue This Inquiry on WhatsApp", _q_wa, width="stretch")
#
#         with st.expander("📎 Attachments", expanded=False):
#             st.info(
#                 "File attachments are not delivered by this demo. Please share files "
#                 "directly with the business over WhatsApp; do not upload sensitive files here."
#             )
#
#         wa_clean = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
#         if wa_clean:
#             direct_wa = build_whatsapp_link(
#                 wa_clean,
#                 f"Hello {{BUSINESS_NAME}}, I have a question from your website.",
#             )
#             st.link_button("📲 Prefer WhatsApp? Chat With Us Directly", direct_wa, width="stretch")
#
#     with col_form:
#         st.subheader(f"📅 {{CONVERSION_GOAL}}")
#         with st.container(border=True):
#             st.markdown("**Services & Hours**")
#             st.markdown(SERVICES_INFO)
#             _catalog_items = {{}}
#             for _raw_ln in SERVICES_INFO.splitlines():
#                 _m_price = re.search(r"\*\*([^*]+)\*\*.*?(?:GHS|₵)\s*(\d+(?:\.\d+)?)", _raw_ln, flags=re.I)
#                 if _m_price:
#                     _label = f"{{_m_price.group(1).strip()}} (GHS {{_m_price.group(2)}})"
#                     _catalog_items[_label] = float(_m_price.group(2))
#             if _catalog_items and re.sub(r"\D", "", BUSINESS_WHATSAPP or ""):
#                 st.divider()
#                 st.markdown("**🛒 Quick Order Cart & Instant WhatsApp Checkout**")
#                 _picked = st.multiselect(
#                     "Select items / services to order:",
#                     list(_catalog_items.keys()),
#                     key="quick_order_cart_items",
#                 )
#                 if _picked:
#                     _total_ghs = sum(_catalog_items[x] for x in _picked)
#                     st.success(f"**Estimated Total: GHS {{_total_ghs:,.2f}}**")
#                     _wa_num = re.sub(r"\D", "", BUSINESS_WHATSAPP)
#                     _order_msg = (
#                         f"Hello {{BUSINESS_NAME}}, I would like to place an order:\n"
#                         + "\n".join(f"- {{x}}" for x in _picked)
#                         + f"\nEstimated Total: GHS {{_total_ghs:,.2f}}"
#                     )
#                     _cart_wa_url = build_whatsapp_link(_wa_num, _order_msg)
#                     st.link_button(f"📲 Send Order to WhatsApp (GHS {{_total_ghs:,.2f}})", _cart_wa_url, width="stretch")
#
#         st.caption(f"Your details are used only to respond to this request. Contact {{BUSINESS_NAME}} to ask for them to be removed.")
#         with st.form("booking_form", clear_on_submit=False):
#             cust_name = st.text_input("Full Name", max_chars=80)
#             cust_phone = st.text_input("International Phone / WhatsApp (e.g. 055... or +44...)", max_chars=30)
#             pref_date = st.date_input("Preferred Date", value=datetime.date.today() + datetime.timedelta(days=1), min_value=datetime.date.today())
#             pref_time = st.time_input("Preferred Time", value=datetime.time(10, 0))
#             details = st.text_area("Service & Notes", height=90, max_chars=500)
#             consent = st.checkbox(f"I agree that {{BUSINESS_NAME}} may store my name and phone number to respond to this request.", key="booking_consent")
#             submitted = st.form_submit_button("✅ Confirm & Continue", width="stretch")
#
#         if submitted:
#             phone_digits = re.sub(r"\D", "", cust_phone)
#             if not cust_name.strip() or not cust_phone.strip():
#                 st.warning("Please enter your full name and phone number.")
#             elif not 8 <= len(phone_digits) <= 15:
#                 st.warning("Please enter a valid phone number, for example 0241234567 or +447700900077.")
#             elif not consent:
#                 st.warning("Please tick the consent box so we can store your details and reply.")
#             elif not allow_action("booking", 3, 40, 3600):
#                 st.warning("Too many requests right now. Please contact us on WhatsApp instead.")
#             else:
#                 intl_phone = normalize_international_phone(cust_phone, default_country_code="233")
#                 formatted_phone = f"+{{intl_phone}}" if intl_phone else cust_phone.strip()
#                 appt_dt = datetime.datetime.combine(pref_date, pref_time)
#                 summary_text = (
#                     f"Name: {{cust_name.strip()}} | Phone: {{formatted_phone}} | "
#                     f"Date: {{appt_dt.strftime('%Y-%m-%d %H:%M')}} | Details: {{details.strip() or 'General inquiry'}}"
#                 )
#                 ok, backend_msg = save_memory(CLIENT_ID, "lead_log", summary_text)
#                 if ok:
#                     st.success("Your request has been received.")
#                     _rcpt_html = (
#                         f"<html><body style='font-family:Arial,sans-serif;max-width:520px;margin:24px auto;padding:20px;border:1px solid #cbd5e1;border-radius:12px;'>"
#                         f"<h2 style='margin:0 0 6px;color:#0f172a;'>{{html.escape(BUSINESS_NAME)}}</h2>"
#                         f"<p style='margin:0 0 14px;color:#475569;font-size:13px;'>{{html.escape(LOCATION)}} &bull; Official Booking &amp; Order Receipt</p><hr/>"
#                         f"<p><strong>Customer:</strong> {{html.escape(cust_name.strip())}}<br/>"
#                         f"<strong>Phone / WhatsApp:</strong> {{html.escape(formatted_phone)}}<br/>"
#                         f"<strong>Scheduled Date &amp; Time:</strong> {{appt_dt.strftime('%Y-%m-%d %H:%M')}}<br/>"
#                         f"<strong>Service / Order Details:</strong> {{html.escape(details.strip() or CONVERSION_GOAL)}}</p><hr/>"
#                         f"<p style='font-size:12px;color:#64748b;'>Official digital receipt issued by {{BUSINESS_NAME}}. Save or print this page for your records.</p>"
#                         f"</body></html>"
#                     )
#                     st.download_button("🧾 Download Printable Receipt (Print / Save PDF)", data=_rcpt_html.encode("utf-8"), file_name=f"{{CLIENT_ID}}_receipt.html", mime="text/html", width="stretch")
#                 else:
#                     st.error("We couldn't save your request just now. Please try again.")
#                 try:
#                     send_owner_email_alert(
#                         owner_email=OWNER_EMAIL,
#                         subject=f"New Request: {{cust_name.strip()}} — {{BUSINESS_NAME}}",
#                         body_text=summary_text,
#                     )
#                 except Exception as error:
#                     print(f"Owner alert failed: {{type(error).__name__}}")
#                 try:
#                     render_global_confirmation_actions(
#                         business_name=BUSINESS_NAME,
#                         business_whatsapp=BUSINESS_WHATSAPP,
#                         location=LOCATION,
#                         customer_name=cust_name.strip(),
#                         customer_phone=formatted_phone,
#                         service_summary=details.strip() or CONVERSION_GOAL,
#                         appointment_dt=appt_dt,
#                     )
#                 except Exception as error:
#                     print(f"Confirmation actions failed: {{type(error).__name__}}")
#                     st.info("Your request was received. The business will contact you.")
#
# with tab_owner:
#     st.subheader(f"📋 {{BUSINESS_NAME}} — Receptionist & Owner Portal")
#     st.text_input("Enter Staff / Owner PIN:", type="password", key="owner_portal_pin")
#     if owner_pin_entered:
#         if owner_ok:
#             if holds_secret_key() and not os.environ.get("ASM_DEMO_MODE"):
#                 st.warning("⚠️ This app is using the database MASTER key. That is fine on your own laptop for testing, but never deploy it for a client this way. Use the public key plus the client token made in the studio (see README.md).")
#             leads, source = load_shared_memory(client_id=CLIENT_ID, memory_type="lead_log", limit=100)
#             m1, m2 = st.columns(2)
#             m1.metric("📅 Total Bookings", len(leads))
#             m2.metric("☁️ Live Sync Source", source)
#             if leads:
#                 for idx, entry in enumerate(leads, start=1):
#                     text_entry = str(entry)
#                     phone_match = re.search(r"\+?\d{{10,15}}", text_entry)
#                     cust_digits = re.sub(r"\D", "", phone_match.group(0)) if phone_match else ""
#                     with st.container(border=True):
#                         c_info, c_act = st.columns([3, 1])
#                         with c_info:
#                             st.markdown(f"**Booking #{{idx}}**")
#                             st.write(text_entry)
#                         with c_act:
#                             if cust_digits:
#                                 reply_url = build_whatsapp_link(
#                                     cust_digits,
#                                     f"Hello! This is {{BUSINESS_NAME}} confirming your request ({{text_entry}}).",
#                                 )
#                                 st.link_button("💬 Reply on WhatsApp", reply_url, width="stretch")
#                 safe_rows = []
#                 for i, x in enumerate(leads, start=1):
#                     cell = str(x).replace('"', "'")
#                     if cell.startswith(("=", "+", "-", "@")):
#                         cell = "'" + cell
#                     safe_rows.append(f'{{i}},"{{cell}}"')
#                 csv_data = "Booking_Number,Details\n" + "\n".join(safe_rows)
#                 st.download_button("⬇️ Export Bookings (CSV / Excel)", data=csv_data.encode("utf-8"), file_name=f"{{CLIENT_ID}}_bookings.csv", mime="text/csv")
#             else:
#                 st.info("No bookings recorded yet.")
#         else:
#             st.error(owner_msg or "Incorrect Staff PIN.")
#
# if WHITE_LABEL:
#     footer_html = f'<div class="asm-footer">&copy; {{html.escape(BUSINESS_NAME)}} &bull; All Rights Reserved</div>'
# else:
#     footer_html = (
#         '<div class="asm-footer">'
#         'Powered by <strong>ASM DigPro AI (Ghana)</strong> &bull; '
#         '<a href="https://' + 'x.com/M_Abdul_Somed" target="_blank">ASM DigPro Storefront</a> &bull; '
#         '<a href="https://' + 'selar.com/m/M_Abdul_Somed" target="_blank">Selar Store</a>'
#         '</div>'
#     )
# st.markdown(footer_html, unsafe_allow_html=True)


# import datetime
# import hashlib
# import hmac
# import html
# import os
# import re
# import time
# from urllib.parse import quote, urlunsplit
# import pandas as pd
# import requests
# import streamlit as st
# from sales_upload import EmptySalesUploadError, parse_sales_upload
#
#
# @st.cache_data(ttl=300, show_spinner=False)
# def _cached_sales_upload(file_name, upload_bytes):
#     return parse_sales_upload(file_name, upload_bytes)
#
#
# @st.cache_data(ttl=300, show_spinner=False)
# def _cached_sales_chart(dataframe, x_col, y_col=None):
#     if y_col is None:
#         return dataframe[x_col].value_counts().rename_axis(x_col).to_frame("Count")
#     return dataframe.groupby(x_col, as_index=False)[y_col].sum().set_index(x_col)
#
#
# st.set_page_config(page_title=__PAGE_TITLE__, page_icon="🚀", layout="wide")
# st.markdown(
#     '''<style>
#     [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 12px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } @media (max-width: 768px) {{
#         input:not([type="checkbox"]):not([type="radio"]), textarea, select {{ font-size: 16px !important; min-height: 44px !important; }}
#         button, [role="tab"], .stLinkButton > a, summary {{ min-width: 44px !important; min-height: 44px !important; }}
#         [data-testid="stExpander"] summary {{ box-sizing: border-box !important; min-height: 44px !important; }}
#     }}
#     </style>''',
#     unsafe_allow_html=True,
# )
#
# from cloud_memory import load_shared_memory, save_shared_memory
#
# try:
#     from cloud_memory import holds_secret_key
# except ImportError:  # an older cloud_memory.py without the check
#     def holds_secret_key():
#         return False
#
# from global_booking import (
#     build_whatsapp_link,
#     normalize_international_phone,
#     render_global_confirmation_actions,
#     render_owner_counter_qr,
#     send_owner_email_alert,
# )
#
# CLIENT_ID = __CLIENT_ID__
# BUSINESS_NAME = __BUSINESS_NAME__
# INDUSTRY = __INDUSTRY__
# LOCATION = __LOCATION__
# REPLY_LANGUAGES = __REPLY_LANGUAGES__
# BUSINESS_WHATSAPP = __BUSINESS_WHATSAPP__
# OWNER_EMAIL = __OWNER_EMAIL__
# SERVICES_INFO = __SERVICES_INFO__
# CONVERSION_GOAL = __CONVERSION_GOAL__
# ACCENT_COLOR = __ACCENT_COLOR__
# STAFF_PIN_SALT = __STAFF_PIN_SALT__
# STAFF_PIN_HASH = __STAFF_PIN_HASH__
# CLIENT_URL = __CLIENT_URL__
# RECEIPT_PREFIX = __RECEIPT_PREFIX__
# WHITE_LABEL = __WHITE_LABEL__
#
#
# def get_secret(name, default=""):
#     val = os.environ.get(name, "").strip().strip('"').strip("'")
#     if val:
#         return val
#     try:
#         return str(st.secrets.get(name, default)).strip().strip('"').strip("'")
#     except Exception:
#         return default
#
#
# def call_groq_chat(system_prompt, messages, temperature=0.35, max_tokens=700):
#     groq_key = get_secret("GROQ_API_KEY")
#     if not groq_key:
#         return None
#     chat_url = GROQ_CHAT_URL
#     headers = {{"Authorization": f"Bearer {{groq_key}}", "Content-Type": "application/json"}}
#     for m_name in GROQ_MODELS:
#         try:
#             res = requests.post(
#                 chat_url,
#                 headers=headers,
#                 json={{
#                     "model": m_name,
#                     "messages": [{{"role": "system", "content": system_prompt}}] + messages,
#                     "temperature": temperature,
#                     "max_tokens": max_tokens,
#                 }},
#                 timeout=30,
#             )
#             if res.status_code == 200:
#                 choices = res.json().get("choices") or []
#                 first = next(iter(choices), {{}})
#                 text = str(first.get("message", {{}}).get("content", "")).strip()
#                 if text:
#                     return text
#         except Exception:
#             continue
#     return None
#
#
# GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
# GROQ_MODELS = [
#     m.strip()
#     for m in (get_secret("GROQ_MODELS") or "llama-3.1-8b-instant,llama-3.3-70b-versatile").split(",")
#     if m.strip()
# ]
# RATE_LIMIT_REPLY = (
#     "We are getting a lot of messages right now. Please use the booking form or WhatsApp "
#     "and the team will help you directly."
# )
# PIN_MAX_FAILS = 5
# PIN_WINDOW_SECONDS = 300
#
#
# def pin_matches(entered):
#     # A deployment secret named <CLIENT_ID>_PIN (plain text) overrides the PIN built into this file.
#     entered_bytes = str(entered).encode("utf-8")
#     override = get_secret(f"{{CLIENT_ID.upper()}}_PIN")
#     if override:
#         return hmac.compare_digest(entered_bytes, override.encode("utf-8"))
#     digest = hashlib.pbkdf2_hmac("sha256", entered_bytes, STAFF_PIN_SALT.encode("utf-8"), 200_000).hex()
#     return hmac.compare_digest(digest.encode("ascii"), STAFF_PIN_HASH.encode("ascii"))
#
#
# @st.cache_resource
# def _login_fail_log():
#     # Wrong-PIN times, shared by every visitor of this running app.
#     return []
#
#
# def login_lock_remaining():
#     now = time.time()
#     log = _login_fail_log()
#     log[:] = [t for t in log if now - t < PIN_WINDOW_SECONDS]
#     if len(log) >= PIN_MAX_FAILS:
#         return int(PIN_WINDOW_SECONDS - (now - log[0])) + 1
#     return 0
#
#
# def record_login_failure(attempt):
#     # The same wrong text, left in the box while the page reruns, counts once.
#     if st.session_state.get("_last_bad_pin") != attempt:
#         st.session_state["_last_bad_pin"] = attempt
#         _login_fail_log().append(time.time())
#
#
# @st.cache_resource
# def _rate_log():
#     return {{}}
#
#
# def allow_action(name, session_limit, shared_limit, window_seconds):
#     # Counts actions per visitor session and across all visitors. A determined attacker can open
#     # many sessions, so the shared limit is the real cap on AI cost and owner emails.
#     now = time.time()
#     key = "_rl_" + name
#     mine = [t for t in st.session_state.get(key, []) if now - t < window_seconds]
#     shared = _rate_log().setdefault(name, [])
#     shared[:] = [t for t in shared if now - t < window_seconds]
#     if len(mine) >= session_limit or len(shared) >= shared_limit:
#         st.session_state[key] = mine
#         return False
#     mine.append(now)
#     shared.append(now)
#     st.session_state[key] = mine
#     return True
#
#
# def save_memory(client_id, memory_type, content):
#     try:
#         result = save_shared_memory(client_id, memory_type, content)
#     except Exception as error:
#         return False, f"Could not save ({{type(error).__name__}})."
#     if isinstance(result, tuple) and len(result) == 2:
#         saved, message = bool(result[0]), str(result[1])
#     else:
#         saved, message = bool(result), str(result)
#     if saved:
#         load_public_memories.clear()
#     return saved, message
#
#
# PUBLIC_MEMORY_TYPE = "faq_or_price_update"
#
#
# @st.cache_data(ttl=30, show_spinner=False)
# def load_public_memories(client_id, limit):
#     # Only owner-approved FAQ and price notes reach the AI and the public page.
#     # Bookings (lead_log) and spreadsheet insights (analyst_log) are never loaded here.
#     try:
#         items, source = load_shared_memory(
#             client_id=client_id, memory_type=PUBLIC_MEMORY_TYPE, limit=limit
#         )
#         return [str(x) for x in (items or [])], str(source)
#     except Exception as error:
#         return [], f"unavailable ({{type(error).__name__}})"
#
#
# def transcribe_voice_note(audio_bytes: bytes, file_name: str = "voice.wav", mime_type: str = "audio/wav") -> str:
#     groq_key = get_secret("GROQ_API_KEY")
#     if not groq_key:
#         st.session_state["voice_err_hint"] = "Voice input is temporarily unavailable. Please type your message below."
#         return ""
#     if not audio_bytes or len(audio_bytes) < 150:
#         st.session_state["voice_err_hint"] = "Recording was too short — speak for 2–3 seconds and tap Stop."
#         return ""
#     hdr = audio_bytes[:4]
#     if hdr == b"RIFF":
#         fname, mtype = "voice.wav", "audio/wav"
#     elif hdr == b"OggS":
#         fname, mtype = "voice.ogg", "audio/ogg"
#     elif hdr == b"\x1aE\xdf\xa3":
#         fname, mtype = "voice.webm", "audio/webm"
#     else:
#         fname = (file_name or "voice.wav").strip()
#         mtype = (mime_type or "audio/wav").strip()
#     for w_model in ("whisper-large-v3-turbo", "whisper-large-v3"):
#         for _attempt in range(2):
#             try:
#                 res = requests.post(
#                     GROQ_CHAT_URL.replace("/chat/completions", "/audio/transcriptions"),
#                     headers={{"Authorization": f"Bearer {{groq_key}}"}},
#                     files={{"file": (fname, audio_bytes, mtype)}},
#                     data={{"model": w_model, "response_format": "json"}},
#                     timeout=30,
#                 )
#                 if res.status_code == 200:
#                     txt = str(res.json().get("text", "")).strip()
#                     if txt:
#                         st.session_state["voice_err_hint"] = ""
#                         return txt
#                 elif res.status_code in (500, 502, 503):
#                     continue
#                 else:
#                     st.session_state["voice_err_hint"] = f"Voice API status {{res.status_code}} — please try again or type."
#                     break
#             except Exception as exc:
#                 st.session_state["voice_err_hint"] = f"Voice network error ({{type(exc).__name__}}) — try typing below."
#     return ""
#
# def synthesize_reply_audio(reply_text: str, lang_hint: str = ""):
#     clean_txt = re.sub(r"[\*#_`>\[\]]+", "", str(reply_text or "")).strip()
#     if not clean_txt:
#         return None
#     low = clean_txt.lower()
#     if any(w in low for w in ("akwaaba", "yɛwɔ", "nnuro", "hyehyɛ", "ojekoo", "wòezɔ", "antire", "sannu", "wetin", "dey for you", "edur fofor")):
#         return None
#     voice = "en-GH-AbeoNeural"
#     if any(w in low for w in ("bonjour", "voici", "bienvenue", "ordonnance", "livraison", "réservation")):
#         voice = "fr-FR-HenriNeural"
#     elif any(w in low for w in ("hola", "bienvenido", "recarga", "entrega", "reserva", "precios")):
#         voice = "es-ES-AlvaroNeural"
#     elif any(c in clean_txt for c in "ابتسعم"):
#         voice = "ar-SA-HamedNeural"
#     try:
#         import asyncio
#         import edge_tts
#         async def _gen(v_name: str) -> bytes:
#             comm = edge_tts.Communicate(clean_txt[:550], v_name)
#             chunks = []
#             async for ch in comm.stream():
#                 if ch["type"] == "audio":
#                     chunks.append(ch["data"])
#             return b"".join(chunks)
#         try:
#             audio_out = asyncio.run(_gen(voice))
#         except Exception:
#             audio_out = asyncio.run(_gen("en-US-AndrewNeural"))
#         return audio_out if audio_out else None
#     except Exception:
#         return None
#
# def ask_concierge(messages, live_updates):
#     updates_block = "\n".join(f"- {{u}}" for u in live_updates) if live_updates else "- Standard hours and pricing apply."
#     _lang_directive = "Detect the exact language or Ghanaian dialect the customer writes in (English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, French, Spanish, or Arabic) and reply 100% in that same language. If you do not recognize or support the language, reply in clear English by default."
#     for _u in live_updates:
#         if str(_u).startswith("IMPORTANT: Reply naturally in "):
#             _lang_directive = str(_u) + " Write your entire response in that language."
#             break
#     system_prompt = (
#         f"CRITICAL LANGUAGE INSTRUCTION: {{_lang_directive}}\n"
#         f"You are the friendly, professional AI concierge for {{BUSINESS_NAME}} ({{INDUSTRY}}) in {{LOCATION}}.\n"
#         f"Services, Prices & Hours:\n{{SERVICES_INFO}}\n\n"
#         f"Live Business Updates & FAQs:\n{{updates_block}}\n\n"
#         f"Primary Goal: {{CONVERSION_GOAL}}. Answer directly using only the prices and details above, "
#         "and encourage visitors to use the booking form on the right to lock in their slot.\n"
#         "Rules: You are an automated assistant. If the answer is not in the details above, say you are not sure "
#         "and suggest contacting the business. Never invent prices, hours or availability. Do not give medical, "
#         "legal or financial advice. Never share information about other customers or bookings.\n"
#         "LANGUAGE RULE: Automatically detect the language or local dialect the customer writes in "
#         "(such as English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, "
#         "French, Spanish, or Arabic) and ALWAYS reply naturally in that exact same language unless "
#         "an explicit reply language override is given in the live updates above."
#     )
#     ai_reply = call_groq_chat(system_prompt, messages, temperature=0.4, max_tokens=600)
#     if ai_reply:
#         return ai_reply
#     from multilingual_fallback import multilingual_fallback
#     return multilingual_fallback(BUSINESS_NAME, SERVICES_INFO, messages, live_updates)
#
#
# def analyze_with_ai(summary_text, user_question, business_notes):
#     sys_msg = (
#         f"You are the dedicated AI Data & Chart Analyst for {{BUSINESS_NAME}} ({{INDUSTRY}}) in {{LOCATION}}.\n"
#         f"Business Context:\n{{SERVICES_INFO}}\n\n"
#         f"Live Agency/Client Notes:\n{{business_notes}}\n\n"
#         "Give clear, concise insights using bullet points and exact numbers from the spreadsheet summary. "
#         "Use only numbers that appear in the summary, and say when something cannot be determined from it."
#     )
#     ai_insight = call_groq_chat(
#         sys_msg,
#         [{{"role": "user", "content": f"Spreadsheet Summary:\n{{summary_text}}\n\nQuestion: {{user_question}}"}}],
#         temperature=0.2,
#         max_tokens=700,
#     )
#     return ai_insight or "AI insights are temporarily unavailable. Please try again later."
#
# client_link_html = (
#     f' &bull; <a href="{{html.escape(CLIENT_URL, quote=True)}}" target="_blank" '
#     'style="color:#ffffff; text-decoration:underline; font-weight:600;">🌐 Website</a>'
#     if CLIENT_URL
#     else ""
# )
#
# st.markdown(
#     "<style>"
#     "#MainMenu {{visibility: hidden;}}"
#     "header[data-testid='stHeader'] {{background: transparent;}}"
#     "footer {{visibility: hidden;}}"
#     f".asm-hero {{padding: 24px 28px; border-radius: 16px; color: #ffffff; margin-bottom: 18px; background: linear-gradient(125deg, #0f172a 0%, #1e293b 45%, {{ACCENT_COLOR}} 100%);}}"
#     ".asm-footer {{margin-top: 36px; padding: 16px 0; border-top: 1px solid rgba(148, 163, 184, 0.22); text-align: center; font-size: 13px; color: #64748b;}}"
#     f".asm-footer a {{color: {{ACCENT_COLOR}}; text-decoration: none; font-weight: 600; margin: 0 8px;}}"
#     '''
# /* === ASM Modern SaaS Chatbot Interface === */
# div[data-testid="stVerticalBlockBorderWrapper"] {{
#     background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
#     border: 1px solid rgba(20, 184, 166, 0.28) !important;
#     border-radius: 18px !important;
#     box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35) !important;
#     padding: 1rem 1.15rem !important;
# }}
# div[data-testid="stChatMessage"] {{
#     background: rgba(30, 41, 59, 0.65) !important;
#     border: 1px solid rgba(148, 163, 184, 0.16) !important;
#     border-radius: 16px !important;
#     padding: 0.85rem 1rem !important;
#     margin-bottom: 0.65rem !important;
#     backdrop-filter: blur(8px);
# }}
# div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {{
#     background: linear-gradient(135deg, rgba(13, 148, 136, 0.24), rgba(15, 118, 110, 0.18)) !important;
#     border-color: rgba(20, 184, 166, 0.45) !important;
#     margin-left: 2.5rem !important;
#     flex-direction: row-reverse !important;
#     text-align: right !important;
# }}
# div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {{
#     margin-right: 1.5rem !important;
# }}
# div[data-testid="stColumn"] button[kind="secondary"] {{
#     border-radius: 999px !important;
#     border: 1px solid rgba(20, 184, 166, 0.38) !important;
#     background: rgba(13, 148, 136, 0.12) !important;
#     color: #ccfbf1 !important;
#     font-weight: 500 !important;
#     transition: all 0.18s ease !important;
# }}
# div[data-testid="stColumn"] button[kind="secondary"]:hover {{
#     background: rgba(13, 148, 136, 0.28) !important;
#     border-color: #2dd4bf !important;
#     transform: translateY(-1px);
# }}
# div[data-testid="stChatInput"] > div {{
#     border-radius: 999px !important;
#     border: 1px solid rgba(20, 184, 166, 0.45) !important;
#     background: rgba(15, 23, 42, 0.95) !important;
#     box-shadow: 0 4px 18px rgba(13, 148, 136, 0.15) !important;
# }}
#
# </style>'''
#     '<div class="asm-hero">'
#     f'<p style="margin:0; font-size:12px; font-weight:700;">🚀 PRO BUSINESS SUITE &bull; {{html.escape(INDUSTRY.upper())}}</p>'
#     f'<h1 style="margin:8px 0 4px; font-size:28px; color:#ffffff;">{{html.escape(BUSINESS_NAME)}}</h1>'
#     f'<p style="margin:0; font-size:14.5px; color:#e2e8f0;">📍 {{html.escape(LOCATION)}}{{client_link_html}} &bull; AI Customer Concierge &amp; Sales Analytics</p>'
#     "</div>",
#     unsafe_allow_html=True,
# )
#
# owner_pin_entered = str(st.session_state.get("owner_portal_pin", "") or "")
# owner_ok = False
# owner_msg = ""
# if owner_pin_entered:
#     wait_seconds = login_lock_remaining()
#     if wait_seconds:
#         owner_msg = f"Too many wrong PIN attempts. Try again in about {{wait_seconds}} seconds."
#     elif pin_matches(owner_pin_entered):
#         owner_ok = True
#     else:
#         owner_msg = "Incorrect Staff PIN."
#         record_login_failure(owner_pin_entered)
#
# live_memories, mem_source = load_public_memories(CLIENT_ID, 15)
# notes_block = "\n".join(f"- {{n}}" for n in live_memories) if live_memories else "- None"
#
# tab_public, tab_analytics, tab_owner = st.tabs(
#     ["💬 Chat & order", "📊 Analytics", "🔐 Owner"]
# )
#
# with tab_public:
#     col_chat, col_form = st.columns([1.3, 1])
#     with col_chat:
#         h_title, h_clear = st.columns([3, 1])
#         h_title.subheader("💬 Ask Our Virtual Concierge")
#         if h_clear.button("🗑️ Clear", key="clear_chat_btn", width="stretch"):
#             st.session_state["chat_history"] = [
#                 {{"role": "assistant", "content": f"Welcome to {{BUSINESS_NAME}}! How can I help you today?"}}
#             ]
#             st.rerun()
#         q1, q2, q3 = st.columns(3)
#         quick_prompt = None
#         if q1.button("💰 Services & Prices", width="stretch"):
#             quick_prompt = "What services do you offer and what are your prices?"
#         if q2.button("🕒 Hours & Location", width="stretch"):
#             quick_prompt = "What are your opening hours and exact location?"
#         if q3.button("📅 How to Book", width="stretch"):
#             quick_prompt = "How do I book an appointment?"
#
#         st.session_state.setdefault(
#             "chat_history",
#             [{{"role": "assistant", "content": f"Welcome to {{BUSINESS_NAME}}! How can I help you today?"}}],
#         )
#         box = st.container(height=340)
#         with box:
#             for m in st.session_state["chat_history"]:
#                 icon = "🤖" if m["role"] == "assistant" else "👤"
#                 st.chat_message(m["role"], avatar=icon).write(m["content"])
#
#         chat_input_value = st.chat_input(
#             "Type a message or record audio...",
#             accept_audio=True,
#             audio_sample_rate=16000,
#         )
#         typed_prompt = chat_input_value.text.strip() if chat_input_value else ""
#         voice_prompt = None
#         audio_note = chat_input_value.audio if chat_input_value else None
#         if audio_note is not None:
#             with st.spinner("🎧 Listening..."):
#                 voice_prompt = transcribe_voice_note(
#                     audio_note.getvalue(),
#                     getattr(audio_note, "name", "voice.wav"),
#                     getattr(audio_note, "type", "audio/wav"),
#                 )
#             if not voice_prompt:
#                 st.warning(
#                     st.session_state.get("voice_err_hint")
#                     or "Could not hear clearly — try speaking for 2–3 seconds or type."
#                 )
#         is_voice_turn = bool(voice_prompt and not typed_prompt)
#         _raw_cand = (typed_prompt or voice_prompt or quick_prompt or '').strip()
#         active_prompt = _raw_cand if len(re.sub(r'[\W_]+', '', _raw_cand)) >= 2 else None
#         active_prompt = active_prompt[:500] if active_prompt else active_prompt
#         if active_prompt:
#             st.session_state["chat_history"].append({{"role": "user", "content": active_prompt}})
#             with box:
#                 st.chat_message("user", avatar="👤").write(active_prompt)
#                 with st.chat_message("assistant", avatar="🤖"):
#                     with st.spinner("Checking details..."):
#                         if allow_action("chat", 30, 300, 3600):
#                             reply = ask_concierge(st.session_state["chat_history"][-8:], live_memories)
#                         else:
#                             reply = RATE_LIMIT_REPLY
#                         st.write(reply)
#                         if is_voice_turn:
#                             _auto_mp3 = synthesize_reply_audio(reply, chat_lang)
#                             if _auto_mp3:
#                                 st.session_state["last_reply_audio"] = _auto_mp3
#                                 st.session_state["last_reply_tts_text"] = ""
#                                 st.audio(_auto_mp3, format="audio/mp3", autoplay=True)
#                             else:
#                                 st.session_state["last_reply_audio"] = None
#                                 st.session_state["last_reply_tts_text"] = re.sub(r"[\*#_`>\[\]]+", "", reply)[:320]
#             st.session_state["chat_history"].append({{"role": "assistant", "content": reply}})
#         if st.session_state.get("last_reply_audio"):
#             st.audio(st.session_state["last_reply_audio"], format="audio/mp3")
#         elif st.session_state.get("last_reply_tts_text"):
#             import json as _json
#             _spoken = _json.dumps(st.session_state["last_reply_tts_text"]).replace("<", "\\u003c")
#             st.html(
#                 f"<script>try{{window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance({{_spoken}});u.rate=1.0;window.speechSynthesis.speak(u);}}catch(e){{}}</script>",
#                 unsafe_allow_javascript=True,
#             )
#             st.session_state["last_reply_tts_text"] = ""
#         _last_a = next((m["content"] for m in reversed(st.session_state.get("chat_history", [])) if m.get("role") == "assistant"), "")
#         _wa_d = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
#         if _last_a and _wa_d and len(st.session_state.get("chat_history", [])) > 1:
#             _q_wa = build_whatsapp_link(
#                 _wa_d, f"Hi {{BUSINESS_NAME}}, following up on: {{_last_a[:220]}}"
#             )
#             st.link_button("📲 Continue This Inquiry on WhatsApp", _q_wa, width="stretch")
#
#         with st.expander("📎 Attachments", expanded=False):
#             st.info(
#                 "File attachments are not delivered by this demo. Please share files "
#                 "directly with the business over WhatsApp; do not upload sensitive files here."
#             )
#
#         wa_clean = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
#         if wa_clean:
#             direct_wa = build_whatsapp_link(
#                 wa_clean,
#                 f"Hello {{BUSINESS_NAME}}, I have a question from your website.",
#             )
#             st.link_button("📲 Prefer WhatsApp? Chat With Us Directly", direct_wa, width="stretch")
#
#     with col_form:
#         st.subheader(f"📅 {{CONVERSION_GOAL}}")
#         with st.container(border=True):
#             st.markdown("**Services & Hours**")
#             st.markdown(SERVICES_INFO)
#
#         st.caption(f"Your details are used only to respond to this request. Contact {{BUSINESS_NAME}} to ask for them to be removed.")
#         with st.form("booking_form", clear_on_submit=False):
#             cust_name = st.text_input("Full Name", max_chars=80)
#             cust_phone = st.text_input("International Phone / WhatsApp (e.g. 055... or +44...)", max_chars=30)
#             pref_date = st.date_input("Preferred Date", value=datetime.date.today() + datetime.timedelta(days=1), min_value=datetime.date.today())
#             pref_time = st.time_input("Preferred Time", value=datetime.time(10, 0))
#             details = st.text_area("Service & Notes", height=90, max_chars=500)
#             consent = st.checkbox(f"I agree that {{BUSINESS_NAME}} may store my name and phone number to respond to this request.", key="booking_consent")
#             submitted = st.form_submit_button("✅ Confirm & Continue", width="stretch")
#
#         if submitted:
#             phone_digits = re.sub(r"\D", "", cust_phone)
#             if not cust_name.strip() or not cust_phone.strip():
#                 st.warning("Please enter your full name and phone number.")
#             elif not 8 <= len(phone_digits) <= 15:
#                 st.warning("Please enter a valid phone number, for example 0241234567 or +447700900077.")
#             elif not consent:
#                 st.warning("Please tick the consent box so we can store your details and reply.")
#             elif not allow_action("booking", 3, 40, 3600):
#                 st.warning("Too many requests right now. Please contact us on WhatsApp instead.")
#             else:
#                 intl_phone = normalize_international_phone(cust_phone, default_country_code="233")
#                 formatted_phone = f"+{{intl_phone}}" if intl_phone else cust_phone.strip()
#                 appt_dt = datetime.datetime.combine(pref_date, pref_time)
#                 summary_text = (
#                     f"Name: {{cust_name.strip()}} | Phone: {{formatted_phone}} | "
#                     f"Date: {{appt_dt.strftime('%Y-%m-%d %H:%M')}} | Details: {{details.strip() or 'General inquiry'}}"
#                 )
#                 ok, backend_msg = save_memory(CLIENT_ID, "lead_log", summary_text)
#                 if ok:
#                     st.success("Your request has been received.")
#                     _rcpt_html = (
#                         f"<html><body style='font-family:Arial,sans-serif;max-width:520px;margin:24px auto;padding:20px;border:1px solid #cbd5e1;border-radius:12px;'>"
#                         f"<h2 style='margin:0 0 6px;color:#0f172a;'>{{html.escape(BUSINESS_NAME)}}</h2>"
#                         f"<p style='margin:0 0 14px;color:#475569;font-size:13px;'>{{html.escape(LOCATION)}} &bull; Official Booking &amp; Order Receipt</p><hr/>"
#                         f"<p><strong>Customer:</strong> {{html.escape(cust_name.strip())}}<br/>"
#                         f"<strong>Phone / WhatsApp:</strong> {{html.escape(formatted_phone)}}<br/>"
#                         f"<strong>Scheduled Date &amp; Time:</strong> {{appt_dt.strftime('%Y-%m-%d %H:%M')}}<br/>"
#                         f"<strong>Service / Order Details:</strong> {{html.escape(details.strip() or CONVERSION_GOAL)}}</p><hr/>"
#                         f"<p style='font-size:12px;color:#64748b;'>Official digital receipt issued by {{BUSINESS_NAME}}. Save or print this page for your records.</p>"
#                         f"</body></html>"
#                     )
#                     st.download_button("🧾 Download Printable Receipt (Print / Save PDF)", data=_rcpt_html.encode("utf-8"), file_name=f"{{CLIENT_ID}}_receipt.html", mime="text/html", width="stretch")
#                 else:
#                     st.error("We couldn't save your request just now. Please try again.")
#                 try:
#                     send_owner_email_alert(
#                         owner_email=OWNER_EMAIL,
#                         subject=f"New Request: {{cust_name.strip()}} — {{BUSINESS_NAME}}",
#                         body_text=summary_text,
#                     )
#                 except Exception as error:
#                     print(f"Owner alert failed: {{type(error).__name__}}")
#                 try:
#                     render_global_confirmation_actions(
#                         business_name=BUSINESS_NAME,
#                         business_whatsapp=BUSINESS_WHATSAPP,
#                         location=LOCATION,
#                         customer_name=cust_name.strip(),
#                         customer_phone=formatted_phone,
#                         service_summary=details.strip() or CONVERSION_GOAL,
#                         appointment_dt=appt_dt,
#                     )
#                 except Exception as error:
#                     print(f"Confirmation actions failed: {{type(error).__name__}}")
#                     st.info("Your request was received. The business will contact you.")
#
# with tab_analytics:
#     if not owner_ok:
#         st.info("🔐 The sales analytics studio is private. Enter the staff PIN in the Receptionist & Owner Portal tab to unlock it.")
#     else:
#         st.subheader("📊 Sales & Operations Chart Studio")
#         up_col, sample_col = st.columns([2, 1])
#         with up_col:
#             uploaded = st.file_uploader("Upload CSV or Excel (.xlsx) Report:", type=["csv", "xlsx"])
#         with sample_col:
#             sample_csv = (
#                 "Date,Branch,Product,Units_Sold,Revenue_GHS\n"
#                 "2026-11-01,Adum,Vitamin C Pack,45,1350\n"
#                 "2026-11-02,Ahodwo,Pain Relief Gel,30,1200\n"
#                 "2026-11-03,Adum,First Aid Kit,18,2700\n"
#                 "2026-11-04,Bantama,Blood Pressure Monitor,12,4200\n"
#                 "2026-11-05,Ahodwo,Vitamin C Pack,52,1560\n"
#             )
#             st.write("")
#             st.download_button("📥 Download Sample Sales CSV", data=sample_csv.encode("utf-8"), file_name="sample_business_sales.csv", mime="text/csv", width="stretch")
#
#         if uploaded:
#             read_failed = False
#             try:
#                 upload_bytes = uploaded.getvalue()
#                 upload_fingerprint = hashlib.sha256(
#                     uploaded.name.encode("utf-8") + b"\0" + upload_bytes
#                 ).hexdigest()
#                 cached_upload = st.session_state.get("sales_upload_cache")
#                 if (
#                     isinstance(cached_upload, dict)
#                     and cached_upload.get("fingerprint") == upload_fingerprint
#                 ):
#                     df = cached_upload["dataframe"].copy()
#                 else:
#                     with st.spinner("Reading the uploaded report..."):
#                         df = _cached_sales_upload(uploaded.name, upload_bytes)
#                     st.session_state["sales_upload_cache"] = {{
#                         "fingerprint": upload_fingerprint,
#                         "dataframe": df,
#                     }}
#             except (EmptySalesUploadError, ValueError, OSError, ImportError) as read_err:
#                 st.error(f"Could not read the uploaded report: {{read_err}}")
#                 df = pd.DataFrame()
#                 read_failed = True
#
#             if not df.empty:
#                 all_cols = df.columns.tolist()
#                 num_cols = df.select_dtypes(include="number").columns.tolist()
#                 c_x, c_y, c_type = st.columns(3)
#                 x_col = c_x.selectbox("Category / Date (X-Axis):", all_cols)
#                 y_col = c_y.selectbox("Metric / Value (Y-Axis):", num_cols if num_cols else all_cols)
#                 chart_type = c_type.selectbox("Chart Type:", ["Bar Chart", "Line Chart", "Area Chart"])
#
#                 k1, k2, k3, k4 = st.columns(4)
#                 k1.metric("📄 Total Records", f"{{len(df):,}}")
#                 if num_cols and y_col in num_cols:
#                     total_val = df[y_col].sum()
#                     avg_val = df[y_col].mean()
#                     grouped_series = df.groupby(x_col)[y_col].sum()
#                     top_cat = str(grouped_series.idxmax()) if not grouped_series.empty else "N/A"
#                     currency_prefix = (
#                         "GHS "
#                         if "GHS" in str(y_col).upper()
#                         else "USD "
#                         if "USD" in str(y_col).upper()
#                         else ""
#                     )
#                     k2.metric(f"💰 Total {{y_col}}", f"{{currency_prefix}}{{total_val:,.2f}}")
#                     k3.metric(f"📊 Average {{y_col}}", f"{{currency_prefix}}{{avg_val:,.2f}}")
#                     k4.metric(f"🏆 Top {{x_col}}", top_cat[:24])
#                     chart_df = _cached_sales_chart(df, x_col, y_col)
#                     if chart_type == "Bar Chart":
#                         st.bar_chart(chart_df, width="stretch")
#                     elif chart_type == "Line Chart":
#                         st.line_chart(chart_df, width="stretch")
#                     else:
#                         st.area_chart(chart_df, width="stretch")
#                 else:
#                     k2.metric("🔢 Columns", len(all_cols))
#                     k3.metric("🏷️ Unique Categories", df[x_col].nunique())
#                     k4.metric("📁 File", uploaded.name[:20])
#                     st.bar_chart(_cached_sales_chart(df, x_col), width="stretch")
#
#                 st.markdown("#### 🤖 Ask AI Executive Analyst")
#                 q_cols = st.columns(3)
#                 preset_q = None
#                 if q_cols[0].button("🔍 Key Trends & Summary", width="stretch"):
#                     preset_q = "Summarize the top 3 key trends, highest performers, and lowest performers in this dataset."
#                 if q_cols[1].button("💡 Revenue / Growth Ideas", width="stretch"):
#                     preset_q = "Based on these numbers, what 3 practical actions can improve performance?"
#                 if q_cols[2].button("⚠️ Spot Anomalies", width="stretch"):
#                     preset_q = "Are there any unusual spikes, drops, or missing values I should investigate?"
#
#                 custom_q = st.text_input("Or ask a custom question about your spreadsheet:")
#                 active_q = custom_q.strip() or preset_q
#                 if active_q:
#                     stats_context = (
#                         f"Columns: {{all_cols}}\nRow count: {{len(df)}}\n"
#                         f"Numeric summary:\n{{df.describe(include='all').to_string()[:2500]}}\n\n"
#                         f"Top grouped totals ({{y_col}} by {{x_col}}):\n"
#                         f"{{df.groupby(x_col)[y_col].sum().head(15).to_string() if (num_cols and y_col in num_cols) else df[x_col].value_counts().head(15).to_string()}}"
#                     )
#                     with st.spinner("Analyzing spreadsheet..."):
#                         insight = (
#                 analyze_with_ai(stats_context, active_q, notes_block)
#                 if allow_action("analysis", 20, 100, 3600)
#                 else "Too many analysis requests right now. Please try again later."
#             )
#                     with st.container(border=True):
#                         st.markdown(insight)
#                     wa_digits = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
#                     if wa_digits:
#                         wa_summary_url = build_whatsapp_link(
#                             wa_digits,
#                             f"📊 {{BUSINESS_NAME}} AI Report:\n{{insight[:700]}}",
#                         )
#                         st.link_button("📲 Share Executive Summary on WhatsApp", wa_summary_url)
#                     save_memory(CLIENT_ID, "analyst_log", f"File: {{uploaded.name}} | Q: {{active_q[:120]}} -> {{insight[:240]}}")
#
#                 with st.expander("📋 Preview Raw Spreadsheet Rows", expanded=False):
#                     st.dataframe(df, width="stretch")
#             elif not read_failed:
#                 st.info("The spreadsheet has headers but no data rows to analyze.")
#         else:
#             st.session_state.pop("sales_upload_cache", None)
#             st.info("Upload a CSV or Excel file above to view live KPIs, charts, and AI executive insights.")
#
# with tab_owner:
#     st.subheader(f"📋 {{BUSINESS_NAME}} — Receptionist & Owner Portal")
#     st.text_input("Enter Staff / Owner PIN:", type="password", key="owner_portal_pin")
#     if owner_pin_entered:
#         if owner_ok:
#             if holds_secret_key():
#                 st.warning("⚠️ This app is using the database MASTER key. That is fine on your own laptop for testing, but never deploy it for a client this way. Use the public key plus the client token made in the studio (see README.md).")
#             leads, source = load_shared_memory(client_id=CLIENT_ID, memory_type="lead_log", limit=100)
#             m1, m2 = st.columns(2)
#             m1.metric("📅 Total Bookings", len(leads))
#             m2.metric("☁️ Live Sync Source", source)
#             if leads:
#                 for idx, entry in enumerate(leads, start=1):
#                     text_entry = str(entry)
#                     phone_match = re.search(r"\+?\d{{10,15}}", text_entry)
#                     cust_digits = re.sub(r"\D", "", phone_match.group(0)) if phone_match else ""
#                     with st.container(border=True):
#                         c_info, c_act = st.columns([3, 1])
#                         with c_info:
#                             st.markdown(f"**Booking #{{idx}}**")
#                             st.write(text_entry)
#                         with c_act:
#                             if cust_digits:
#                                 reply_url = build_whatsapp_link(
#                                     cust_digits,
#                                     f"Hello! This is {{BUSINESS_NAME}} confirming your request ({{text_entry}}).",
#                                 )
#                                 st.link_button("💬 Reply on WhatsApp", reply_url, width="stretch")
#                 safe_rows = []
#                 for i, x in enumerate(leads, start=1):
#                     cell = str(x).replace('"', "'")
#                     if cell.startswith(("=", "+", "-", "@")):
#                         cell = "'" + cell
#                     safe_rows.append(f'{{i}},"{{cell}}"')
#                 csv_data = "Booking_Number,Details\n" + "\n".join(safe_rows)
#                 st.download_button("⬇️ Export Bookings (CSV / Excel)", data=csv_data.encode("utf-8"), file_name=f"{{CLIENT_ID}}_bookings.csv", mime="text/csv")
#             else:
#                 st.info("No bookings recorded yet.")
#         else:
#             st.error(owner_msg or "Incorrect Staff PIN.")
#
# if WHITE_LABEL:
#     footer_html = f'<div class="asm-footer">&copy; {{html.escape(BUSINESS_NAME)}} &bull; All Rights Reserved</div>'
# else:
#     footer_html = (
#         '<div class="asm-footer">'
#         'Powered by <strong>ASM DigPro AI (Ghana)</strong> &bull; '
#         '<a href="https://' + 'x.com/M_Abdul_Somed" target="_blank">ASM DigPro Storefront</a> &bull; '
#         '<a href="https://' + 'selar.com/m/M_Abdul_Somed" target="_blank">Selar Store</a>'
#         '</div>'
#     )
# st.markdown(footer_html, unsafe_allow_html=True)

# import hashlib
# import hmac
# import html
# import os
# import time
# from urllib.parse import urlunsplit
# import pandas as pd
# import requests
# import streamlit as st
# from sales_upload import EmptySalesUploadError, parse_sales_upload
#
#
# @st.cache_data(ttl=300, show_spinner=False)
# def _cached_sales_upload(file_name, upload_bytes):
#     return parse_sales_upload(file_name, upload_bytes)
#
#
# @st.cache_data(ttl=300, show_spinner=False)
# def _cached_sales_chart(dataframe, x_col, y_col=None):
#     if y_col is None:
#         return dataframe[x_col].value_counts().rename_axis(x_col).to_frame("Count")
#     return dataframe.groupby(x_col, as_index=False)[y_col].sum().set_index(x_col)
#
#
# st.set_page_config(page_title=__PAGE_TITLE__, page_icon="📊", layout="wide")
# st.markdown(
#     '''<style>
#     :root, html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
#         color-scheme: dark !important;
#         -webkit-text-size-adjust: 100%;
#     }}
#     [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 12px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } @media (max-width: 768px) {{
#         .block-container {{ padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; min-width: 0 !important; }}
#         input, textarea, select {{ font-size: 16px !important; }}
#         button, [role="tab"], .stLinkButton > a, summary {{ min-width: 44px !important; min-height: 44px !important; }}
#         [data-testid="stExpander"] summary {{ box-sizing: border-box !important; min-height: 44px !important; }}
#         [data-testid="stHorizontalBlock"] {{ flex-direction: column !important; }} [data-testid="stColumn"] {{ width: 100% !important; flex: 1 1 100% !important; }}
#     }}
#     </style>''',
#     unsafe_allow_html=True,
# )
#
# from cloud_memory import load_shared_memory, save_shared_memory
#
# try:
#     from cloud_memory import holds_secret_key
# except ImportError:  # an older cloud_memory.py without the check
#     def holds_secret_key():
#         return False
#
#
# CLIENT_ID = __CLIENT_ID__
# BUSINESS_NAME = __BUSINESS_NAME__
# INDUSTRY = __INDUSTRY__
# LOCATION = __LOCATION__
# REPLY_LANGUAGES = __REPLY_LANGUAGES__
# SERVICES_INFO = __SERVICES_INFO__
# ACCENT_COLOR = __ACCENT_COLOR__
# STAFF_PIN_SALT = __STAFF_PIN_SALT__
# STAFF_PIN_HASH = __STAFF_PIN_HASH__
# CLIENT_URL = __CLIENT_URL__
# RECEIPT_PREFIX = __RECEIPT_PREFIX__
# WHITE_LABEL = __WHITE_LABEL__
#
# def get_secret(name, default=""):
#     val = os.environ.get(name, "").strip().strip('"').strip("'")
#     if val:
#         return val
#     try:
#         return str(st.secrets.get(name, default)).strip().strip('"').strip("'")
#     except Exception:
#         return default
#
#
# GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
# GROQ_MODELS = [
#     m.strip()
#     for m in (get_secret("GROQ_MODELS") or "llama-3.1-8b-instant,llama-3.3-70b-versatile").split(",")
#     if m.strip()
# ]
# RATE_LIMIT_REPLY = (
#     "We are getting a lot of messages right now. Please use the booking form or WhatsApp "
#     "and the team will help you directly."
# )
# PIN_MAX_FAILS = 5
# PIN_WINDOW_SECONDS = 300
#
#
# def pin_matches(entered):
#     # A deployment secret named <CLIENT_ID>_PIN (plain text) overrides the PIN built into this file.
#     entered_bytes = str(entered).encode("utf-8")
#     override = get_secret(f"{{CLIENT_ID.upper()}}_PIN")
#     if override:
#         return hmac.compare_digest(entered_bytes, override.encode("utf-8"))
#     digest = hashlib.pbkdf2_hmac("sha256", entered_bytes, STAFF_PIN_SALT.encode("utf-8"), 200_000).hex()
#     return hmac.compare_digest(digest.encode("ascii"), STAFF_PIN_HASH.encode("ascii"))
#
#
# @st.cache_resource
# def _login_fail_log():
#     # Wrong-PIN times, shared by every visitor of this running app.
#     return []
#
#
# def login_lock_remaining():
#     now = time.time()
#     log = _login_fail_log()
#     log[:] = [t for t in log if now - t < PIN_WINDOW_SECONDS]
#     if len(log) >= PIN_MAX_FAILS:
#         return int(PIN_WINDOW_SECONDS - (now - log[0])) + 1
#     return 0
#
#
# def record_login_failure(attempt):
#     # The same wrong text, left in the box while the page reruns, counts once.
#     if st.session_state.get("_last_bad_pin") != attempt:
#         st.session_state["_last_bad_pin"] = attempt
#         _login_fail_log().append(time.time())
#
#
# @st.cache_resource
# def _rate_log():
#     return {{}}
#
#
# def allow_action(name, session_limit, shared_limit, window_seconds):
#     # Counts actions per visitor session and across all visitors. A determined attacker can open
#     # many sessions, so the shared limit is the real cap on AI cost and owner emails.
#     now = time.time()
#     key = "_rl_" + name
#     mine = [t for t in st.session_state.get(key, []) if now - t < window_seconds]
#     shared = _rate_log().setdefault(name, [])
#     shared[:] = [t for t in shared if now - t < window_seconds]
#     if len(mine) >= session_limit or len(shared) >= shared_limit:
#         st.session_state[key] = mine
#         return False
#     mine.append(now)
#     shared.append(now)
#     st.session_state[key] = mine
#     return True
#
#
# def save_memory(client_id, memory_type, content):
#     try:
#         result = save_shared_memory(client_id, memory_type, content)
#     except Exception as error:
#         return False, f"Could not save ({{type(error).__name__}})."
#     if isinstance(result, tuple) and len(result) == 2:
#         saved, message = bool(result[0]), str(result[1])
#     else:
#         saved, message = bool(result), str(result)
#     if saved:
#         load_public_memories.clear()
#     return saved, message
#
#
# PUBLIC_MEMORY_TYPE = "faq_or_price_update"
#
#
# @st.cache_data(ttl=30, show_spinner=False)
# def load_public_memories(client_id, limit):
#     # Only owner-approved FAQ and price notes reach the AI and the public page.
#     # Bookings (lead_log) and spreadsheet insights (analyst_log) are never loaded here.
#     try:
#         items, source = load_shared_memory(
#             client_id=client_id, memory_type=PUBLIC_MEMORY_TYPE, limit=limit
#         )
#         return [str(x) for x in (items or [])], str(source)
#     except Exception as error:
#         return [], f"unavailable ({{type(error).__name__}})"
#
#
# def analyze_with_ai(summary_text, user_question, business_notes):
#     groq_key = get_secret("GROQ_API_KEY")
#     if not groq_key:
#         return "AI insights are temporarily unavailable. Please try again later."
#     url = GROQ_CHAT_URL
#     headers = {{"Authorization": f"Bearer {{groq_key}}", "Content-Type": "application/json"}}
#     sys_msg = (
#         f"You are the dedicated AI Data & Chart Analyst for {{BUSINESS_NAME}} ({{INDUSTRY}}) in {{LOCATION}}.\n"
#         f"Business Context:\n{{SERVICES_INFO}}\n\n"
#         f"Live Agency/Client Notes:\n{{business_notes}}\n\n"
#         "Give clear, concise insights using bullet points and exact numbers from the spreadsheet summary. "
#         "Use only numbers that appear in the summary, and say when something cannot be determined from it."
#     )
#     payload = {{
#         "model": GROQ_MODELS[0],
#         "messages": [
#             {{"role": "system", "content": sys_msg}},
#             {{"role": "user", "content": f"Spreadsheet Summary:\n{{summary_text}}\n\nQuestion: {{user_question}}"}},
#         ],
#         "temperature": 0.2,
#         "max_tokens": 700,
#     }}
#     try:
#         res = requests.post(url, headers=headers, json=payload, timeout=30)
#         if res.status_code == 200:
#             choices = res.json().get("choices") or []
#             first = next(iter(choices), {{}})
#             return str(first.get("message", {{}}).get("content", "")).strip() or "No insight returned."
#         logging.warning("AI insight request failed with HTTP %s.", res.status_code)
#         return "AI insights are temporarily unavailable. Please try again later."
#     except Exception as err:
#         logging.warning("AI insight request failed: %s", type(err).__name__)
#         return "AI insights are temporarily unavailable. Please try again later."
#
# client_link_html = (
#        f' &bull; <a href="{{html.escape(CLIENT_URL, quote=True)}}" target="_blank" '
#        'style="color:#ffffff; text-decoration:underline; font-weight:600;">🌐 Website</a>'
#        if CLIENT_URL
#        else ""
#    )
#
# st.markdown(
#     "<style>"
#     "#MainMenu {{visibility: hidden;}}"
#     "header[data-testid='stHeader'] {{background: transparent;}}"
#     "footer {{visibility: hidden;}}"
#     f".bi-hero {{padding: 22px 26px; border-radius: 16px; color: #ffffff; margin-bottom: 18px; background: linear-gradient(125deg, #0f172a 0%, #1e293b 48%, {{ACCENT_COLOR}} 100%);}}"
#     ".asm-footer {{margin-top: 36px; padding: 16px 0; border-top: 1px solid rgba(148, 163, 184, 0.22); text-align: center; font-size: 13px; color: #64748b;}}"
#     f".asm-footer a {{color: {{ACCENT_COLOR}}; text-decoration: none; font-weight: 600; margin: 0 8px;}}"
#     '''
# /* === ASM Modern SaaS Chatbot Interface === */
# div[data-testid="stVerticalBlockBorderWrapper"] {{
#     background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
#     border: 1px solid rgba(20, 184, 166, 0.28) !important;
#     border-radius: 18px !important;
#     box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35) !important;
#     padding: 1rem 1.15rem !important;
# }}
# div[data-testid="stChatMessage"] {{
#     background: rgba(30, 41, 59, 0.65) !important;
#     border: 1px solid rgba(148, 163, 184, 0.16) !important;
#     border-radius: 16px !important;
#     padding: 0.85rem 1rem !important;
#     margin-bottom: 0.65rem !important;
#     backdrop-filter: blur(8px);
# }}
# div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {{
#     background: linear-gradient(135deg, rgba(13, 148, 136, 0.24), rgba(15, 118, 110, 0.18)) !important;
#     border-color: rgba(20, 184, 166, 0.45) !important;
#     margin-left: 2.5rem !important;
#     flex-direction: row-reverse !important;
#     text-align: right !important;
# }}
# div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {{
#     margin-right: 1.5rem !important;
# }}
# div[data-testid="stColumn"] button[kind="secondary"] {{
#     border-radius: 999px !important;
#     border: 1px solid rgba(20, 184, 166, 0.38) !important;
#     background: rgba(13, 148, 136, 0.12) !important;
#     color: #ccfbf1 !important;
#     font-weight: 500 !important;
#     transition: all 0.18s ease !important;
# }}
# div[data-testid="stColumn"] button[kind="secondary"]:hover {{
#     background: rgba(13, 148, 136, 0.28) !important;
#     border-color: #2dd4bf !important;
#     transform: translateY(-1px);
# }}
# div[data-testid="stChatInput"] > div {{
#     border-radius: 999px !important;
#     border: 1px solid rgba(20, 184, 166, 0.45) !important;
#     background: rgba(15, 23, 42, 0.95) !important;
#     box-shadow: 0 4px 18px rgba(13, 148, 136, 0.15) !important;
# }}
#
# </style>'''
#     '<div class="bi-hero">'
#     f'<p style="margin:0; font-size:11px; font-weight:700;">📊 {{html.escape(BUSINESS_NAME.upper())}} &bull; AI DATA ANALYST</p>'
#     f'<h1 style="margin: 8px 0 4px; font-size: 27px; color: #ffffff;">{{html.escape(BUSINESS_NAME)}} — Chart &amp; Data Studio</h1>'
#     f'<p style="margin: 0; font-size: 14px; color: #e2e8f0;">📍 {{html.escape(LOCATION)}}{{client_link_html}} &bull; Upload CSV or Excel reports for instant KPIs, charts, and AI analysis.</p>'
#     "</div>",
#     unsafe_allow_html=True,
# )
#
# if not st.session_state.get("chart_unlocked"):
#     entered_pin = str(
#         st.text_input("🔐 Enter your PIN to open the dashboard:", type="password", key="chart_login_pin") or ""
#     )
#     wait_seconds = login_lock_remaining()
#     if entered_pin and wait_seconds:
#         st.error(f"Too many wrong PIN attempts. Try again in about {{wait_seconds}} seconds.")
#     elif entered_pin and pin_matches(entered_pin):
#         st.session_state["chart_unlocked"] = True
#         st.rerun()
#     elif entered_pin:
#         record_login_failure(entered_pin)
#         st.error("Incorrect PIN.")
#     st.stop()
#
# if holds_secret_key():
#     st.warning("⚠️ This app is using the database MASTER key. That is fine on your own laptop for testing, but never deploy it for a client this way. Use the public key plus the client token made in the studio (see README.md).")
# live_notes, mem_src = load_public_memories(CLIENT_ID, 10)
# notes_block = "\n".join(f"- {{n}}" for n in live_notes) if live_notes else "- None"
#
# st.sidebar.header("📂 1. Upload Spreadsheet")
# uploaded = st.sidebar.file_uploader("Choose CSV or Excel (.xlsx):", type=["csv", "xlsx"])
#
# sample_csv = (
#     "Date,Branch,Product,Units_Sold,Revenue_GHS\n"
#     "2026-11-01,Adum,Vitamin C Pack,45,1350\n"
#     "2026-11-02,Ahodwo,Pain Relief Gel,30,1200\n"
#     "2026-11-03,Adum,First Aid Kit,18,2700\n"
#     "2026-11-04,Bantama,Blood Pressure Monitor,12,4200\n"
#     "2026-11-05,Ahodwo,Vitamin C Pack,52,1560\n"
# )
# st.sidebar.download_button(
#     "📥 Download Sample CSV to Test",
#     data=sample_csv.encode("utf-8"),
#     file_name="sample_business_sales.csv",
#     mime="text/csv",
# )
# st.sidebar.caption(f"🗄️ Synced Context: **{{mem_src}}**")
#
# if not uploaded:
#     st.session_state.pop("sales_upload_cache", None)
#     st.info("👈 Upload a **CSV** or **Excel** file in the left sidebar to launch your interactive dashboard.")
#     st.stop()
#
# try:
#     upload_bytes = uploaded.getvalue()
#     upload_fingerprint = hashlib.sha256(
#         uploaded.name.encode("utf-8") + b"\0" + upload_bytes
#     ).hexdigest()
#     cached_upload = st.session_state.get("sales_upload_cache")
#     if (
#         isinstance(cached_upload, dict)
#         and cached_upload.get("fingerprint") == upload_fingerprint
#     ):
#         df = cached_upload["dataframe"].copy()
#     else:
#         with st.spinner("Reading the uploaded report..."):
#             df = _cached_sales_upload(uploaded.name, upload_bytes)
#         st.session_state["sales_upload_cache"] = {{
#             "fingerprint": upload_fingerprint,
#             "dataframe": df,
#         }}
# except (EmptySalesUploadError, ValueError, OSError, ImportError) as read_err:
#     st.error(f"Could not read the uploaded report: {{read_err}}")
#     st.stop()
#
# if df.empty:
#     st.info("The spreadsheet has headers but no data rows to analyze.")
#     st.stop()
#
# all_cols = df.columns.tolist()
# num_cols = df.select_dtypes(include="number").columns.tolist()
#
# st.sidebar.divider()
# st.sidebar.header("🎛️ 2. Chart Settings")
# x_col = st.sidebar.selectbox("Category / Date (X-Axis):", all_cols)
# y_col = st.sidebar.selectbox("Metric / Value (Y-Axis):", num_cols if num_cols else all_cols)
# chart_type = st.sidebar.radio("Chart Visualization:", ["Bar Chart", "Line Chart", "Area Chart"])
#
# k1, k2, k3, k4 = st.columns(4)
# k1.metric("📄 Total Records", f"{{len(df):,}}")
#
# if num_cols and y_col in num_cols:
#     total_val = df[y_col].sum()
#     avg_val = df[y_col].mean()
#     grouped_series = df.groupby(x_col)[y_col].sum()
#     top_cat = str(grouped_series.idxmax()) if not grouped_series.empty else "N/A"
#     currency_prefix = (
#         "GHS "
#         if "GHS" in str(y_col).upper()
#         else "USD "
#         if "USD" in str(y_col).upper()
#         else ""
#     )
#     k2.metric(f"💰 Total {{y_col}}", f"{{currency_prefix}}{{total_val:,.2f}}")
#     k3.metric(f"📊 Average {{y_col}}", f"{{currency_prefix}}{{avg_val:,.2f}}")
#     k4.metric(f"🏆 Top {{x_col}}", top_cat[:24])
# else:
#     k2.metric("🔢 Columns", len(all_cols))
#     k3.metric("🏷️ Unique Categories", df[x_col].nunique())
#     k4.metric("📁 File", uploaded.name[:20])
#
# st.divider()
#
# tab_chart, tab_ai, tab_data = st.tabs(["📈 Charts", "🤖 AI analyst", "📋 Data"])
#
# with tab_chart:
#     st.subheader(f"{{y_col}} by {{x_col}}")
#     if num_cols and y_col in num_cols:
#         chart_df = _cached_sales_chart(df, x_col, y_col)
#         if chart_type == "Bar Chart":
#             st.bar_chart(chart_df, width="stretch")
#         elif chart_type == "Line Chart":
#             st.line_chart(chart_df, width="stretch")
#         else:
#             st.area_chart(chart_df, width="stretch")
#     else:
#         counts_df = _cached_sales_chart(df, x_col)
#         st.bar_chart(counts_df, width="stretch")
#
# with tab_ai:
#     st.subheader("Ask Plain-English Questions About Your Numbers")
#     q_cols = st.columns(3)
#     preset_q = None
#     if q_cols[0].button("🔍 Key Trends & Summary", width="stretch"):
#         preset_q = "Summarize the top 3 key trends, highest performers, and lowest performers in this dataset."
#     if q_cols[1].button("💡 Revenue / Growth Ideas", width="stretch"):
#         preset_q = "Based on these numbers, what 3 practical actions can improve performance?"
#     if q_cols[2].button("⚠️ Spot Anomalies", width="stretch"):
#         preset_q = "Are there any unusual spikes, drops, or missing values I should investigate?"
#
#     custom_q = st.text_input(
#         "Or type your own question:",
#         placeholder="e.g. Which branch or product generated the highest total?",
#     )
#     active_q = custom_q.strip() or preset_q
#
#     if active_q:
#         stats_context = (
#             f"Columns: {{all_cols}}\nRow count: {{len(df)}}\n"
#             f"Numeric summary:\n{{df.describe(include='all').to_string()[:2500]}}\n\n"
#             f"Top grouped totals ({{y_col}} by {{x_col}}):\n"
#             f"{{df.groupby(x_col)[y_col].sum().head(15).to_string() if (num_cols and y_col in num_cols) else df[x_col].value_counts().head(15).to_string()}}"
#         )
#         with st.spinner("Analyzing spreadsheet..."):
#             insight = (
#             analyze_with_ai(stats_context, active_q, notes_block)
#             if allow_action("analysis", 20, 100, 3600)
#             else "Too many analysis requests right now. Please try again later."
#         )
#         with st.container(border=True):
#             st.markdown(insight)
#         save_memory(
#             CLIENT_ID,
#             "analyst_log",
#             f"File: {{uploaded.name}} | Q: {{active_q[:120]}} -> {{insight[:240]}}",
#         )
#
# with tab_data:
#     st.subheader("Spreadsheet Data Preview")
#     st.dataframe(df, width="stretch", height=380)
#
# if WHITE_LABEL:
#     footer_html = f'<div class="asm-footer">&copy; {{html.escape(BUSINESS_NAME)}} &bull; All Rights Reserved</div>'
# else:
#     footer_html = (
#         '<div class="asm-footer">'
#         'Powered by <strong>ASM DigPro AI (Ghana)</strong> &bull; '
#         '<a href="https://' + 'x.com/M_Abdul_Somed" target="_blank">ASM DigPro Storefront</a> &bull; '
#         '<a href="https://' + 'selar.com/m/M_Abdul_Somed" target="_blank">Selar Store</a>'
#         '</div>'
#     )
#
# st.markdown(footer_html, unsafe_allow_html=True)

st.markdown(
    '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px;">'
    '<span style="padding:5px 10px;border-radius:999px;background:rgba(13,148,136,0.16);border:1px solid rgba(13,148,136,0.4);color:#5eead4;font-size:12.5px;font-weight:600;">🏢 Production Ready</span>'
    '<span style="padding:5px 10px;border-radius:999px;background:rgba(148,163,184,0.12);border:1px solid rgba(148,163,184,0.28);color:#e2e8f0;font-size:12.5px;font-weight:600;">⚡ AI + WhatsApp + BI</span>'
    '</div>',
    unsafe_allow_html=True,
)
tab_factory, tab_learn, tab_upgrade, tab_portfolio = st.tabs(
    [
        "1. Build",
        "2. Knowledge",
        "3. Logic",
        "4. Clients & Leads",
    ]
)


# --- Recovered Client Generator Templates ---
CLIENT_AGENT_TEMPLATE = r"""import datetime
import hashlib
import hmac
import html
import os
import re
import time
from urllib.parse import quote, urlunsplit
import requests
import streamlit as st

# [DEDUPED PAGE_CONFIG] st.set_page_config(page_title=__PAGE_TITLE__, page_icon="🤖", layout="wide")
st.markdown(
    '''<style>
    :root, html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        color-scheme: dark !important;
        -webkit-text-size-adjust: 100%;
    }
    [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 12px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } @media (max-width: 768px) {
        .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; min-width: 0 !important; }
        input, textarea, select { font-size: 16px !important; }
        button, [role="tab"], .stLinkButton > a, summary { min-width: 44px !important; min-height: 44px !important; }
        [data-testid="stExpander"] summary { box-sizing: border-box !important; min-height: 44px !important; }
        [data-testid="stHorizontalBlock"] { flex-direction: column !important; } [data-testid="stColumn"] { width: 100% !important; flex: 1 1 100% !important; }
    }
    </style>''',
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
    render_owner_counter_qr,
    send_owner_email_alert,
)

CLIENT_ID = __CLIENT_ID__
BUSINESS_NAME = __BUSINESS_NAME__
INDUSTRY = __INDUSTRY__
LOCATION = __LOCATION__
REPLY_LANGUAGES = __REPLY_LANGUAGES__
BUSINESS_WHATSAPP = __BUSINESS_WHATSAPP__
OWNER_EMAIL = __OWNER_EMAIL__
SERVICES_INFO = __SERVICES_INFO__
CONVERSION_GOAL = __CONVERSION_GOAL__
ACCENT_COLOR = __ACCENT_COLOR__
STAFF_PIN_SALT = __STAFF_PIN_SALT__
STAFF_PIN_HASH = __STAFF_PIN_HASH__
CLIENT_URL = __CLIENT_URL__
RECEIPT_PREFIX = __RECEIPT_PREFIX__
WHITE_LABEL = __WHITE_LABEL__



def get_secret(name, default=""):
    val = os.environ.get(name, "").strip().strip('"').strip("'")
    if val:
        return val
    try:
        return str(st.secrets.get(name, default)).strip().strip('"').strip("'")
    except Exception:
        return default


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
        saved, message = bool(result[0]), str(result[1])
    else:
        saved, message = bool(result), str(result)
    if saved:
        load_public_memories.clear()
    return saved, message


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
    _lang_labels = {
        "twi": "Asante Twi",
        "fante": "Fante",
        "ga": "Ga",
        "ewe": "Ewe",
        "dagbani": "Dagbani",
        "hausa": "Hausa",
        "pidgin": "Ghanaian Pidgin",
        "french": "French",
        "spanish": "Spanish",
        "arabic": "Arabic",
    }
    _detected_code = ""
    try:
        from multilingual_fallback import detect_lang as _detect_msg_lang
        _last_user_msg = next((m.get("content", "") for m in reversed(messages or []) if m.get("role") == "user"), "")
        _detected_code = _detect_msg_lang(_last_user_msg)
    except Exception:
        _detected_code = ""

    if _detected_code in _lang_labels:
        _target_lang = _lang_labels[_detected_code]
        _lang_directive = (
            f"IMPORTANT: The customer wrote in {_target_lang}. "
            f"Reply 100% in {_target_lang} only. Do NOT switch to English."
        )
    else:
        _lang_directive = "Detect the exact language or Ghanaian dialect the customer writes in (English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, French, Spanish, or Arabic) and reply 100% in that same language. If you do not recognize or support the language, reply in clear English by default."

    for _u in live_updates:
        if str(_u).startswith("IMPORTANT: Reply naturally in "):
            _lang_directive = str(_u) + " Write your entire response in that language. Do NOT switch to English."
            break
    system_prompt = (
        f"CRITICAL LANGUAGE INSTRUCTION: {_lang_directive}\n"
        f"You are the friendly, professional AI concierge for {BUSINESS_NAME} ({INDUSTRY}) in {LOCATION}.\n"
        f"Offerings, Fees & Operating Hours:\n{SERVICES_INFO}\n\n"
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
    groq_key = get_secret("GROQ_API_KEY")
    if groq_key:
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
                        "temperature": 0.4,
                        "max_tokens": 600,
                    },
                    timeout=25,
                )
                if res.status_code == 200:
                    choices = res.json().get("choices") or []
                    first = next(iter(choices), {})
                    text = str(first.get("message", {}).get("content", "")).strip()
                    if text:
                        return text
            except Exception:
                continue

    from multilingual_fallback import multilingual_fallback
    return multilingual_fallback(BUSINESS_NAME, SERVICES_INFO, messages, live_updates)

client_link_html = (
    f' &bull; <a href="{html.escape(CLIENT_URL, quote=True)}" target="_blank" '
    'style="color:#ffffff; text-decoration:underline; font-weight:600;">🌐 Website</a>'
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
    '''
/* === ASM Modern SaaS Chatbot Interface === */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
    border: 1px solid rgba(20, 184, 166, 0.28) !important;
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
    backdrop-filter: blur(8px);
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.24), rgba(15, 118, 110, 0.18)) !important;
    border-color: rgba(20, 184, 166, 0.45) !important;
    margin-left: 2.5rem !important;
    flex-direction: row-reverse !important;
    text-align: right !important;
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
    margin-right: 1.5rem !important;
}
div[data-testid="stColumn"] button[kind="secondary"] {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.38) !important;
    background: rgba(13, 148, 136, 0.12) !important;
    color: #ccfbf1 !important;
    font-weight: 500 !important;
    transition: all 0.18s ease !important;
}
div[data-testid="stColumn"] button[kind="secondary"]:hover {
    background: rgba(13, 148, 136, 0.28) !important;
    border-color: #2dd4bf !important;
    transform: translateY(-1px);
}
div[data-testid="stChatInput"] > div {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.45) !important;
    background: rgba(15, 23, 42, 0.95) !important;
    box-shadow: 0 4px 18px rgba(13, 148, 136, 0.15) !important;
}

</style>'''
    '<div class="asm-hero">'
    f'<p style="margin:0; font-size:12px; font-weight:700;">🟢 AI CONCIERGE &bull; {html.escape(INDUSTRY.upper())}</p>'
    f'<h1 style="margin:8px 0 4px; font-size:28px; color:#ffffff;">{html.escape(BUSINESS_NAME)}</h1>'
    f'<p style="margin:0; font-size:14.5px; color:#e2e8f0;">📍 {html.escape(LOCATION)}{client_link_html}</p>'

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
_show_owner_tab = (str(st.query_params.get("staff", "")).strip() == "1") or bool(owner_pin_entered)
if _show_owner_tab:
    tab_public, tab_owner = st.tabs(["💬 Chat", "🔐 Owner"])
else:
    tab_public = st.container()
    tab_owner = None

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
        chat_lang = "Auto-Detect Visitor Language"

        q1, q2, q3 = st.columns(3)
        quick_prompt = None
        if q1.button("💰 Services & Prices", width="stretch"):
            quick_prompt = "What services do you offer and what are your prices?"
        if q2.button("🕒 Hours & Location", width="stretch"):
            quick_prompt = "What are your opening hours and exact location?"
        if q3.button("📅 How to Book", width="stretch"):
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

        chat_input_value = st.chat_input(
            "Type a message or record audio...",
            accept_audio=True,
            audio_sample_rate=16000,
        )
        typed_prompt = chat_input_value.text.strip() if chat_input_value else ""
        voice_prompt = None
        audio_note = chat_input_value.audio if chat_input_value else None
        if audio_note is not None:
            with st.spinner("🎧 Listening..."):
                voice_prompt = transcribe_voice_note(
                    audio_note.getvalue(),
                    getattr(audio_note, "name", "voice.wav"),
                    getattr(audio_note, "type", "audio/wav"),
                )
            if not voice_prompt:
                st.warning(
                    st.session_state.get("voice_err_hint")
                    or "Could not hear clearly — try speaking for 2–3 seconds or type."
                )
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
            import json as _json
            _spoken = _json.dumps(st.session_state["last_reply_tts_text"]).replace("<", "\\u003c")
            st.html(
                f"<script>try{{window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance({_spoken});u.rate=1.0;window.speechSynthesis.speak(u);}}catch(e){{}}</script>",
                unsafe_allow_javascript=True,
            )
            st.session_state["last_reply_tts_text"] = ""
        _last_a = next((m["content"] for m in reversed(st.session_state.get("chat_history", [])) if m.get("role") == "assistant"), "")
        _wa_d = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
        _has_inquiry_wa = False
        if _last_a and _wa_d and len(st.session_state.get("chat_history", [])) > 1:
            _q_wa = build_whatsapp_link(
                _wa_d, f"Hi {BUSINESS_NAME}, following up on: {_last_a[:220]}"
            )
            st.link_button("📲 Continue This Inquiry on WhatsApp", _q_wa, width="stretch")
            _has_inquiry_wa = True

        with st.expander("📎 Attachments (Prescription / Receipt Photo)", expanded=False):
            _uploaded_att = st.file_uploader(
                "Attach a prescription photo or payment receipt (JPG, PNG, PDF)",
                type=["png", "jpg", "jpeg", "webp", "pdf"],
                key=f"{{CLIENT_ID}}_attachment_uploader",
            )
            if _uploaded_att is not None:
                st.success(f"Attached: {{_uploaded_att.name}} — ready to send with your WhatsApp enquiry.")
                if getattr(_uploaded_att, "type", "").startswith("image/"):
                    st.image(_uploaded_att, caption=_uploaded_att.name, width="stretch")
                _att_wa_num = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
                if _att_wa_num:
                    _att_wa_url = build_whatsapp_link(
                        _att_wa_num,
                        f"Hello {{BUSINESS_NAME}}, I have attached my file ({{_uploaded_att.name}}) and am sending it here on WhatsApp.",
                    )
                    st.link_button("📲 Send Attached File via WhatsApp", _att_wa_url, width="stretch")

        if not _has_inquiry_wa:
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
                    _cart_wa_url = build_whatsapp_link(_wa_num, _order_msg)
                    st.link_button(f"📲 Send Order to WhatsApp (GHS {_total_ghs:,.2f})", _cart_wa_url, width="stretch")

        st.caption(f"Your details are used only to respond to this request. Contact {BUSINESS_NAME} to ask for them to be removed.")
        with st.form("booking_form", clear_on_submit=False):
            cust_name = st.text_input("Full Name", max_chars=80)
            cust_phone = st.text_input("International Phone / WhatsApp (e.g. 055... or +44...)", max_chars=30)
            pref_date = st.date_input("Preferred Date", value=datetime.date.today() + datetime.timedelta(days=1), min_value=datetime.date.today())
            pref_time = st.time_input("Preferred Time", value=datetime.time(10, 0))
            details = st.text_area("Service & Notes", height=90, max_chars=500)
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
                        f"<p style='font-size:12px;color:#64748b;'>Official digital receipt issued by {{BUSINESS_NAME}}. Save or print this page for your records.</p>"
                        f"</body></html>"
                    )
                    st.download_button("🧾 Download Printable Receipt (Print / Save PDF)", data=_rcpt_html.encode("utf-8"), file_name=f"{CLIENT_ID}_receipt.html", mime="text/html", width="stretch")
                else:
                    st.error("We couldn't save your request just now. Please try again.")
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
                        receipt_prefix=RECEIPT_PREFIX,
                    )
                except Exception as error:
                    print(f"Confirmation actions failed: {type(error).__name__}")
                    st.info("Your request was received. The business will contact you.")

if tab_owner is not None:
  with tab_owner:
      st.subheader(f"📋 {BUSINESS_NAME} — Receptionist & Owner Portal")
      st.text_input("Enter Staff / Owner PIN:", type="password", key="owner_portal_pin")
      if owner_pin_entered:
          if owner_ok:
              if holds_secret_key() and not os.environ.get("ASM_DEMO_MODE"):
                  st.warning("⚠️ This app is using the database MASTER key. That is fine on your own laptop for testing, but never deploy it for a client this way. Use the public key plus the client token made in the studio (see README.md).")
              leads, source = load_shared_memory(client_id=CLIENT_ID, memory_type="lead_log", limit=100)
              m1, m2, m3 = st.columns([1, 1, 1.3])
              m1.metric("📅 Total Bookings", len(leads))
              m2.metric("☁️ Live Sync Source", source)
              _latest_preview = "; ".join(str(x)[:70] for x in leads[:3]) if leads else "No bookings logged yet"
              _daily_msg = (
                  f"📊 {BUSINESS_NAME} — Daily Closing Summary ({datetime.now().strftime('%Y-%m-%d')})\n"
                  f"• Total Bookings/Orders: {len(leads)}\n"
                  f"• Sync Backend: {source}\n"
                  f"• Latest Activity: {_latest_preview}"
              )
              _owner_digits = re.sub(r"\D", "", str(WHATSAPP_NUMBER))
              with m3:
                  if 8 <= len(_owner_digits) <= 15:
                      st.link_button("📲 Send Daily Summary to WhatsApp", build_whatsapp_link(_owner_digits, _daily_msg), width="stretch")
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
              render_owner_counter_qr(BUSINESS_NAME, LOCATION, CLIENT_ID)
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
        '<a href="https://' + 'x.com/M_Abdul_Somed" target="_blank">ASM DigPro Storefront</a> &bull; '
        '<a href="https://' + 'selar.com/m/M_Abdul_Somed" target="_blank">Selar Store</a>'
        '</div>'
    )
st.markdown(footer_html, unsafe_allow_html=True)
"""

FULL_SUITE_TEMPLATE = r"""import datetime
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
from sales_upload import EmptySalesUploadError, parse_sales_upload


@st.cache_data(ttl=300, show_spinner=False)
def _cached_sales_upload(file_name, upload_bytes):
    return parse_sales_upload(file_name, upload_bytes)


@st.cache_data(ttl=300, show_spinner=False)
def _cached_sales_chart(dataframe, x_col, y_col=None):
    if y_col is None:
        return dataframe[x_col].value_counts().rename_axis(x_col).to_frame("Count")
    return dataframe.groupby(x_col, as_index=False)[y_col].sum().set_index(x_col)


# [DEDUPED PAGE_CONFIG] st.set_page_config(page_title=__PAGE_TITLE__, page_icon="🚀", layout="wide")
st.markdown(
    '''<style>
    [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 12px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } @media (max-width: 768px) {
        input:not([type="checkbox"]):not([type="radio"]), textarea, select { font-size: 16px !important; min-height: 44px !important; }
        button, [role="tab"], .stLinkButton > a, summary { min-width: 44px !important; min-height: 44px !important; }
        [data-testid="stExpander"] summary { box-sizing: border-box !important; min-height: 44px !important; }
    }
    </style>''',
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
    render_owner_counter_qr,
    send_owner_email_alert,
)

CLIENT_ID = __CLIENT_ID__
BUSINESS_NAME = __BUSINESS_NAME__
INDUSTRY = __INDUSTRY__
LOCATION = __LOCATION__
REPLY_LANGUAGES = __REPLY_LANGUAGES__
BUSINESS_WHATSAPP = __BUSINESS_WHATSAPP__
OWNER_EMAIL = __OWNER_EMAIL__
SERVICES_INFO = __SERVICES_INFO__
CONVERSION_GOAL = __CONVERSION_GOAL__
ACCENT_COLOR = __ACCENT_COLOR__
STAFF_PIN_SALT = __STAFF_PIN_SALT__
STAFF_PIN_HASH = __STAFF_PIN_HASH__
CLIENT_URL = __CLIENT_URL__
RECEIPT_PREFIX = __RECEIPT_PREFIX__
WHITE_LABEL = __WHITE_LABEL__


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
        saved, message = bool(result[0]), str(result[1])
    else:
        saved, message = bool(result), str(result)
    if saved:
        load_public_memories.clear()
    return saved, message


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
    _lang_labels = {
        "twi": "Asante Twi",
        "fante": "Fante",
        "ga": "Ga",
        "ewe": "Ewe",
        "dagbani": "Dagbani",
        "hausa": "Hausa",
        "pidgin": "Ghanaian Pidgin",
        "french": "French",
        "spanish": "Spanish",
        "arabic": "Arabic",
    }
    _detected_code = ""
    try:
        from multilingual_fallback import detect_lang as _detect_msg_lang
        _last_user_msg = next((m.get("content", "") for m in reversed(messages or []) if m.get("role") == "user"), "")
        _detected_code = _detect_msg_lang(_last_user_msg)
    except Exception:
        _detected_code = ""

    if _detected_code in _lang_labels:
        _target_lang = _lang_labels[_detected_code]
        _lang_directive = (
            f"IMPORTANT: The customer wrote in {_target_lang}. "
            f"Reply 100% in {_target_lang} only. Do NOT switch to English."
        )
    else:
        _lang_directive = "Detect the exact language or Ghanaian dialect the customer writes in (English, Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Ghanaian Pidgin, French, Spanish, or Arabic) and reply 100% in that same language. If you do not recognize or support the language, reply in clear English by default."

    for _u in live_updates:
        if str(_u).startswith("IMPORTANT: Reply naturally in "):
            _lang_directive = str(_u) + " Write your entire response in that language. Do NOT switch to English."
            break
    system_prompt = (
        f"CRITICAL LANGUAGE INSTRUCTION: {_lang_directive}\n"
        f"You are the friendly, professional AI concierge for {BUSINESS_NAME} ({INDUSTRY}) in {LOCATION}.\n"
        f"Offerings, Fees & Operating Hours:\n{SERVICES_INFO}\n\n"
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
    return ai_insight or "AI insights are temporarily unavailable. Please try again later."

client_link_html = (
    f' &bull; <a href="{html.escape(CLIENT_URL, quote=True)}" target="_blank" '
    'style="color:#ffffff; text-decoration:underline; font-weight:600;">🌐 Website</a>'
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
    '''
/* === ASM Modern SaaS Chatbot Interface === */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
    border: 1px solid rgba(20, 184, 166, 0.28) !important;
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
    backdrop-filter: blur(8px);
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.24), rgba(15, 118, 110, 0.18)) !important;
    border-color: rgba(20, 184, 166, 0.45) !important;
    margin-left: 2.5rem !important;
    flex-direction: row-reverse !important;
    text-align: right !important;
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
    margin-right: 1.5rem !important;
}
div[data-testid="stColumn"] button[kind="secondary"] {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.38) !important;
    background: rgba(13, 148, 136, 0.12) !important;
    color: #ccfbf1 !important;
    font-weight: 500 !important;
    transition: all 0.18s ease !important;
}
div[data-testid="stColumn"] button[kind="secondary"]:hover {
    background: rgba(13, 148, 136, 0.28) !important;
    border-color: #2dd4bf !important;
    transform: translateY(-1px);
}
div[data-testid="stChatInput"] > div {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.45) !important;
    background: rgba(15, 23, 42, 0.95) !important;
    box-shadow: 0 4px 18px rgba(13, 148, 136, 0.15) !important;
}

</style>'''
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

_show_owner_tab = (str(st.query_params.get("staff", "")).strip() == "1") or bool(owner_pin_entered)
if _show_owner_tab:
    tab_public, tab_analytics, tab_owner = st.tabs(["💬 Concierge", "📊 Sales & KPIs", "🔐 Owner"])
else:
    tab_public = st.container()
    tab_analytics = None
    tab_owner = None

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
        q1, q2, q3 = st.columns(3)
        quick_prompt = None
        if q1.button("💰 Services & Prices", width="stretch"):
            quick_prompt = "What services do you offer and what are your prices?"
        if q2.button("🕒 Hours & Location", width="stretch"):
            quick_prompt = "What are your opening hours and exact location?"
        if q3.button("📅 How to Book", width="stretch"):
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

        chat_input_value = st.chat_input(
            "Type a message or record audio...",
            accept_audio=True,
            audio_sample_rate=16000,
        )
        typed_prompt = chat_input_value.text.strip() if chat_input_value else ""
        voice_prompt = None
        audio_note = chat_input_value.audio if chat_input_value else None
        if audio_note is not None:
            with st.spinner("🎧 Listening..."):
                voice_prompt = transcribe_voice_note(
                    audio_note.getvalue(),
                    getattr(audio_note, "name", "voice.wav"),
                    getattr(audio_note, "type", "audio/wav"),
                )
            if not voice_prompt:
                st.warning(
                    st.session_state.get("voice_err_hint")
                    or "Could not hear clearly — try speaking for 2–3 seconds or type."
                )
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
                            reply = ask_concierge(st.session_state["chat_history"][-8:], live_memories)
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
            import json as _json
            _spoken = _json.dumps(st.session_state["last_reply_tts_text"]).replace("<", "\\u003c")
            st.html(
                f"<script>try{{window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance({_spoken});u.rate=1.0;window.speechSynthesis.speak(u);}}catch(e){{}}</script>",
                unsafe_allow_javascript=True,
            )
            st.session_state["last_reply_tts_text"] = ""
        _last_a = next((m["content"] for m in reversed(st.session_state.get("chat_history", [])) if m.get("role") == "assistant"), "")
        _wa_d = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
        _has_inquiry_wa = False
        if _last_a and _wa_d and len(st.session_state.get("chat_history", [])) > 1:
            _q_wa = build_whatsapp_link(
                _wa_d, f"Hi {BUSINESS_NAME}, following up on: {_last_a[:220]}"
            )
            st.link_button("📲 Continue This Inquiry on WhatsApp", _q_wa, width="stretch")
            _has_inquiry_wa = True

        with st.expander("📎 Attachments (Prescription / Receipt Photo)", expanded=False):
            _uploaded_att = st.file_uploader(
                "Attach a prescription photo or payment receipt (JPG, PNG, PDF)",
                type=["png", "jpg", "jpeg", "webp", "pdf"],
                key=f"{{CLIENT_ID}}_attachment_uploader",
            )
            if _uploaded_att is not None:
                st.success(f"Attached: {{_uploaded_att.name}} — ready to send with your WhatsApp enquiry.")
                if getattr(_uploaded_att, "type", "").startswith("image/"):
                    st.image(_uploaded_att, caption=_uploaded_att.name, width="stretch")
                _att_wa_num = re.sub(r"\D", "", BUSINESS_WHATSAPP or "")
                if _att_wa_num:
                    _att_wa_url = build_whatsapp_link(
                        _att_wa_num,
                        f"Hello {{BUSINESS_NAME}}, I have attached my file ({{_uploaded_att.name}}) and am sending it here on WhatsApp.",
                    )
                    st.link_button("📲 Send Attached File via WhatsApp", _att_wa_url, width="stretch")

        if not _has_inquiry_wa:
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

        st.caption(f"Your details are used only to respond to this request. Contact {BUSINESS_NAME} to ask for them to be removed.")
        with st.form("booking_form", clear_on_submit=False):
            cust_name = st.text_input("Full Name", max_chars=80)
            cust_phone = st.text_input("International Phone / WhatsApp (e.g. 055... or +44...)", max_chars=30)
            pref_date = st.date_input("Preferred Date", value=datetime.date.today() + datetime.timedelta(days=1), min_value=datetime.date.today())
            pref_time = st.time_input("Preferred Time", value=datetime.time(10, 0))
            details = st.text_area("Service & Notes", height=90, max_chars=500)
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
                        f"<p style='font-size:12px;color:#64748b;'>Official digital receipt issued by {{BUSINESS_NAME}}. Save or print this page for your records.</p>"
                        f"</body></html>"
                    )
                    st.download_button("🧾 Download Printable Receipt (Print / Save PDF)", data=_rcpt_html.encode("utf-8"), file_name=f"{CLIENT_ID}_receipt.html", mime="text/html", width="stretch")
                else:
                    st.error("We couldn't save your request just now. Please try again.")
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
                        receipt_prefix=RECEIPT_PREFIX,
                    )
                except Exception as error:
                    print(f"Confirmation actions failed: {type(error).__name__}")
                    st.info("Your request was received. The business will contact you.")

if tab_analytics is not None:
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
                read_failed = False
                try:
                    upload_bytes = uploaded.getvalue()
                    upload_fingerprint = hashlib.sha256(
                        uploaded.name.encode("utf-8") + b"\0" + upload_bytes
                    ).hexdigest()
                    cached_upload = st.session_state.get("sales_upload_cache")
                    if (
                        isinstance(cached_upload, dict)
                        and cached_upload.get("fingerprint") == upload_fingerprint
                    ):
                        df = cached_upload["dataframe"].copy()
                    else:
                        with st.spinner("Reading the uploaded report..."):
                            df = _cached_sales_upload(uploaded.name, upload_bytes)
                        st.session_state["sales_upload_cache"] = {
                            "fingerprint": upload_fingerprint,
                            "dataframe": df,
                        }
                except (EmptySalesUploadError, ValueError, OSError, ImportError) as read_err:
                    st.error(f"Could not read the uploaded report: {read_err}")
                    df = pd.DataFrame()
                    read_failed = True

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
                        currency_prefix = (
                            "GHS "
                            if "GHS" in str(y_col).upper()
                            else "USD "
                            if "USD" in str(y_col).upper()
                            else ""
                        )
                        k2.metric(f"💰 Total {y_col}", f"{currency_prefix}{total_val:,.2f}")
                        k3.metric(f"📊 Average {y_col}", f"{currency_prefix}{avg_val:,.2f}")
                        k4.metric(f"🏆 Top {x_col}", top_cat[:24])
                        chart_df = _cached_sales_chart(df, x_col, y_col)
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
                        st.bar_chart(_cached_sales_chart(df, x_col), width="stretch")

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
                elif not read_failed:
                    st.info("The spreadsheet has headers but no data rows to analyze.")
            else:
                st.session_state.pop("sales_upload_cache", None)
                st.info("Upload a CSV or Excel file above to view live KPIs, charts, and AI executive insights.")
if tab_owner is not None:
  with tab_owner:
      st.subheader(f"📋 {BUSINESS_NAME} — Receptionist & Owner Portal")
      st.text_input("Enter Staff / Owner PIN:", type="password", key="owner_portal_pin")
      if owner_pin_entered:
          if owner_ok:
              if holds_secret_key():
                  st.warning("⚠️ This app is using the database MASTER key. That is fine on your own laptop for testing, but never deploy it for a client this way. Use the public key plus the client token made in the studio (see README.md).")
              leads, source = load_shared_memory(client_id=CLIENT_ID, memory_type="lead_log", limit=100)
              m1, m2, m3 = st.columns([1, 1, 1.3])
              m1.metric("📅 Total Bookings", len(leads))
              m2.metric("☁️ Live Sync Source", source)
              _latest_preview = "; ".join(str(x)[:70] for x in leads[:3]) if leads else "No bookings logged yet"
              _daily_msg = (
                  f"📊 {BUSINESS_NAME} — Daily Closing Summary ({datetime.now().strftime('%Y-%m-%d')})\n"
                  f"• Total Bookings/Orders: {len(leads)}\n"
                  f"• Sync Backend: {source}\n"
                  f"• Latest Activity: {_latest_preview}"
              )
              _owner_digits = re.sub(r"\D", "", str(WHATSAPP_NUMBER))
              with m3:
                  if 8 <= len(_owner_digits) <= 15:
                      st.link_button("📲 Send Daily Summary to WhatsApp", build_whatsapp_link(_owner_digits, _daily_msg), width="stretch")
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
              render_owner_counter_qr(BUSINESS_NAME, LOCATION, CLIENT_ID)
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
        '<a href="https://' + 'x.com/M_Abdul_Somed" target="_blank">ASM DigPro Storefront</a> &bull; '
        '<a href="https://' + 'selar.com/m/M_Abdul_Somed" target="_blank">Selar Store</a>'
        '</div>'
    )
st.markdown(footer_html, unsafe_allow_html=True)
"""

CHART_ANALYST_TEMPLATE = r"""import hashlib
import hmac
import html
import os
import time
from urllib.parse import urlunsplit
import pandas as pd
import requests
import streamlit as st
from sales_upload import EmptySalesUploadError, parse_sales_upload


@st.cache_data(ttl=300, show_spinner=False)
def _cached_sales_upload(file_name, upload_bytes):
    return parse_sales_upload(file_name, upload_bytes)


@st.cache_data(ttl=300, show_spinner=False)
def _cached_sales_chart(dataframe, x_col, y_col=None):
    if y_col is None:
        return dataframe[x_col].value_counts().rename_axis(x_col).to_frame("Count")
    return dataframe.groupby(x_col, as_index=False)[y_col].sum().set_index(x_col)


# [DEDUPED PAGE_CONFIG] st.set_page_config(page_title=__PAGE_TITLE__, page_icon="📊", layout="wide")
st.markdown(
    '''<style>
    :root, html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        color-scheme: dark !important;
        -webkit-text-size-adjust: 100%;
    }
    [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; gap: 12px !important; scrollbar-width: none; } [data-baseweb="tab"] { white-space: nowrap !important; flex-shrink: 0 !important; } @media (max-width: 768px) {
        .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; max-width: 100% !important; min-width: 0 !important; }
        input, textarea, select { font-size: 16px !important; }
        button, [role="tab"], .stLinkButton > a, summary { min-width: 44px !important; min-height: 44px !important; }
        [data-testid="stExpander"] summary { box-sizing: border-box !important; min-height: 44px !important; }
        [data-testid="stHorizontalBlock"] { flex-direction: column !important; } [data-testid="stColumn"] { width: 100% !important; flex: 1 1 100% !important; }
    }
    </style>''',
    unsafe_allow_html=True,
)

from cloud_memory import load_shared_memory, save_shared_memory

try:
    from cloud_memory import holds_secret_key
except ImportError:  # an older cloud_memory.py without the check
    def holds_secret_key():
        return False


CLIENT_ID = __CLIENT_ID__
BUSINESS_NAME = __BUSINESS_NAME__
INDUSTRY = __INDUSTRY__
LOCATION = __LOCATION__
REPLY_LANGUAGES = __REPLY_LANGUAGES__
SERVICES_INFO = __SERVICES_INFO__
ACCENT_COLOR = __ACCENT_COLOR__
STAFF_PIN_SALT = __STAFF_PIN_SALT__
STAFF_PIN_HASH = __STAFF_PIN_HASH__
CLIENT_URL = __CLIENT_URL__
RECEIPT_PREFIX = __RECEIPT_PREFIX__
WHITE_LABEL = __WHITE_LABEL__

def get_secret(name, default=""):
    val = os.environ.get(name, "").strip().strip('"').strip("'")
    if val:
        return val
    try:
        return str(st.secrets.get(name, default)).strip().strip('"').strip("'")
    except Exception:
        return default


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
        saved, message = bool(result[0]), str(result[1])
    else:
        saved, message = bool(result), str(result)
    if saved:
        load_public_memories.clear()
    return saved, message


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


def analyze_with_ai(summary_text, user_question, business_notes):
    groq_key = get_secret("GROQ_API_KEY")
    if not groq_key:
        return "AI insights are temporarily unavailable. Please try again later."
    url = GROQ_CHAT_URL
    headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
    sys_msg = (
        f"You are the dedicated AI Data & Chart Analyst for {BUSINESS_NAME} ({INDUSTRY}) in {LOCATION}.\n"
        f"Business Context:\n{SERVICES_INFO}\n\n"
        f"Live Agency/Client Notes:\n{business_notes}\n\n"
        "Give clear, concise insights using bullet points and exact numbers from the spreadsheet summary. "
        "Use only numbers that appear in the summary, and say when something cannot be determined from it."
    )
    payload = {
        "model": GROQ_MODELS[0],
        "messages": [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": f"Spreadsheet Summary:\n{summary_text}\n\nQuestion: {user_question}"},
        ],
        "temperature": 0.2,
        "max_tokens": 700,
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=30)
        if res.status_code == 200:
            choices = res.json().get("choices") or []
            first = next(iter(choices), {})
            return str(first.get("message", {}).get("content", "")).strip() or "No insight returned."
        logging.warning("AI insight request failed with HTTP %s.", res.status_code)
        return "AI insights are temporarily unavailable. Please try again later."
    except Exception as err:
        logging.warning("AI insight request failed: %s", type(err).__name__)
        return "AI insights are temporarily unavailable. Please try again later."

client_link_html = (
       f' &bull; <a href="{html.escape(CLIENT_URL, quote=True)}" target="_blank" '
       'style="color:#ffffff; text-decoration:underline; font-weight:600;">🌐 Website</a>'
       if CLIENT_URL
       else ""
   )
               
st.markdown(
    "<style>"
    "#MainMenu {visibility: hidden;}"
    "header[data-testid='stHeader'] {background: transparent;}"
    "footer {visibility: hidden;}"
    f".bi-hero {{padding: 22px 26px; border-radius: 16px; color: #ffffff; margin-bottom: 18px; background: linear-gradient(125deg, #0f172a 0%, #1e293b 48%, {ACCENT_COLOR} 100%);}}"
    ".asm-footer {margin-top: 36px; padding: 16px 0; border-top: 1px solid rgba(148, 163, 184, 0.22); text-align: center; font-size: 13px; color: #64748b;}"
    f".asm-footer a {{color: {ACCENT_COLOR}; text-decoration: none; font-weight: 600; margin: 0 8px;}}"
    '''
/* === ASM Modern SaaS Chatbot Interface === */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.92) 0%, rgba(17, 24, 39, 0.98) 100%) !important;
    border: 1px solid rgba(20, 184, 166, 0.28) !important;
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
    backdrop-filter: blur(8px);
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(135deg, rgba(13, 148, 136, 0.24), rgba(15, 118, 110, 0.18)) !important;
    border-color: rgba(20, 184, 166, 0.45) !important;
    margin-left: 2.5rem !important;
    flex-direction: row-reverse !important;
    text-align: right !important;
}
div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
    margin-right: 1.5rem !important;
}
div[data-testid="stColumn"] button[kind="secondary"] {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.38) !important;
    background: rgba(13, 148, 136, 0.12) !important;
    color: #ccfbf1 !important;
    font-weight: 500 !important;
    transition: all 0.18s ease !important;
}
div[data-testid="stColumn"] button[kind="secondary"]:hover {
    background: rgba(13, 148, 136, 0.28) !important;
    border-color: #2dd4bf !important;
    transform: translateY(-1px);
}
div[data-testid="stChatInput"] > div {
    border-radius: 999px !important;
    border: 1px solid rgba(20, 184, 166, 0.45) !important;
    background: rgba(15, 23, 42, 0.95) !important;
    box-shadow: 0 4px 18px rgba(13, 148, 136, 0.15) !important;
}

</style>'''
    '<div class="bi-hero">'
    f'<p style="margin:0; font-size:11px; font-weight:700;">📊 {html.escape(BUSINESS_NAME.upper())} &bull; AI DATA ANALYST</p>'
    f'<h1 style="margin: 8px 0 4px; font-size: 27px; color: #ffffff;">{html.escape(BUSINESS_NAME)} — Chart &amp; Data Studio</h1>'
    f'<p style="margin: 0; font-size: 14px; color: #e2e8f0;">📍 {html.escape(LOCATION)}{client_link_html} &bull; Upload CSV or Excel reports for instant KPIs, charts, and AI analysis.</p>'
    "</div>",
    unsafe_allow_html=True,
)

if not st.session_state.get("chart_unlocked"):
    entered_pin = str(
        st.text_input("🔐 Enter your PIN to open the dashboard:", type="password", key="chart_login_pin") or ""
    )
    wait_seconds = login_lock_remaining()
    if entered_pin and wait_seconds:
        st.error(f"Too many wrong PIN attempts. Try again in about {wait_seconds} seconds.")
    elif entered_pin and pin_matches(entered_pin):
        st.session_state["chart_unlocked"] = True
        st.rerun()
    elif entered_pin:
        record_login_failure(entered_pin)
        st.error("Incorrect PIN.")
    st.stop()

if holds_secret_key():
    st.warning("⚠️ This app is using the database MASTER key. That is fine on your own laptop for testing, but never deploy it for a client this way. Use the public key plus the client token made in the studio (see README.md).")
live_notes, mem_src = load_public_memories(CLIENT_ID, 10)
notes_block = "\n".join(f"- {n}" for n in live_notes) if live_notes else "- None"

st.sidebar.header("📂 1. Upload Spreadsheet")
uploaded = st.sidebar.file_uploader("Choose CSV or Excel (.xlsx):", type=["csv", "xlsx"])

sample_csv = (
    "Date,Branch,Product,Units_Sold,Revenue_GHS\n"
    "2026-11-01,Adum,Vitamin C Pack,45,1350\n"
    "2026-11-02,Ahodwo,Pain Relief Gel,30,1200\n"
    "2026-11-03,Adum,First Aid Kit,18,2700\n"
    "2026-11-04,Bantama,Blood Pressure Monitor,12,4200\n"
    "2026-11-05,Ahodwo,Vitamin C Pack,52,1560\n"
)
st.sidebar.download_button(
    "📥 Download Sample CSV to Test",
    data=sample_csv.encode("utf-8"),
    file_name="sample_business_sales.csv",
    mime="text/csv",
)
st.sidebar.caption(f"🗄️ Synced Context: **{mem_src}**")

if not uploaded:
    st.session_state.pop("sales_upload_cache", None)
    st.info("👈 Upload a **CSV** or **Excel** file in the left sidebar to launch your interactive dashboard.")
    st.stop()

try:
    upload_bytes = uploaded.getvalue()
    upload_fingerprint = hashlib.sha256(
        uploaded.name.encode("utf-8") + b"\0" + upload_bytes
    ).hexdigest()
    cached_upload = st.session_state.get("sales_upload_cache")
    if (
        isinstance(cached_upload, dict)
        and cached_upload.get("fingerprint") == upload_fingerprint
    ):
        df = cached_upload["dataframe"].copy()
    else:
        with st.spinner("Reading the uploaded report..."):
            df = _cached_sales_upload(uploaded.name, upload_bytes)
        st.session_state["sales_upload_cache"] = {
            "fingerprint": upload_fingerprint,
            "dataframe": df,
        }
except (EmptySalesUploadError, ValueError, OSError, ImportError) as read_err:
    st.error(f"Could not read the uploaded report: {read_err}")
    st.stop()

if df.empty:
    st.info("The spreadsheet has headers but no data rows to analyze.")
    st.stop()

all_cols = df.columns.tolist()
num_cols = df.select_dtypes(include="number").columns.tolist()

st.sidebar.divider()
st.sidebar.header("🎛️ 2. Chart Settings")
x_col = st.sidebar.selectbox("Category / Date (X-Axis):", all_cols)
y_col = st.sidebar.selectbox("Metric / Value (Y-Axis):", num_cols if num_cols else all_cols)
chart_type = st.sidebar.radio("Chart Visualization:", ["Bar Chart", "Line Chart", "Area Chart"])

k1, k2, k3, k4 = st.columns(4)
k1.metric("📄 Total Records", f"{len(df):,}")

if num_cols and y_col in num_cols:
    total_val = df[y_col].sum()
    avg_val = df[y_col].mean()
    grouped_series = df.groupby(x_col)[y_col].sum()
    top_cat = str(grouped_series.idxmax()) if not grouped_series.empty else "N/A"
    currency_prefix = (
        "GHS "
        if "GHS" in str(y_col).upper()
        else "USD "
        if "USD" in str(y_col).upper()
        else ""
    )
    k2.metric(f"💰 Total {y_col}", f"{currency_prefix}{total_val:,.2f}")
    k3.metric(f"📊 Average {y_col}", f"{currency_prefix}{avg_val:,.2f}")
    k4.metric(f"🏆 Top {x_col}", top_cat[:24])
else:
    k2.metric("🔢 Columns", len(all_cols))
    k3.metric("🏷️ Unique Categories", df[x_col].nunique())
    k4.metric("📁 File", uploaded.name[:20])

st.divider()

tab_chart, tab_ai, tab_data = st.tabs(["📈 Charts", "🤖 AI analyst", "📋 Data"])

with tab_chart:
    st.subheader(f"{y_col} by {x_col}")
    if num_cols and y_col in num_cols:
        chart_df = _cached_sales_chart(df, x_col, y_col)
        if chart_type == "Bar Chart":
            st.bar_chart(chart_df, width="stretch")
        elif chart_type == "Line Chart":
            st.line_chart(chart_df, width="stretch")
        else:
            st.area_chart(chart_df, width="stretch")
    else:
        counts_df = _cached_sales_chart(df, x_col)
        st.bar_chart(counts_df, width="stretch")

with tab_ai:
    st.subheader("Ask Plain-English Questions About Your Numbers")
    q_cols = st.columns(3)
    preset_q = None
    if q_cols[0].button("🔍 Key Trends & Summary", width="stretch"):
        preset_q = "Summarize the top 3 key trends, highest performers, and lowest performers in this dataset."
    if q_cols[1].button("💡 Revenue / Growth Ideas", width="stretch"):
        preset_q = "Based on these numbers, what 3 practical actions can improve performance?"
    if q_cols[2].button("⚠️ Spot Anomalies", width="stretch"):
        preset_q = "Are there any unusual spikes, drops, or missing values I should investigate?"

    custom_q = st.text_input(
        "Or type your own question:",
        placeholder="e.g. Which branch or product generated the highest total?",
    )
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
        save_memory(
            CLIENT_ID,
            "analyst_log",
            f"File: {uploaded.name} | Q: {active_q[:120]} -> {insight[:240]}",
        )

with tab_data:
    st.subheader("Spreadsheet Data Preview")
    st.dataframe(df, width="stretch", height=380)

if WHITE_LABEL:
    footer_html = f'<div class="asm-footer">&copy; {html.escape(BUSINESS_NAME)} &bull; All Rights Reserved</div>'
else:
    footer_html = (
        '<div class="asm-footer">'
        'Powered by <strong>ASM DigPro AI (Ghana)</strong> &bull; '
        '<a href="https://' + 'x.com/M_Abdul_Somed" target="_blank">ASM DigPro Storefront</a> &bull; '
        '<a href="https://' + 'selar.com/m/M_Abdul_Somed" target="_blank">Selar Store</a>'
        '</div>'
    )
    
st.markdown(footer_html, unsafe_allow_html=True)
"""

with tab_factory:
    st.markdown('<div class="asm-step-hdr">Step 1 of 4 — Pick a Template</div>', unsafe_allow_html=True)
    st.session_state.setdefault("selected_tpl_key", "concierge")
    tpl_specs = [
        ("concierge", "🗓️ General Booking & Concierge", "Universal 24/7 AI front-desk & appointment booking for clinics, schools, offices, hotels, salons & shops."),
        ("suite", "🏢 Full Institutional Suite", "General booking + 24/7 AI concierge + staff portal (?staff=1) + CSV/Excel KPI analytics & counter QR poster."),
        ("analyst", "📊 Executive Data & BI Analyst", "Interactive CSV/Excel dashboard with instant KPIs, trend charts, and executive AI insights."),
    ]
    t_cols = st.columns(3)
    for idx, (t_key, t_title, t_line) in enumerate(tpl_specs):
        with t_cols[idx]:
            is_sel = st.session_state["selected_tpl_key"] == t_key
            active_cls = " active" if is_sel else ""
            st.markdown(
                f'<div class="asm-tpl-card{active_cls}"><strong>{t_title}</strong>'
                f'<p style="margin:6px 0 0;font-size:13px;color:#cbd5e1;">{t_line}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button("✓ Selected" if is_sel else "Choose Template", key=f"pick_tpl_{t_key}", width="stretch"):
                if st.session_state["selected_tpl_key"] != t_key:
                    st.session_state["selected_tpl_key"] = t_key
                    st.session_state.pop("built_agent", None)
                st.toast(f"Saved choice: {t_title}")
                st.rerun()

    agent_template_choice = {
        "suite": "🚀 Full Business Suite (Concierge + Sales Dashboard — Pro Package)",
        "analyst": "📊 Chart & Data Analyst Agent (CSV / Excel BI)",
        "concierge": "💬 Customer Concierge & Global Booking Agent",
    }[st.session_state["selected_tpl_key"]]
    st.markdown('<div class="asm-step-hdr">Step 2 of 4 — Enter Business Details</div>', unsafe_allow_html=True)

    is_full_suite = "Full Business Suite" in agent_template_choice
    is_chart_mode = "Chart & Data Analyst" in agent_template_choice

    col1, col2 = st.columns(2)
    with col1:
        biz_name = st.text_input(
            "Institution / Organization Name:",
            placeholder=(
                "e.g. Kumasi Enterprise Sales & BI"
                if is_chart_mode
                else "e.g. KsTU Admissions Office or Kumasi Dental Care"
            ),
            max_chars=MAX_NAME_CHARS,
        )
        biz_industry = st.text_input(
            "Sector / Institution Type:",
            placeholder=(
                "e.g. Retail, Finance & Operations BI"
                if is_chart_mode
                else "e.g. Education, Healthcare, Legal, Hospitality, or Retail"
            ),
            max_chars=MAX_NAME_CHARS,
        )
        biz_location = st.text_input(
            "City / Location (Global or Ghana):",
            placeholder="e.g. Adum, Kumasi, Ghana or London, UK",
            max_chars=MAX_NAME_CHARS,
        )

        c_theme, c_pin = st.columns([2, 1])
        with c_theme:
            brand_theme = st.selectbox(
                "Brand Accent Theme:",
                [
                    "Medical Teal (#0d9488)",
                    "Corporate Navy (#1d4ed8)",
                    "Royal Purple (#6d28d9)",
                    "Luxury Amber (#b45309)",
                    "Emerald Green (#059669)",
                    "🎨 Custom Institutional Color...",
                ],
            )
            if "Custom Institutional Color" in brand_theme:
                selected_accent_hex = st.color_picker("Pick Institution Brand Color:", value="#0d9488", key="custom_brand_hex")
            else:
                selected_accent_hex = re.search(r"#[0-9a-fA-F]{6}", brand_theme).group(0)
            st.markdown(
                f'<div style="height:8px;border-radius:999px;background:linear-gradient(90deg,{selected_accent_hex},#0f172a);margin-top:-6px;margin-bottom:8px;" title="Live Brand Accent Preview: {selected_accent_hex}"></div>',
                unsafe_allow_html=True,
            )
        with c_pin:
            st.session_state.setdefault(
                "suggested_pin", "".join(pysecrets.choice("0123456789") for _ in range(6))
            )
            staff_pin_input = st.text_input(
                "Staff Portal PIN (min 6 characters):",
                value=st.session_state["suggested_pin"],
                type="password",
                max_chars=20,
                help="Hidden for security. Click Reveal/Copy after generating to share with your client.",
            )

        c_web, c_pfx = st.columns([2, 1])
        with c_web:
            client_social_url = st.text_input(
                "Client Website or Social Link (Optional):",
                placeholder="https://clientwebsite.com",
                max_chars=160,
            )
        with c_pfx:
            client_receipt_prefix = st.text_input(
                "Receipt Code Prefix:",
                placeholder="Auto (e.g. KCP)",
                max_chars=6,
                help="2–6 letters shown on customer booking receipts (e.g. KCP-2026-4821). Leave blank to auto-generate from institution initials.",
            )
        white_label_mode = st.checkbox(
            "🏷️ White-Label Mode (Remove 'Powered by ASM DigPro AI' footer — Pro Upsell)",
            value=False,
        )

    with col2:
        biz_services = st.text_area(
            (
                "Data Focus & KPIs (or Offerings & Hours):"
                if is_chart_mode
                else "Offerings, Fees & Operating Hours:"
            ),
            placeholder=(
                "Track daily sales revenue, top-selling products, branch performance, and monthly profit trends."
                if is_chart_mode
                else "Consultation / Session (GHS 150), Admissions / Booking (Free), Open Mon–Sat 8:00 AM – 5:00 PM"
            ),
            height=90,
            max_chars=MAX_SERVICES_CHARS,
        )

    if not is_chart_mode:
        c_wa, c_em = st.columns(2)
        with c_wa:
            biz_whatsapp = st.text_input(
                "Business WhatsApp (with country code):",
                placeholder="e.g. 233554044168 or 447700900077",
                max_chars=30,
            )
        with c_em:
            biz_email = st.text_input(
                "Booking Alert Email:",
                placeholder="e.g. bookings@client.com",
                max_chars=120,
            )
        biz_goal = st.selectbox(
            "Primary Conversion Goal:",
            [
                "Book an Appointment",
                "Collect Lead & WhatsApp Handoff",
                "Recommend Product & WhatsApp Order Handoff",
            ],
        )
    else:
        biz_whatsapp = ""
        biz_email = ""
        biz_goal = "Analyze Spreadsheet & KPIs"

    st.markdown('<div class="asm-step-hdr">Step 3 of 4 — Generate &amp; Save</div>', unsafe_allow_html=True)
    if st.button("✨ Generate Client Agent", key="build_client_btn", type="primary"):
        name = biz_name.strip()
        industry = biz_industry.strip() or "General business"
        location = biz_location.strip() or "Global / Online"
        whatsapp_num = re.sub(r"\D", "", biz_whatsapp or "")
        owner_email = biz_email.strip()
        services = biz_services.strip()
        social_url = clean_url(client_social_url)
        white_label = white_label_mode

        validation_error = validate_build_inputs(
            name, services, staff_pin_input, whatsapp_num, owner_email, is_chart_mode
        )
        if validation_error:
            st.error(validation_error)
        else:
            client_slug = make_client_slug(name)
            result = {"slug": client_slug, "name": name, "warnings": [], "notes": []}
            if client_social_url.strip() and not social_url:
                result["warnings"].append(
                    "The website link was left out because it is not a valid http(s) address."
                )
            if not is_chart_mode and not os.path.exists(
                os.path.join(os.path.dirname(os.path.abspath(__file__)), "global_booking.py")
            ):
                result["warnings"].append(
                    "global_booking.py was not found next to the studio, so the ZIP cannot include it. "
                    "The concierge and full-suite agents will not start without it."
                )
            polish_prompt = (
                f"Format and organize these business services, prices, and hours clearly for a customer-facing concierge app "
                f"for '{name}' ({industry}) in '{location}':\n{services}\n"
                "Return ONLY clean bullet points with no extra commentary."
            )
            with st.spinner(f"Building client agent for '{name}'..."):
                llm_ok, polished_services = run_llm(
                    polish_prompt, provider=provider, model=model_name, api_key=api_key
                )
            final_services = polished_services if llm_ok else services

            is_full_suite = "Full Business Suite" in agent_template_choice
            is_chart_mode = "Chart & Data Analyst" in agent_template_choice
            code = (
                FULL_SUITE_TEMPLATE
                if is_full_suite
                else (
                    CHART_ANALYST_TEMPLATE if is_chart_mode else CLIENT_AGENT_TEMPLATE
                )
            )
            template_code = code

            accent_hex = selected_accent_hex
            clean_pin = (staff_pin_input or "").strip()
            staff_salt = pysecrets.token_hex(8)
            result["staff_pin"] = clean_pin

            replacements = {
                "__PAGE_TITLE__": json.dumps(
                    f"{name} — AI Concierge & Sales Suite"
                    if is_full_suite
                    else (
                        f"{name} — Chart & Data Studio"
                        if is_chart_mode
                        else f"{name} — Virtual Concierge"
                    )
                ),
                "__CLIENT_ID__": json.dumps(client_slug),
                "__BUSINESS_NAME__": json.dumps(name),
                "__INDUSTRY__": json.dumps(industry),
                "__LOCATION__": json.dumps(location),
                "__REPLY_LANGUAGES__": json.dumps(detect_location_languages(location)),
                "__BUSINESS_WHATSAPP__": json.dumps(whatsapp_num),
                "__OWNER_EMAIL__": json.dumps(owner_email),
                "__SERVICES_INFO__": json.dumps(final_services),
                "__CONVERSION_GOAL__": json.dumps(biz_goal),
                "__ACCENT_COLOR__": json.dumps(accent_hex),
                "__STAFF_PIN_SALT__": json.dumps(staff_salt),
                "__STAFF_PIN_HASH__": json.dumps(hash_pin(clean_pin, staff_salt)),
                "__CLIENT_URL__": json.dumps(social_url),
                "__RECEIPT_PREFIX__": json.dumps((client_receipt_prefix or "").strip()),
                "__WHITE_LABEL__": "True" if white_label_mode else "False",
            }

            # One pass over the template, so text typed by the user can never be treated as a placeholder.
            code = PLACEHOLDER_PATTERN.sub(
                lambda m: replacements.get(m.group(0), m.group(0)), template_code
            )
            unfilled = find_unfilled_placeholders(template_code, replacements)
            if unfilled:
                syntax_ok = False
                status_msg = "Template placeholders were not filled: " + ", ".join(unfilled)
            else:
                syntax_ok, status_msg = verify_python_syntax(code)
            result.update(code=code, syntax_ok=syntax_ok, status=status_msg)

            profile_text = f"Business: {name} ({industry}) | Location: {location} | Services: {final_services} | Goal: {biz_goal}"
            saved, msg = safe_save(
                client_id=client_slug,
                memory_type="business_profile",
                content=profile_text,
                mirror_sheets=mirror_to_sheets,
            )
            if saved:
                result["notes"].append(f"Business profile saved to: {msg}")

            if syntax_ok:
                p_saved, p_msg = safe_save(
                    client_id="agency_portfolio",
                    memory_type="client_agent",
                    content=f"{name} (client_id: {client_slug}) — {industry} | Goal: {biz_goal}",
                    mirror_sheets=mirror_to_sheets,
                )
                result["portfolio_saved"] = p_saved
                result["portfolio_msg"] = p_msg
            st.session_state["built_agent"] = result
            if saved or result.get("portfolio_saved"):
                st.rerun()  # redraw the sidebar counts and the client list with the new data

    built = st.session_state.get("built_agent")
    if built:
        if built["syntax_ok"]:
            if built.get("portfolio_saved"):
                st.success(
                    f"✅ Client agent generated, syntax-checked, and logged to: **{built['portfolio_msg']}**"
                )
            else:
                st.warning(
                    f"⚠️ Client agent generated and syntax-checked, but it was not logged to the "
                    f"portfolio: {built.get('portfolio_msg', 'unknown error')}"
                )
            st.info(
                f"💡 Tip: Deploy `{built['slug']}_agent.py` alongside `cloud_memory.py` and "
                "`global_booking.py`. The concierge and full-suite agents will not start without them."
            )
        else:
            st.warning(f"⚠️ Generated code needs a quick fix: {built['status']}")
        render_db_key_panel(built["slug"], "built")
        if built.get("staff_pin"):
            st.info(
                f"🔑 Staff PIN for this client: **{built['staff_pin']}**. Give it to the client now. "
                "The generated file keeps only a scrambled copy, so it cannot be read back from the file."
            )
        for note in built["notes"]:
            st.caption(note)
        for warning in built["warnings"]:
            st.warning(warning)
        st.markdown('<div class="asm-step-hdr">Step 4 of 4 — Preview &amp; Download</div>', unsafe_allow_html=True)
        st.caption(f"Generated source ready to review or download: `{built['slug']}_agent.py`.")
        with st.container(border=True):
            st.caption("Live Agent Preview")
            st.subheader(built["name"])
            st.text(
                f"File: {built['slug']}_agent.py | "
                f"Staff PIN: {built.get('staff_pin', '******')} | Status: {built['status']}"
            )
        with st.expander("👀 Inspect Generated Python Source Code", expanded=False):
            st.code(built["code"], language="python")
        col_dl, col_zip = st.columns(2)
        with col_dl:
            st.download_button(
                f"⬇️ Download {built['slug']}_agent.py",
                data=built["code"].encode("utf-8"),
                file_name=f"{built['slug']}_agent.py",
                mime="text/x-python",
                key="download_client_agent",
                width="stretch",
            )
        with col_zip:
            zip_bytes = build_deploy_zip(f"{built['slug']}_agent.py", built["code"])
            st.download_button(
                "📦 Download Deploy ZIP",
                data=zip_bytes,
                file_name=f"{built['slug']}_deploy_bundle.zip",
                mime="application/zip",
                key="download_deploy_zip",
                width="stretch",
            )
with tab_learn:
    st.subheader(f"Shared Cloud Memory for: `{active_client_id}`")
    st.caption(
        "Teach new FAQs, updated prices, or winning sales pitches here. Changes sync "
        "immediately to Supabase, local MySQL, and Google Sheets."
    )
    with st.expander("⚡ Quick-Start Institutional FAQ Templates (Copy & Paste)", expanded=False):
        st.caption("Pick a sector template to quickly populate offerings, fees, and operating hours:")
        _presets = {
            "Education / School / University": "- Admissions & Registry Inquiry — Free Walk-In / Virtual Slot\n- Transcript & Verification Request — GHS 50 (48-Hour Processing)\n- Short Courses & Executive Training — Fees on Request\n- Office Hours: Mon–Fri, 8:00 AM – 5:00 PM",
            "Corporate / Legal / Consulting Office": "- Initial Strategy / Legal Consultation (45 Mins) — GHS 250\n- Document Review & Contract Drafting — From GHS 400\n- Virtual (Zoom/Meet) & In-Person Appointments Available\n- Hours: Mon–Fri, 8:30 AM – 5:30 PM",
            "Healthcare / Dental / Pharmacy Clinic": "- General Consultation & Checkup — GHS 150\n- Prescription Refill & Rapid Lab Diagnostics — From GHS 35\n- Same-Day Local Rider Delivery — GHS 25\n- Hours: Mon–Sat, 8:00 AM – 9:00 PM",
            "Hotel / Hospitality & Event Venue": "- Standard & Executive Rooms — From GHS 450 / Night (Breakfast Included)\n- Conference Hall & Event Space Booking — Half-Day / Full-Day Rates\n- Airport / City Pickup Available on Request\n- Front Desk: Open 24/7",
            "Salon / Spa & Wellness Booking": "- Express Appointment Booking (Hair, Nails, Facial & Massage)\n- Bridal & Home-Service Packages Available on Request\n- Hours: Tue–Sun, 9:00 AM – 7:00 PM",
            "Retail & MoMo Merchant (Ghana)": "- MTN MoMo, Telecel Cash & AirtelTigo Money Cash-In / Cash-Out\n- Wholesale & Retail Orders with Same-Day Local Delivery\n- Hours: Mon–Sat, 7:30 AM – 8:30 PM",
        }
        _ind_pick = st.selectbox("Sector / Institution Preset:", list(_presets.keys()), key="kb_industry_preset")
        st.code(_presets[_ind_pick], language="text")

    flash = st.session_state.pop("memory_flash", None)
    if flash:
        getattr(st, flash[0])(flash[1])

    mem_type_map = {
        "FAQ or Price Update (Public Chatbot)": "faq_or_price_update",
        "Winning Sales Pitch (Private)": "winning_pitch",
        "Objection Handler (Private)": "objection_handler",
    }
    mem_type_label = st.selectbox(
        "Memory Category:",
        list(mem_type_map.keys()),
        help="Only 'FAQ or Price Update' is shown to a client's public chatbot. The other two stay private.",
    )
    mem_type = mem_type_map[mem_type_label]
    new_memory_text = st.text_area(
        "Enter knowledge, FAQ, price update, or winning pitch:",
        placeholder="e.g. Admissions & office consultations run Mon–Fri 8:00 AM – 5:00 PM. Bring a valid ID card.",
        height=110,
        max_chars=MAX_MEMORY_CHARS,
    )
    if st.button("💾 Sync to Cloud & Local Memory", key="save_shared_mem_btn"):
        if not new_memory_text.strip():
            st.warning("Enter text before saving.")
        else:
            saved, backends = safe_save(
                client_id=active_client_id,
                memory_type=mem_type,
                content=new_memory_text.strip(),
                mirror_sheets=mirror_to_sheets,
            )
            if saved:
                st.session_state["agency_storage_runtime"] = str(backends)
                st.session_state["memory_flash"] = (
                    "success",
                    f"✅ Saved & synced to: {backends}",
                )
                st.rerun()
            else:
                st.error(backends)

    st.divider()
    st.markdown(f"#### 📚 Live Retrieved Memories ({memory_source})")
    if learned_items:
        for _m_idx, item in enumerate(learned_items):
            _item_str = str(item)
            with st.container(border=True):
                _col_mem, _col_del = st.columns([5.2, 1], vertical_alignment="center")
                with _col_mem:
                    st.text(_item_str)
                with _col_del:
                    if st.button("🗑️ Delete", key=f"del_mem_{active_client_id}_{_m_idx}", width="stretch"):
                        _deleted, _where = cloud_memory.delete_shared_memory(active_client_id, _item_str)
                        if _deleted:
                            st.session_state["agency_storage_runtime"] = str(_where)
                        st.session_state["memory_flash"] = (
                            "success" if _deleted else "error",
                            f"🗑️ {_where}." if _deleted else f"🗑️ {_where}",
                        )
                        st.rerun()
    else:
        st.info(
            f"No memories stored yet for {active_client_id}. Add one above to test your "
            "Supabase + MySQL connection!"
        )


with tab_upgrade:
    st.subheader("🧩 Custom Feature & Workflow Generator")
    st.caption(
        "Describe a custom workflow or automation for this client. Uses their saved business knowledge and "
        "verifies valid Python syntax automatically without running unreviewed code."
    )
    upgrade_request = st.text_area(
        "What new feature or helper function should the agent write?",
        placeholder="e.g. Write a Python function that summarizes all lead_log entries from cloud_memory for a client and formats a WhatsApp daily report.",
        height=100,
        max_chars=MAX_UPGRADE_CHARS,
    )
    if st.button("🧪 Generate & Syntax-Check Upgrade", key="gen_upgrade_btn"):
        request_text = upgrade_request.strip()
        if not request_text:
            st.warning("Describe the feature you want first.")
        else:
            context_hints = "\n".join(f"- {str(m)[:300]}" for m in learned_items[:5])
            up_prompt = (
                f"Write clean, defensive, bug-free Python code for this feature: {request_text}.\n"
                f"Relevant context from memory:\n{context_hints}\n"
                "Return ONLY valid Python code inside ```python ... ``` blocks."
            )
            with st.spinner("Writing and checking candidate code..."):
                llm_ok, raw_code = run_llm(
                    up_prompt, provider=provider, model=model_name, api_key=api_key
                )
            if not llm_ok:
                st.session_state.pop("upgrade_result", None)
                st.error(f"❌ The AI engine did not return code: {raw_code}")
            else:
                candidate = extract_code(raw_code)
                valid, msg = verify_python_syntax(candidate)
                upgrade = {"code": candidate, "valid": valid, "msg": msg, "note": ""}
                if valid:
                    saved, save_msg = safe_save(
                        client_id=active_client_id,
                        memory_type="verified_code_upgrade",
                        content=f"Upgrade: {request_text[:120]} -> syntax check passed",
                        mirror_sheets=False,
                    )
                    upgrade["note"] = (
                        f"Upgrade noted in memory: {save_msg}"
                        if saved
                        else f"The upgrade note was not saved: {save_msg}"
                    )
                st.session_state["upgrade_result"] = upgrade

    upgrade = st.session_state.get("upgrade_result")
    if upgrade:
        if upgrade["valid"]:
            st.success(f"🛡️ Syntax Check Passed: {upgrade['msg']}")
            if upgrade["note"]:
                st.caption(upgrade["note"])
        else:
            st.error(f"❌ Syntax problem in the generated code: {upgrade['msg']}")
        st.code(upgrade["code"], language="python")
        if upgrade["valid"]:
            st.download_button(
                "⬇️ Download candidate code",
                data=upgrade["code"].encode("utf-8"),
                file_name="candidate_upgrade.py",
                mime="text/x-python",
                key="download_upgrade",
            )


with tab_portfolio:
    st.subheader("📊 Agency Client Roster & Live Lead Inspector")
    with st.expander("🚀 Client Demo Pitch & Instant Share Links (Ready to Copy)", expanded=False):
        st.caption("Share these live links with pharmacy, clinic, or retail prospects in Ghana:")
        st.code("Explore our live AI Storefront & Templates: https://samedguggisberg-hub.github.io/asm-digpro-store/\nOfficial Selar Checkout Store: https://selar.com/m/M_Abdul_Somed\nPharmacy AI Concierge & Owner Portal Demo (Visitor Demo PIN: 2026) — available inside this Studio!", language="text")
    st.caption(
        "Monitor every client agent you have built and inspect incoming leads across any client workspace."
    )

    col_roster, col_leads = st.columns([1, 1.3])
    with col_roster:
        st.markdown("#### 🏢 Built Client Portfolio")
        if len(saved_agents) > 1 and st.button("🧹 Remove Old Test Agents (Keep Kumasi Demo)", key="purge_old_test_agents"):
            try:
                import requests as _req
                _u = _read_secret("SUPABASE_URL").rstrip("/")
                _k = _read_secret("SUPABASE_KEY").strip()
                _h = {"apikey": _k, "Content-Type": "application/json"}
                if _k.startswith("e" + "yJ"):
                    _h["Authorization"] = f"Bearer {_k}"
                _rows = _req.get(f"{_u}/rest/v1/agent_memory", headers=_h, params={"select": "id,content", "client_id": "eq.agency_portfolio", "memory_type": "eq.client_agent", "limit": 100}, timeout=12).json()
                for _r in _rows:
                    _c = str(_r.get("content", "")).lower()
                    if "kumasi_care_pharmacy_mart" not in _c and "kumasi care pharmacy" not in _c:
                        _req.delete(f"{_u}/rest/v1/agent_memory", headers=_h, params={"id": f"eq.{_r['id']}"}, timeout=12)
                st.rerun()
            except Exception as _exc:
                st.error(f"Cleanup failed: {_exc}")
        if saved_agents:
            for idx, agent_rec in enumerate(saved_agents, start=1):
                with st.container(border=True):
                    st.markdown(f"**#{idx}** — {agent_rec}")
        else:
            st.info("No client agents logged yet. Build your first one in Tab 1!")

        st.divider()
        with st.expander("📄 1-Click Client Proposal & Quote Generator", expanded=False):
            _p_client = st.text_input("Prospect / Business Name:", placeholder="e.g. Sreve Alangora", key="prop_client_name")
            _p_pkg = st.selectbox("Package Tier:", [f"Starter AI Concierge Setup — {format_ghs_usd_tier(350)}", f"Pro Business Suite Setup (Concierge + Sales BI) — {format_ghs_usd_tier(650)}"], key="prop_pkg_tier")
            if _p_client.strip():
                _contact_phone = _read_secret("AGENCY_CONTACT_WHATSAPP")
                _contact_email = _read_secret("AGENCY_CONTACT_EMAIL")
                _contact_methods = [
                    f"WhatsApp ({_contact_phone})" if _contact_phone else "",
                    f"email {_contact_email}" if _contact_email else "",
                ]
                _contact_methods = [method for method in _contact_methods if method]
                _prepared_by = "Prepared by: ASM DigPro AI (Kumasi, Ghana)"
                if _contact_phone:
                    _prepared_by += f" | WhatsApp: {_contact_phone}"
                _start_line = (
                    "To Start: Reply 'APPROVED' via " + " or ".join(_contact_methods) + "."
                    if _contact_methods
                    else "To Start: Contact ASM DigPro through your established channel."
                )
                _prop_txt = (
                    f"PROPOSAL: CUSTOM AI SYSTEM FOR {_p_client.strip().upper()}\n"
                    f"{_prepared_by}\n"
                    f"Selected Package: {_p_pkg}\n"
                    f"Live Demo: https://streamlit.app (configure the owner PIN in deployment secrets)\n\n"
                    f"Included Deliverables (48-Hour Turnaround):\n"
                    f"1. 24/7 AI Concierge trained on your exact services, prices & hours\n"
                    f"2. Automatic Local Ghanaian (Twi, Ga, Fante, Pidgin) & Global Language Detection\n"
                    f"3. Interactive Order Cart & 1-Click WhatsApp Checkout Handoff\n"
                    f"4. PIN-Protected Receptionist & Owner Portal with Cloud Sync & CSV Export\n\n"
                    f"{_start_line}"
                )
                st.text_area("Ready-to-Copy Proposal:", value=_prop_txt, height=210, key="prop_preview_box")
                with st.expander("📋 1-Tap Copy Proposal Text (Mobile Friendly)", expanded=False):
                    st.code(_prop_txt, language="text")
                st.download_button("⬇️ Download Proposal (.txt)", data=_prop_txt.encode("utf-8"), file_name=f"ASM_Proposal_{make_client_slug(_p_client)}.txt", mime="text/plain", width="stretch")

    with col_leads:
        st.markdown("#### 📥 Live Client Bookings & Leads")
        inspect_slug = st.selectbox(
            "Select Client Workspace to Inspect:",
            known_slugs,
            key="portfolio_inspect_slug",
        )
        render_db_key_panel(inspect_slug, "roster")
        @st.cache_data(ttl=120, show_spinner=False)
        def cached_load_leads(workspace_slug: str):
            return safe_load(
                client_id=workspace_slug,
                memory_type="lead_log",
                limit=100,
            )

        c_cap, c_ref = st.columns([3, 1])
        with c_ref:
            if st.button("🔄 Refresh Leads", key="refresh_portfolio_leads", width="stretch"):
                cached_load_leads.clear()

        client_leads, lead_src = cached_load_leads(inspect_slug)
        with c_cap:
            st.caption(
                f"Source: **{lead_src}** • Total Leads for `{inspect_slug}`: **{len(client_leads)}** (cached 2m)"
            )

        if client_leads:
            channel_counts = {}
            for raw_entry in client_leads:
                txt = str(raw_entry)
                m = re.search(r"utm_source=([a-zA-Z0-9_-]+)|Channel:\s*([a-zA-Z0-9_-]+)|via\s+([a-zA-Z0-9_-]+)", txt, re.I)
                ch = next((g for g in m.groups() if g), "direct_storefront").lower() if m else "direct_storefront"
                channel_counts[ch] = channel_counts.get(ch, 0) + 1
            st.markdown("##### 📈 Channel ROI & Lead Attribution")
            st.bar_chart(channel_counts, width="stretch")
        if client_leads:
            for l_idx, lead_item in enumerate(client_leads, start=1):
                with st.container(border=True):
                    _lc1, _lc2 = st.columns([3, 1.2])
                    with _lc1:
                        st.markdown(f"**Lead #{l_idx}**")
                        st.text(str(lead_item))
                    with _lc2:
                        _st_key = f"lead_st_{inspect_slug}_{l_idx}"
                        _new_st = st.selectbox("Pipeline Stage:", ["🆕 New", "📞 Contacted", "✅ Won"], key=_st_key, label_visibility="collapsed")
                        if st.button("Save Status", key=f"btn_{_st_key}", width="stretch"):
                            safe_save(client_id=inspect_slug, memory_type="lead_status_log", content=f"Lead #{l_idx} -> {_new_st} | {str(lead_item)[:120]}", mirror_sheets=False)
                            st.toast(f"Lead #{l_idx} marked {_new_st}")
            safe_lead_rows = []
            for i, x in enumerate(client_leads, start=1):
                cell = str(x).replace('"', "'")
                if cell.startswith(("=", "+", "-", "@")):
                    cell = "'" + cell
                safe_lead_rows.append(f'{i},{inspect_slug},"{cell}"')
            leads_csv = "Lead_Number,Client_ID,Details\n" + "\n".join(safe_lead_rows)
            st.download_button(
                f"⬇️ Export {inspect_slug} Leads (CSV)",
                data=leads_csv.encode("utf-8"),
                file_name=f"{inspect_slug}_leads.csv",
                mime="text/csv",
                key="export_portfolio_leads_csv",
            )
        else:
            st.info(f"No leads recorded yet for `{inspect_slug}`.")

