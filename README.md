# dubizzle-listing-extend-automation

# Dubizzle QA Automation Flow (API + Playwright Hybrid)

## 📌 Overview

This project is a QA automation flow that combines **API automation + UI automation (Playwright)** to validate listing creation and extend-ad functionality in Dubizzle.

It runs multiple categories, creates listings via API, and then validates them through the UI by logging in and extracting the final listing ID from the Extend Ad page.

---

## ⚙️ What I Built

This automation performs the following end-to-end flow:

### 1. API Layer (Backend Trigger)
- Calls Dubizzle bulk listing creation API
- Creates listings per category
- Confirms success using HTTP status codes (200/201)
- Skips UI flow if API fails

---

### 2. UI Automation (Playwright)

After API success:

- Launches browser (non-headless for debugging)
- Applies A/B test cookie:
