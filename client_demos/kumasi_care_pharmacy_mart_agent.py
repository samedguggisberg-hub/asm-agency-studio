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

        st.markdown('<div style="display:flex;align-items:center;justify-content:space-between;background:linear-gradient(90deg,rgba(13,148,136,0.22),rgba(15,23,42,0.92));border:1px solid rgba(20,184,166,0.38);border-radius:14px;padding:10px 16px;margin:8px 0 10px 0;"><div style="display:flex;align-items:center;gap:10px;"><span style="width:10px;height:10px;border-radius:50%;background:#10b981;box-shadow:0 0 8px #10b981;display:inline-block;"></span><span style="font-weight:600;color:#f8fafc;font-size:0.95rem;">Live Online Concierge</span></div><span style="font-size:0.82rem;color:#5eead4;background:rgba(13,148,136,0.18);border:1px solid rgba(45,212,191,0.3);border-radius:999px;padding:3px 10px;">⚡ Avg reply &lt; 2s</span></div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("**Services & Hours**")
            st.text(SERVICES_INFO)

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
    st.text_input("Enter Staff / Owner PIN:", type="password", key="owner_portal_pin")
    if owner_pin_entered:
        if owner_ok:
            if holds_secret_key():
                st.warning("⚠️ This app is using the database MASTER key. That is fine on your own laptop for testing, but never deploy it for a client this way. Use the public key plus the client token made in the studio (see README.md).")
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
