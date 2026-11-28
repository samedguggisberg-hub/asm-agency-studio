# 🏢 ASM Agency Studio — Client Leads & Delivery Operations

A full-stack Streamlit workspace for managing custom spreadsheet, web, and AI automation client inquiries, proposals, and project milestones.

---

## ✨ Key Capabilities
- **Client Lead Intake & Pipeline:** Captures custom template and AI automation requests with budget tracking (`GHS` / `USD`) and status updates (`New`, `In Progress`, `Completed`).
- **Project & Deliverable Tracker:** Tracks client deliverables, deadlines, payment status, and completion progress (`0–100%`).
- **Cloud Sync (`Google Sheets` + `Supabase`):** Syncs records cleanly with `Agency Leads` / `Agency Projects` tabs in Google Sheets and `agency_leads` / `agency_projects` tables in Supabase.
- **Self-Healing Diagnostics (`🩺 Auto-Debug & Health`):** One-click sidebar check that validates API keys, repairs Row 1 sheet headers automatically, and tests Supabase REST connectivity.

## 🚀 Local Setup & Run
```bash
pip install -r requirements.txt
streamlit run asm_agency_studio.py
```

## 🔐 Required Secrets (`.streamlit/secrets.toml`)
- `GROQ_API_KEY`
- `GOOGLE_SHEET_ID` & `[gcp_service_account]`
- `SUPABASE_URL` & `SUPABASE_KEY`