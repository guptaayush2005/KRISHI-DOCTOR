# FARMER_PLATFORM_REPORT — Farmer, Expert & Admin Ecosystem

**Date:** `2026-12-28`

| Feature | Status | Evidence / Notes |
| --- | --- | --- |
| Farmer Dashboard, Scan History, PDF Reports, Compare | **COMPLETED** | Live on Vercel & TiDB (`DashboardPage`, `ResultPage`, `ComparePage`) |
| Dynamic `19`-Crop Showcase & `77`-Crop Registry UI | **COMPLETED** | `HomePage.jsx` live (`b74873a`); `GlobalCropsPage.jsx` 4-capability matrix ready locally |
| Live Mandi Rates (`data.gov.in` Agmarknet) | **COMPLETED** | `MandiAndSchemesPage.jsx` live |
| Govt Schemes & Sahayata Kendra | **COMPLETED** | `GovtHelpCenterPage.jsx`, `SchemesPage.jsx` live |
| Nearby Seed & Fertilizer Stores | **COMPLETED** | `NearbyStoresPage.jsx` live |
| Weather (`Open-Meteo` → `Nominatim + wttr.in` fallback) | **COMPLETED** | Live verified on `CHANDAULI` (`cb0047f`) |
| Farmer Community Q&A + Moderation | **COMPLETED** | `CommunityPage.jsx` live |
| Live Expert Network (Register / Approve / Chat) | **PARTIALLY COMPLETED** | End-to-end backend/UI built; real verified experts awaiting onboarding; Razorpay live payments disabled |
| Soil Health Calculator & Crop Monitoring | **COMPLETED** | Rule-based lab input analyzer (never pretends photo measures soil!) |
| Voice Assistant & `17` Languages (`as` + `ur` RTL) | **PARTIALLY COMPLETED** | Web complete & tested; native `BHO/AS/OR` TTS requires cloud provider (e.g., Bhashini) & physical device QA |
| WhatsApp Notifications | **NOT STARTED** | Requires Meta Business API approval |
