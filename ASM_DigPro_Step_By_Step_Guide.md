# ASM DigPro — Complete System & Step-by-Step User Manual
**Last Synced:** 2026-12-02 11:37 (Single Source of Truth — GitHub + ZIP + Google Drive)

---

## 1. Live System URLs
- **Public Storefront:** https://samedguggisberg-hub.github.io/asm-digpro-store/
- **AI Product Growth Agent:** https://streamlit.app
- **ASM Agency Studio:** https://streamlit.app
- **Selar Checkout Store:** https://selar.com
- **Google Drive Backup Folder:** https://google.com

---

## 2. How to Use Each App Step-by-Step

### App A: ASM DigPro Storefront (`asm_storefront`)
1. **Share Tracked Links:** Append `?utm_source=jiji_ghana`, `?utm_source=whatsapp_status`, or `?utm_source=x_twitter` when sharing your storefront URL so visitors see a custom welcome banner and leads are attributed by channel.
2. **Sell Products:** Customers click **Inside Preview** to inspect highlights and click **Buy Now** to pay on Selar via MTN MoMo, Telecel Cash, or international cards.
3. **Capture Leads:** Free Starter Kit downloads and Custom Request inquiries save automatically to Supabase (`agency_leads`).
4. **Update Catalog:** Edit `C:\Users\LENOVO\asm_storefront\products.json` and run `python C:\Users\LENOVO\sync_all_backups.py`.

### App B: AI Product Growth Agent (`Deploy_Growth_Agent`)
1. Open https://streamlit.app and select a product and target audience (e.g., Kumasi/Accra shop owners or global remote workers).
2. Run live market research to uncover current buyer pain points.
3. Generate **X threads**, **LinkedIn posts**, **WhatsApp Status copy**, and **Jiji Ghana ads** pre-tagged with `?utm_source=...` links.
4. Copy and post 1–2 pieces daily to drive traffic to your storefront.

### App C: ASM Agency Studio (`Deploy_Agency_Studio`)
1. **Tab 1 — Build Client AI Agent:** Enter the client's business name, industry, location, and brand theme -> click **Generate Client AI Agent** -> save the `.py` file into `C:\Users\LENOVO\Deploy_Agency_Studio\client_demos\`.
2. **Tab 2 — Shared Cloud Pitch & FAQ Memory:** Update live FAQs, pricing (Pro Package GHS 2,500), or business hours in Supabase/Google Sheets without editing code.
3. **Tab 3 — Safe Code Self-Upgrader:** Preview and syntax-verify code updates safely.
4. **Tab 4 — Agency Roster & Live Leads:** Select any workspace, click **Refresh Leads**, inspect the **Channel ROI & Lead Attribution** bar chart, and export leads to CSV.

---

## 3. Built Client Demo Agents (`client_demos/`)
- `client_demos/kumasi_care_pharmacy_mart_agent.py` (Deployable Streamlit Client Demo Agent)

---

## 4. How to Deploy Any Client Demo Agent to Streamlit Cloud (`share.streamlit.io`)
1. Open https://streamlit.io -> select repository `samedguggisberg-hub/asm-agency-studio`, branch `main`.
2. Set **Main file path** to `client_demos/<agent_filename>.py` (for example, `client_demos/kumasi_care_pharmacy_mart_agent.py`).
3. Open **Advanced settings -> Secrets**, paste `GROQ_API_KEY`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SERPER_API_KEY`, and click **Deploy**.

---

## 5. How to Sync Everything After Any Change (Zero Update Anomalies)
Run this single command whenever you build a new client agent or update code:
```powershell
python C:\Users\LENOVO\sync_all_backups.py
```
