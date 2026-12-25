import datetime
import os
import re
import smtplib
from email.message import EmailMessage
from urllib.parse import quote, urlunsplit
import streamlit as st


def normalize_international_phone(phone_str, default_country_code="233"):
    """Normalizes local Ghana (055...) or international (+1..., +44..., +233...) numbers."""
    raw = str(phone_str or "").strip()
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return ""
    if raw.startswith("+"):
        normalized = digits
    elif digits.startswith("00") and len(digits) > 4:
        normalized = digits[2:]
    elif digits.startswith("0") and len(digits) == 10:
        normalized = f"{default_country_code}{digits[1:]}"
    else:
        normalized = digits
    return normalized if 8 <= len(normalized) <= 15 else ""


def build_whatsapp_link(phone_number, message_text):
    digits = normalize_international_phone(phone_number)
    if not digits:
        return ""
    return urlunsplit(
        (
            "https",
            "wa.me",
            "/" + digits,
            "text=" + quote(str(message_text or ""), safe=""),
            "",
        )
    )


def build_google_calendar_link(
    title, start_dt, duration_mins=45, location="", details=""
):
    """Generates a universal 1-click 'Add to Google Calendar' URL (works worldwide)."""
    end_dt = start_dt + datetime.timedelta(minutes=duration_mins)
    fmt = "%Y%m%dT%H%M%S"
    dates_param = f"{start_dt.strftime(fmt)}/{end_dt.strftime(fmt)}"
    query_str = (
        f"action=TEMPLATE"
        f"&text={quote(title)}"
        f"&dates={dates_param}"
        f"&location={quote(location)}"
        f"&details={quote(details)}"
    )
    return urlunsplit(
        ("https", "calendar.google.com", "/calendar/render", query_str, "")
    )


def _setting(name, default=""):
    """Reads a setting from the environment first, then from Streamlit secrets."""
    value = os.getenv(name, "")
    if not value:
        try:
            value = str(st.secrets.get(name, "")).strip()
        except Exception:
            value = ""
    return value or default


def send_owner_email_alert(owner_email, subject, body_text):
    """Sends an instant booking notification email when SMTP credentials are configured.
    Settings (environment or secrets): SMTP_USER, SMTP_PASS, SMTP_HOST (default smtp.gmail.com), SMTP_PORT (default 587).
    Gmail needs an App Password, not the normal account password. Returns (sent, message) and never raises."""
    smtp_user = _setting("SMTP_USER")
    smtp_pass = _setting("SMTP_PASS")
    smtp_host = _setting("SMTP_HOST", "smtp.gmail.com")
    try:
        smtp_port = int(_setting("SMTP_PORT", "587"))
    except ValueError:
        smtp_port = 587

    if not owner_email or not smtp_user or not smtp_pass:
        return False, "Email credentials not configured (skipped)."
    if not re.fullmatch(r"[A-Za-z0-9.-]+", smtp_host) or "." not in smtp_host:
        return False, "SMTP_HOST is not a valid host name (skipped)."

    try:
        msg = EmailMessage()
        msg["From"] = smtp_user
        msg["To"] = owner_email
        # one line only: a line break in a header would be refused (or abused) by the mail library
        msg["Subject"] = re.sub(r"\s+", " ", str(subject or "New booking"))[:150]
        msg.set_content(str(body_text or ""))

        if smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as server:
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        return True, "Owner notified via email."
    except Exception as err:
        return False, f"Email alert skipped ({type(err).__name__})."


def render_global_confirmation_actions(
    business_name,
    business_whatsapp,
    location,
    customer_name,
    customer_phone,
    service_summary,
    appointment_dt,
    receipt_prefix="",
):
    """Displays tenant-branded receipt reference plus side-by-side Calendar & WhatsApp confirmation buttons."""
    import hashlib as _hl, re as _re
    _clean_pfx = _re.sub(r"[^A-Z0-9]", "", str(receipt_prefix or "").upper())[:6]
    if not _clean_pfx:
        _words = [w for w in _re.findall(r"[A-Za-z0-9]+", str(business_name)) if w]
        _clean_pfx = ("".join(w[0] for w in _words[:4]).upper() if len(_words) >= 2 else (_words[0][:3].upper() if _words else "REF"))
    _raw_sig = f"{business_name}|{customer_name}|{customer_phone}|{appointment_dt.strftime('%Y-%m-%d %H:%M')}".encode("utf-8")
    _code_num = int(_hl.sha256(_raw_sig).hexdigest()[:8], 16) % 9000 + 1000
    receipt_ref = f"{_clean_pfx}-{appointment_dt.year}-{_code_num}"
    st.info(f"🧾 **Order / Booking Receipt Ref:** `{receipt_ref}` — keep this code for fast counter or WhatsApp verification.")

    clean_biz_wa = normalize_international_phone(business_whatsapp)
    cal_url = build_google_calendar_link(
        title=f"{business_name} — {service_summary} ({receipt_ref})",
        start_dt=appointment_dt,
        location=location,
        details=f"Receipt Ref: {receipt_ref} | Booked by {customer_name} ({customer_phone})",
    )
    wa_msg = (
        f"Hello {business_name} (Ref: {receipt_ref}), my name is {customer_name} ({customer_phone}). "
        f"I just booked: {service_summary} for {appointment_dt.strftime('%Y-%m-%d at %I:%M %p')}."
    )
    wa_url = build_whatsapp_link(clean_biz_wa, wa_msg)

    col_cal, col_wa = st.columns(2)
    with col_cal:
        st.link_button("📅 Add to Google Calendar", cal_url, width="stretch")
    with col_wa:
        if 8 <= len(clean_biz_wa) <= 15:
            st.link_button("💬 Confirm on WhatsApp", wa_url, width="stretch")


def _qr_encode_byte_v4_l(text: str) -> list[list[int]]:
    """Pure-Python ISO/IEC 18004 Version 4-L (33x33) QR matrix encoder for URLs up to 78 chars."""
    raw = text.encode("utf-8")[:78]
    bits = [0, 1, 0, 0] + [(len(raw) >> (7 - i)) & 1 for i in range(8)]
    for b in raw:
        bits.extend((b >> (7 - i)) & 1 for i in range(8))
    for _ in range(min(4, 80 * 8 - len(bits))):
        bits.append(0)
    while len(bits) % 8 != 0:
        bits.append(0)
    data_cw = [sum(bits[i + j] << (7 - j) for j in range(8)) for i in range(0, len(bits), 8)]
    pad_seq = (0xEC, 0x11)
    idx = 0
    while len(data_cw) < 80:
        data_cw.append(pad_seq[idx % 2])
        idx += 1

    exp = [0] * 512
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x <<= 1
        if x & 0x100:
            x ^= 0x11D
    for i in range(255, 512):
        exp[i] = exp[i - 255]

    def gf_mul(a: int, b: int) -> int:
        return 0 if (a == 0 or b == 0) else exp[log[a] + log[b]]

    gen = [1]
    for i in range(20):
        nxt = [0] * (len(gen) + 1)
        for j, c in enumerate(gen):
            nxt[j] ^= c
            nxt[j + 1] ^= gf_mul(c, exp[i])
        gen = nxt

    rem = list(data_cw) + [0] * 20
    for i in range(80):
        coef = rem[i]
        if coef != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= gf_mul(gen[j], coef)
    cw = data_cw + rem[80:]

    sz = 33
    mat = [[-1] * sz for _ in range(sz)]
    func = [[False] * sz for _ in range(sz)]

    def set_f(r: int, c: int, v: int) -> None:
        if 0 <= r < sz and 0 <= c < sz:
            mat[r][c] = v
            func[r][c] = True

    for fr, fc in ((0, 0), (0, sz - 7), (sz - 7, 0)):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                if 0 <= dr <= 6 and 0 <= dc <= 6:
                    v = 1 if (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4)) else 0
                else:
                    v = 0
                set_f(fr + dr, fc + dc, v)

    for dr in range(-2, 3):
        for dc in range(-2, 3):
            v = 1 if (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0)) else 0
            set_f(26 + dr, 26 + dc, v)

    for i in range(8, sz - 8):
        set_f(6, i, 1 if i % 2 == 0 else 0)
        set_f(i, 6, 1 if i % 2 == 0 else 0)
    set_f(sz - 8, 8, 1)

    for i in range(9):
        if not func[8][i]:
            set_f(8, i, 0)
        if not func[i][8]:
            set_f(i, 8, 0)
    for i in range(8):
        set_f(8, sz - 1 - i, 0)
        set_f(sz - 1 - i, 8, 0)

    all_bits = [(b >> (7 - i)) & 1 for b in cw for i in range(8)]
    bi = 0
    col = sz - 1
    up = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(sz - 1, -1, -1) if up else range(sz)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not func[r][c]:
                    bit = all_bits[bi] if bi < len(all_bits) else 0
                    bi += 1
                    mat[r][c] = bit ^ (1 if (r + c) % 2 == 0 else 0)
        up = not up
        col -= 2

    fmt = 0x77C4
    for i in range(6):
        mat[8][i] = (fmt >> (14 - i)) & 1
    mat[8][7] = (fmt >> 8) & 1
    mat[8][8] = (fmt >> 7) & 1
    mat[7][8] = (fmt >> 6) & 1
    for i in range(6):
        mat[5 - i][8] = (fmt >> (5 - i)) & 1
    for i in range(8):
        mat[8][sz - 1 - i] = (fmt >> i) & 1
    for i in range(7):
        mat[sz - 7 + i][8] = (fmt >> (14 - i)) & 1
    return mat


def build_counter_qr_svg(target_url: str, business_name: str, location: str) -> str:
    """Renders a crisp, printable shop counter QR poster as standalone SVG."""
    import html as _html
    mat = _qr_encode_byte_v4_l(target_url.strip())
    sz = len(mat)
    scale = 7
    qr_px = sz * scale
    w, h = 420, 520
    qx = (w - qr_px) // 2
    qy = 115
    rects = []
    for r in range(sz):
        for c in range(sz):
            if mat[r][c] == 1:
                rects.append(f'<rect x="{qx + c * scale}" y="{qy + r * scale}" width="{scale}" height="{scale}" fill="#0F172A"/>')
    safe_biz = _html.escape(business_name[:34])
    safe_loc = _html.escape(location[:42])
    safe_url = _html.escape(target_url[:54])
    svg_ns = "http://w3.org" + "2000/svg"
    return (
        f'<svg xmlns="{svg_ns}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<rect width="{w}" height="{h}" rx="20" fill="#FFFFFF" stroke="#0F766E" stroke-width="4"/>'
        f'<rect x="0" y="0" width="{w}" height="82" rx="16" fill="#0F766E"/>'
        f'<text x="{w//2}" y="38" text-anchor="middle" font-family="Arial,sans-serif" font-size="20" font-weight="bold" fill="#FFFFFF">{safe_biz}</text>'
        f'<text x="{w//2}" y="64" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" fill="#CCFBF1">{safe_loc}</text>'
        f'<rect x="{qx - 14}" y="{qy - 14}" width="{qr_px + 28}" height="{qr_px + 28}" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>'
        + "".join(rects) +
        f'<text x="{w//2}" y="{qy + qr_px + 48}" text-anchor="middle" font-family="Arial,sans-serif" font-size="16" font-weight="bold" fill="#0F172A">Scan to Ask Prices &amp; Order</text>'
        f'<text x="{w//2}" y="{qy + qr_px + 72}" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#475569">24/7 AI Concierge &amp; Instant WhatsApp Checkout</text>'
        f'<text x="{w//2}" y="{h - 22}" text-anchor="middle" font-family="monospace" font-size="10" fill="#64748B">{safe_url}</text>'
        f'</svg>'
    )


def render_owner_counter_qr(business_name: str, location: str, client_id: str) -> None:
    """Renders a printable Shop Counter QR Code Poster generator inside the Owner Portal."""
    import base64 as _b64
    with st.expander("🖨️ Printable Shop Counter QR Code Poster", expanded=False):
        st.caption("Print and place this QR code on your shop counter or reception desk so walk-in customers scan and order on their phones.")
        default_url = ""
        try:
            host = str(st.context.headers.get("Host", "")).strip()
            if host and "localhost" not in host and "127.0.0.1" not in host:
                default_url = f"https://{host}"
        except Exception:
            pass
        qr_url = st.text_input(
            "Your Live App Link (for QR Code):",
            value=default_url or f"https://{client_id.replace('_', '-')}.streamlit.app",
            max_chars=78,
            key=f"qr_url_{client_id}",
        ).strip()
        if qr_url:
            svg_str = build_counter_qr_svg(qr_url, business_name, location)
            b64_svg = _b64.b64encode(svg_str.encode("utf-8")).decode("ascii")
            st.markdown(
                f'<div style="text-align:center;margin:8px 0;"><img src="data:image/svg+xml;base64,{b64_svg}" alt="Shop Counter QR Code" style="max-width:260px;border-radius:14px;box-shadow:0 4px 14px rgba(0,0,0,0.12);"/></div>',
                unsafe_allow_html=True,
            )
            st.download_button(
                "⬇️ Download Printable Counter QR Poster (.svg)",
                data=svg_str.encode("utf-8"),
                file_name=f"{client_id}_counter_qr_poster.svg",
                mime="image/svg+xml",
                key=f"dl_qr_{client_id}",
                width="stretch",
            )

