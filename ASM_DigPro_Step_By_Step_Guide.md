# ASM DigPro — Complete System & Step-by-Step User Manual
**Status:** Legacy operating guide updated for the repaired application bundle. Confirm each actual deployment URL and branch before publishing.

---

## 1. Deployment URLs
The generic `github.io` and `streamlit.app` URLs in the original guide were placeholders,
not working deployment URLs. Use the actual URLs configured for your GitHub Pages and
Streamlit deployments before sharing links.

---

## 2. How to Use Each App Step-by-Step

### App A: ASM DigPro Storefront (`asm_storefront`)
1. **Share Tracked Links:** Append `?utm_source=jiji_ghana`, `?utm_source=whatsapp_status`, or `?utm_source=x_twitter` when sharing your storefront URL so visitors see a custom welcome banner and leads are attributed by channel.
2. **Sell Products:** Customers click **Inside Preview** to inspect highlights and click **Buy Now** to pay on Selar via MTN MoMo, Telecel Cash, or international Visa/Mastercard.
3. **Capture Leads:** Free Starter Kit downloads and Custom Request inquiries save to Supabase (`agency_leads`) only after the Edge Function is deployed and its `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and `STOREFRONT_ORIGIN` secrets are configured. Follow `asm_storefront/README.md`.
4. **Update Catalog:** Edit `C:\Users\LENOVO\asm_storefront\products.json` and run `python C:\Users\LENOVO\sync_all_backups.py`.

### App B: AI Product Growth Agent (`Deploy_Growth_Agent`)
1. Open the configured Growth Agent deployment and choose a product and target audience (e.g., Kumasi/Accra shop owners or global remote professionals).
2. Run live market research to pull current buyer pain points.
3. Generate **X threads**, **LinkedIn posts**, **WhatsApp Status copy**, **Facebook copy**, or an **SEO blog outline** with UTM-tagged links.
4. Copy and publish the reviewed campaign to drive targeted traffic to the URL you entered.

### App C: ASM Agency Studio (`Deploy_Agency_Studio`)
1. **Tab 1 — Build Client AI Agent:** Enter the paying client's business name, industry, location, and brand color theme -> click **Generate Client AI Agent** -> download the `.py` file into `C:\Users\LENOVO\Deploy_Agency_Studio\client_demos\`.
2. **Tab 2 — Shared Cloud Pitch & FAQ Memory:** Update live FAQs, pricing (e.g., Pro Package GHS 2,500), or business hours in Supabase/Google Sheets without editing code.
3. **Tab 3 — Safe Code Self-Upgrader:** Preview and syntax-verify code updates safely.
4. **Tab 4 — Agency Roster & Live Leads:** Select any workspace, click **Refresh Leads**, inspect the **Channel ROI & Lead Attribution** bar chart, and export leads to CSV.

The client demo owner portal requires `KUMASI_CARE_PHARMACY_MART_PIN` in deployment
secrets. Set `KUMASI_CARE_PHARMACY_MART_OWNER_EMAIL` for owner notifications. The demo
does not upload or deliver attachments; visitors should use the business's direct
WhatsApp channel for files.

---

## 3. Built Client Demo Agents (`client_demos/`)
- `client_demos/cloud_memory.py`
- `client_demos/global_booking.py`
- `client_demos/kumasi_care_pharmacy_mart_agent.py`

---

## 4. Safe Backup and Publishing
Review the changed files and run their tests before creating a versioned backup. Do not
run an unreviewed sync script that may push branches, overwrite archives, or expose
secrets. Keep deployment credentials in environment variables or the provider's secret
store, and exclude secret files, caches, and generated user data from archives.
