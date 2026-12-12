# 🚀 ASM AI Agency Studio & Live Client Concierge Suite

**Built in Kumasi, Ghana • Serving SMEs & Global Clients**

## Core Modules
- **`asm_agency_studio.py`**: No-code client AI agent builder, shared cloud FAQ/pitch memory, safe syntax-checked code helper, client roster, channel ROI chart, lead status pipeline (`New` / `Contacted` / `Won`), and 1-click proposal generator.
- **`client_demos/kumasi_care_pharmacy_mart_agent.py`**: Live Pro Business Suite demo featuring:
  - **24/7 AI Concierge** with automatic Ghanaian (Asante Twi, Akuapem Twi, Fante, Ga, Ewe, Dagbani, Hausa, Pidgin) & Global (English, French, Spanish, Arabic) language detection.
  - **Hands-Free Voice Input & Male Neural Voice Output** (`whisper-large-v3-turbo` + `edge-tts`).
  - **Interactive GHS Order Cart & WhatsApp Checkout handoff**; includes a prescription & payment receipt Attachments preview uploader with WhatsApp checkout handoff.
  - **PIN-Protected Receptionist & Owner Portal** + **Sales & CSV/Excel Chart Analytics Studio**.
- **`cloud_memory.py` / `global_booking.py` / `multilingual_fallback.py`**: Scoped `anon` + `CLIENT_MEMORY_TOKEN` cloud persistence (Supabase, MySQL, Google Sheets, local JSON fallback) and international WhatsApp/Calendar confirmation actions.

## Quick Setup
1. `pip install -r requirements.txt`
2. Add `STUDIO_MASTER_PIN`, `GROQ_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY`, and `SUPABASE_PUBLIC_KEY` to `.streamlit/secrets.toml`. Configure optional `AGENCY_CONTACT_WHATSAPP` and `AGENCY_CONTACT_EMAIL` values for proposals. Configure the client demo's owner PIN and notification email as `KUMASI_CARE_PHARMACY_MART_PIN` and `KUMASI_CARE_PHARMACY_MART_OWNER_EMAIL` in its deployment secret store; no PIN or private owner address is embedded in the source.
3. Run: `streamlit run asm_agency_studio.py`
