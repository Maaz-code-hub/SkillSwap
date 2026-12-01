# Prompt History Logbook — MuhammadMaaz Kole (MK)

- **Teammate:** MuhammadMaaz Kole (`MK`)
- **Role Tags:** `Principal Architect` · `Full-Stack Lead` · `AI Systems & Backend`
- **Project:** SkillSwap Street: AI Co-Founder for Neighborhood Micro-Businesses

---

## Log Format

| Entry | Timestamp | Sprint / Task Title | Status |
| :--- | :--- | :--- | :--- |
| #01 | 2026-12-01 20:04 | Master Prompt — Initial Architecture, Full-Stack Build & E2E Verification | Verified & Passing |
| #02 | 2026-12-01 21:33 | IG-Styled 2-Sided Social Platform & Friction Eliminations | Verified & Passing |
| #03 | 2026-12-01 21:46 | Remove Seeded Student Profiles (User-Created Only) | Verified & Passing |
| #04 | 2026-12-01 21:59 | Filter Main IG Feed to Open Opportunities Only | Verified & Passing |
| #05 | 2026-12-01 22:06 | Complete 6-Stage Closed-Loop Refactor & QA Verification | Verified & Passing |
| #06 | 2026-12-01 22:25 | Master Build: OTP Auth, IG Feed, Personal DMs, AI Agreements, Dual Digital Signatures & Project Handover | Verified & Passing |
| #07 | 2026-12-01 22:42 | Add .gitignore, Initialize Git Repo & Push to GitHub | Committed Locally (Auth Needed for Push) |

---

## [2026-12-01 20:04] | Entry #01 — Master Prompt: SkillSwap Street Prototype Build

- **Prompt Used:**
```text
You are an autonomous full-stack principal engineer and AI systems architect. Your task is to design, scaffold, build, seed, and end-to-end test the complete working prototype for **"SkillSwap Street: AI Co-Founder for Neighborhood Micro-Businesses"** in a continuous autonomous loop until all verification tests pass with zero errors.

=====================================================================
1. MANDATORY PROMPT HISTORY & AUDIT TRAIL PROTOCOL (STRICT RULE)
=====================================================================
Before writing or modifying ANY application code, create and maintain a `Prompt History/` directory in the project root containing three structured markdown logbooks for the team:
- `Prompt History/MK.md` (MuhammadMaaz Kole)
- `Prompt History/RJ.md` (Rashmi Jiddi)
- `Prompt History/AK.md` (Mohammed Arsh Kotwal)

LOGGING RULES:
1. Initialize all three files immediately with a clean header, teammate role tags, and a structured Markdown log table/entry format:
   `## [YYYY-MM-DD HH:MM] | Sprint/Task Title`
   - **Prompt Used:** (Exact verbatim prompt or instruction executed)
   - **Files Created/Modified:** (List of files touched)
   - **Outcome & Verification:** (Build/test status)
2. Log THIS initial Master Prompt as Entry #01 inside `Prompt History/MK.md`.
3. Create a reusable rule file (`.cursorrules` / `.antigravityrules` / `PROMPT_LOGGING_GUIDE.md`) in the root directory instructing any AI coding assistant used by MK, RJ, or AK to automatically append their exact prompt and diff summary to their respective `.md` file (`MK.md`, `RJ.md`, or `AK.md`) on every subsequent turn.

=====================================================================
2. TECH STACK & ZERO-FRICTION ARCHITECTURE
=====================================================================
Lock the stack to fast, zero-config tools so the prototype runs locally with a single command:
- **Frontend:** React (Vite) + Tailwind CSS + Lucide Icons (Mobile-first responsive design with a bold, high-contrast "Street-to-Digital" UI).
- **Backend:** Python FastAPI (clean REST API with automatic Swagger docs at `/docs`) + SQLite (`skillswap.db` via SQLAlchemy/aiosqlite—zero external DB setup required).
- **AI Engine:** Groq API (`llama-3.3-70b-versatile` & `llama-3.2-11b-vision-preview` via `GROQ_API_KEY` in `.env`) WITH a deterministic **Smart Fallback / Demo Mode** so every AI feature works seamlessly even if `GROQ_API_KEY` is missing or rate-limited during live judging.
- **Single-Command Runner:** Provide a root `start.sh` (and `package.json` concurrently script) that installs dependencies, seeds the database, and launches both FastAPI (`:8000`) and Vite (`:5173`).

=====================================================================
3. CORE PRODUCT WORKFLOWS & FEATURES TO BUILD
=====================================================================
Build a complete, interactive 2-sided platform bridging local neighborhood vendors around KLS GIT / Belagavi with 2-student rescue squads:

A. **Vendor Intake & AI Audit Engine ("30-Second Shop Rescue"):**
   - Allows a student or vendor to upload a shopfront/handwritten menu photo OR paste/record a multilingual voice transcript (Kannada, Hindi, Marathi, English).
   - **AI Audit Output:** Generates a structured JSON "Digital Blind-Spot Audit" (visibility score `/100`, missing digital assets, estimated weekly revenue uplift) and automatically creates a **"48-Hour Campus Rescue Sprint"** card.

B. **Live Campus Sprint Bounty Board:**
   - Displays open, claimed, and launched 48-hour rescue sprints with tags (e.g., *WhatsApp Catalog*, *QR Digital Menu*, *UPI Promo Kit*, *Google Maps SEO*).
   - 2-student squads (e.g., MK + RJ, or AK + MK) can claim a sprint with one click, triggering a live **48-Hour Countdown Timer** and an interactive sprint checklist.

C. **Instant AI Storefront & QR Generator (Live Deliverable Preview):**
   - For every sprint, the AI auto-scaffolds a **live, hosted mobile storefront preview** (`/shop/:slug`) tailored to that vendor—complete with categorized items, prices in ₹, regional language toggle (English / ಕನ್ನಡ / हिंदी), direct **WhatsApp One-Tap Order builder**, UPI QR payment modal, and a downloadable/printable **Shop QR Poster**.

D. **Proof-of-Impact Student Portfolio & Leaderboard:**
   - Once a sprint is marked "Launched," students receive a **Verified Campus Impact Badge** linked to their squad profile, tracking total local businesses digitized, live customer clicks, and college experiential credits.

=====================================================================
4. REALISTIC SYNTHETIC SEED DATA (`backend/seed.py`)
=====================================================================
Automatically populate SQLite on first startup with 8 hyper-realistic local businesses around Udyambag / Belagavi (e.g., *Annapurna Mess & Tiffin*, *Guruprasad Xerox & Spiral Binding*, *Sai Krupa Tailors*, *Gokul Chai & Poha Corner*, *Shree Ganesh Cycle & EV Repair*, etc.) across `Open`, `In Progress (48h Sprint)`, and `Launched` states, plus pre-configured student squad profiles for MK, RJ, and AK.

=====================================================================
5. AUTONOMOUS VERIFICATION & EXIT CRITERIA
=====================================================================
Do NOT stop until you have executed and passed all checks below:
1. Verify `Prompt History/MK.md`, `Prompt History/RJ.md`, and `Prompt History/AK.md` exist and `MK.md` contains the logged Master Prompt.
2. Run `backend/seed.py` and verify SQLite tables and records are populated cleanly.
3. Start the FastAPI backend and run an automated `pytest` suite testing:
   - `GET /api/sprints` (returns seeded sprints)
   - `POST /api/audit` (ingests sample vendor text/image payload and returns structured audit + new sprint)
   - `POST /api/sprints/{id}/claim` and `POST /api/sprints/{id}/complete`
   - `GET /api/shops/{slug}` (returns generated mobile storefront data)
4. Start the React frontend, run a headless browser/Playwright check (or curl + build check `npm run build`) verifying zero console errors, zero broken routes, and working end-to-end UI rendering.
5. Update `Prompt History/MK.md` with the final build & test verification summary before concluding.
```
- **Files Created/Modified:**
  - `Prompt History/MK.md`
  - `Prompt History/RJ.md`
  - `Prompt History/AK.md`
  - `.cursorrules`, `.antigravityrules`, `PROMPT_LOGGING_GUIDE.md`
  - `.env.example`, `.gitignore`, `pytest.ini`, `package.json`, `start.sh`, `README.md`
  - `backend/requirements.txt`, `backend/__init__.py`, `backend/database.py`, `backend/models.py`, `backend/schemas.py`, `backend/ai_engine.py`, `backend/seed.py`, `backend/main.py`, `backend/tests/test_api.py`
  - `frontend/package.json`, `frontend/index.html`, `frontend/vite.config.js`, `frontend/tailwind.config.js`, `frontend/postcss.config.js`, `frontend/src/index.css`, `frontend/src/main.jsx`, `frontend/src/App.jsx`, `frontend/src/api/client.js`
  - `frontend/src/components/Navbar.jsx`, `frontend/src/components/SprintBoard.jsx`, `frontend/src/components/AuditPage.jsx`, `frontend/src/components/StorefrontPage.jsx`, `frontend/src/components/SquadLeaderboard.jsx`, `frontend/src/components/QrPosterModal.jsx`
- **Outcome & Verification:**
  - **Prompt History:** Verified `MK.md`, `RJ.md`, and `AK.md` exist with Entry #01 logged in `MK.md` and reusable assistant rules in `.cursorrules`, `.antigravityrules`, and `PROMPT_LOGGING_GUIDE.md`.
  - **Database Seeding:** `.venv/bin/python -m backend.seed` populated SQLite (`backend/skillswap.db`) with 8 Udyambag/Belagavi vendors (`Annapurna Mess & Tiffin`, `Guruprasad Xerox & Spiral Binding`, `Sai Krupa Tailors`, `Gokul Chai & Poha Corner`, `Shree Ganesh Cycle & EV Repair`, `Mahalaxmi Homemade Pickles & Papad`, `Belagavi Kunda & Cold Milk Bar`, `Vidyapeeth Book Depot & Lab Manuals`) and 3 student squad profiles (`MK`, `RJ`, `AK`).
  - **Backend Pytest Suite:** `.venv/bin/pytest -v` passed **4/4 tests** covering `/api/health`, `/api/sprints`, `/api/audit`, `/api/sprints/{id}/claim`, `/api/sprints/{id}/checklist`, `/api/sprints/{id}/complete`, `/api/shops/{slug}`, `/api/shops/{slug}/track-order`, and `/api/squads`.
  - **Frontend Production Build:** `npm --prefix frontend run build` succeeded in 2.92s (1584 modules transformed, zero errors).
  - **Live E2E Server & Proxy Verification:** Verified live FastAPI (`:8000`) and Vite (`:5173`) returning HTTP 200 across `/`, `/audit`, `/shop/annapurna-mess-tiffin`, `/squads`, `/docs`, and proxied `/api/*` endpoints.

---

## [2026-12-01 21:33] | Entry #02 — IG-Styled 2-Sided Social Platform & Friction Eliminations

- **Prompt Used:**
```text
I need it like a social media platform liek Insta
The vendor n Student login and create a profile 

A Vendor posts in the app all the students will see the post 
Each post will have 2 3 imgs of the reqd sol n a description 
Inside Despriction it will have additional Docs link which will contains the reqd.md n Vendors Voice note n AI notes for the sol

Similarly students can also posts saying that this is my sytem(Solution) And the interested Vendor can contact him n use it or modify it based on the requirements

Pleasse provide me the Problems in this sol n its sol
---
Ok implement the IG styled Interface n emiminate the Given probls
```
- **Files Created/Modified:**
  - `backend/models.py` — Added `UserProfile`, `SocialPost`, `PostComment`, and `AdoptionRequest` ORM models
  - `backend/schemas.py` — Added Pydantic schemas for profiles, auth, media uploads, dual social feed posts, comments, and system adoption
  - `backend/ai_engine.py` — Added `generate_reqd_md()` auto-compiler and `mask_phone()` privacy shield
  - `backend/media_gen.py` — Created lightweight local SVG carousel generator (`backend/uploads/demo/`)
  - `backend/seed.py` — Seeded 12+ vendor/student profiles, 9 vendor request IG posts, and 4 student system showcase posts
  - `backend/main.py` — Mounted `/uploads` static media, added `/api/auth/login`, `/api/profiles`, `/api/media/upload`, `/api/posts`, `/api/posts/vendor-request`, `/api/posts/student-system`, `/api/posts/{id}/like`, `/api/posts/{id}/comments`, and `/api/posts/{id}/adopt`
  - `backend/tests/test_api.py` — Added `test_ig_social_feed_auth_media_and_adopt_flow`
  - `frontend/vite.config.js`, `frontend/src/api/client.js`, `frontend/src/App.jsx`, `frontend/src/components/Navbar.jsx`
  - `frontend/src/components/FeedPage.jsx`, `frontend/src/components/SocialPostCard.jsx`, `frontend/src/components/AuthModal.jsx`, `frontend/src/components/AdoptSystemModal.jsx`, `frontend/src/components/CreatePostPage.jsx`, `frontend/src/components/ProfilePage.jsx`
- **Outcome & Verification:**
  - **Backend Pytest Suite:** `.venv/bin/pytest -v` passed **5/5 tests** (including IG feed, auth, media upload, privacy gating, and 1-click Adopt & Customize).
  - **Frontend Production Build:** `npm --prefix frontend run build` succeeded in 1.39s (`1590 modules transformed`, zero errors).
  - **Live E2E Server & Proxy Verification:** Verified HTTP 200 across `/`, `/sprints`, `/create`, `/profile/maaz_mk`, `/profile/annapurna_mess_tiffin`, `/audit`, `/shop/annapurna-mess-tiffin`, `/squads`, `/api/posts`, `/api/profiles`, and `/uploads/demo/annapurna-mess-tiffin-1.svg`.

---

## [2026-12-01 21:46] | Entry #03 — Remove Seeded Student Profiles (User-Created Only)

- **Prompt Used:**
```text
Do not create any profils for students 
I will create it
```
- **Files Created/Modified:**
  - `backend/seed.py` — Removed pre-seeded student `UserProfile`s (`maaz_mk`, `rashmi_rj`, `arsh_ak`) and seeded `student_system` posts; kept only the 8 seeded Belagavi vendors & their `vendor_request` posts
  - `backend/main.py` — Updated `POST /api/auth/login` so user-created student profiles dynamically generate a unique `squad_code` and `StudentSquad` record
  - `backend/tests/test_api.py` — Updated `test_ig_social_feed_auth_media_and_adopt_flow` to assert `0` pre-created student profiles and test dynamic student creation
  - `frontend/src/App.jsx`, `frontend/src/components/Navbar.jsx`, `frontend/src/components/AuthModal.jsx`, `frontend/src/components/FeedPage.jsx`, `frontend/src/components/SocialPostCard.jsx`, `frontend/src/components/CreatePostPage.jsx`, `frontend/src/components/ProfilePage.jsx` — Removed default `maaz_mk` auto-login/fallback; defaults cleanly to `Login / Sign Up` and prompts users to create their own Student Profile
- **Outcome & Verification:**
  - **SQLite State:** Reset & re-seeded `backend/skillswap.db` (`Students: 0 | Vendors: 8 | VendorPosts: 8 | StudentPosts: 0`).
  - **Backend Pytest Suite:** `.venv/bin/pytest -v` passed **5/5 tests**.
  - **Frontend Production Build:** `npm --prefix frontend run build` succeeded in 1.41s (`1590 modules transformed`, zero errors).

---

## [2026-12-01 21:59] | Entry #04 — Filter Main IG Feed to Open Opportunities Only

- **Prompt Used:**
```text
I should not see the Launched live in my feed

I must only see open oportunuties
```
- **Files Created/Modified:**
  - `backend/main.py` — Updated `GET /api/posts` (`list_posts`) with `sprint_status` filtering and defaulted main `vendor_request` feed (`author_handle is None`) to `Sprint.status == "open"` only
  - `frontend/src/api/client.js` — Added `sprintStatus` query parameter support in `api.listPosts`
  - `frontend/src/components/FeedPage.jsx` — Passed `sprintStatus: 'open'` for `Shop Requests` tab and updated tab copy + claim toast
  - `backend/tests/test_api.py` — Updated `test_ig_social_feed_auth_media_and_adopt_flow` to assert main feed returns only `open` posts and hides claimed/`launched` ones
- **Outcome & Verification:**
  - **Backend Pytest Suite:** `.venv/bin/pytest -v` passed **5/5 tests**.
  - **Frontend Production Build:** `npm --prefix frontend run build` succeeded in 1.87s (`1590 modules transformed`, zero errors).
  - **Live DB Verification:** `GET /api/posts?post_type=vendor_request` returned strictly `{'open'}` posts (`Sai Krupa Tailors`), hiding all `in_progress` and `launched` sprints.

---

## [2026-12-01 22:06] | Entry #05 — Complete 6-Stage Closed-Loop Refactor & QA Verification

- **Author:** MuhammadMaaz Kole (`MK`)
- **Flow/Feature:** Complete 6-Stage Closed-Loop Architecture (Preview Audit Packet, Dual-Path Dispatch, Storefront Editor, `pending_verification` + Vendor Sign-Off, Before/After Visibility Score Deltas, Owner-Gated Profiles)
- **Prompt/Instruction:**
```text
You are an autonomous Principal Full-Stack Engineer, AI Systems Architect, and QA Automation Lead. Refactor and/or build the complete, working end-to-end platform for "SkillSwap Street: AI Co-Founder for Neighborhood Micro-Businesses" in a continuous autonomous loop until every build, API, database, state-machine, and UI test passes with zero errors.
(Full 6-Stage Closed-Loop Specification: Account/Squad Init -> Preview Audit & Dual-Path Dispatch -> Discovery & 48h Build -> Completion Proof, Vendor Sign-Off & Badge Minting -> Student System Showcase & 1-Click Adopt -> Live Storefront, WhatsApp Ordering, QR/UPI Kit & Impact Leaderboard)
```
- **Files Touched:**
  - `backend/models.py` — Added `Vendor.initial_visibility_score` and `Sprint` proof/verification fields (`proof_note`, `proof_photo_url`, `verified_by_handle`, `pending_verification` state)
  - `backend/schemas.py` — Added `preview_only` to `AuditRequest`, full preview packet fields to `AuditResponse`, `VerifySprintRequest`, `UpdateStorefrontRequest`, `claim_immediately` on `CreateVendorPostRequest`, and `stats`/`badges`/`phone_raw` on `UserProfileOut`
  - `backend/seed.py` — Added `initial_visibility_score` seeding for Before/After deltas
  - `backend/main.py` — Added `_ensure_sqlite_columns()` SQLite migration, `preview_only` support on `POST /api/audit`, `PATCH /api/shops/{slug}`, `pending_verification` -> `POST /api/sprints/{id}/verify` state machine, dual-path `claim_immediately` dispatch on `POST /api/posts/vendor-request`, and enriched `GET /api/profiles/{handle}`
  - `backend/tests/test_api.py` — Expanded automated `pytest` coverage across preview audit, storefront `PATCH`, `complete` -> `pending_verification` -> `verify` -> `launched`, `claim_immediately`, and owner/viewer profile privacy
  - `frontend/src/api/client.js`, `frontend/src/App.jsx`, `frontend/src/components/CreatePostPage.jsx`, `frontend/src/components/AuditPage.jsx`, `frontend/src/components/SprintBoard.jsx`, `frontend/src/components/ProfilePage.jsx`, `frontend/src/components/StorefrontPage.jsx`, `frontend/src/components/SquadLeaderboard.jsx`
- **Verification Result:**
  - **Database Migration & Seed:** `_ensure_sqlite_columns()` + `.venv/bin/python -m backend.seed` succeeded (`total_vendors: 8`, `total_sprints: 8`, `total_posts: 8`).
  - **Backend Pytest Suite:** `.venv/bin/pytest -v` passed **5/5 tests** in 2.72s.
  - **Frontend Production Build:** `npm --prefix frontend run build` succeeded in 3.18s (`1590 modules transformed`, zero errors).

---

## [2026-12-01 22:25] | Entry #06 — Master Build: OTP Auth, IG Feed, Personal DMs, AI Agreements, Dual Digital Signatures & Project Handover

- **Timestamp:** 2026-12-01 22:25
- **Author:** MuhammadMaaz Kole (`MK`)
- **Workflow Stage:** Full End-to-End Platform (Mobile + Demo OTP Auth, Case 1 & Case 2 IG Feed, Save & Show Interest, 1-on-1 DMs & Term Proposals, AI Legal Agreements + Dual Canvas Digital Signatures, Active Project Workspace & Post Completion)
- **Prompt/Instruction:**
```text
You are an autonomous Principal Full-Stack Engineer, AI Systems Architect, and QA Automation Engineer. Build and verify the complete, working end-to-end web application for "SkillSwap Street" in a continuous autonomous loop until every backend, database, state-machine, and frontend build/UI test passes with zero errors.
(Includes: Prompt History MK/RJ/AK + PROMPT_LOGGING_GUIDE.md; Mobile + Demo OTP 1234 session auth; Rich dummy data across Vendors, MK/RJ/AK Students, Case 1 & Case 2 posts, Saved posts, DM threads, Agreements & Projects; Save/Bookmark + Show Interest -> DM thread; Case 1 Offer Accept/Reject & Case 2 Modification Propose/Accept; AI Legal & Scope Agreement + Dual HTML5 Canvas Digital Signatures with SHA-256 hash; Project Handover Workspace & Post Completion)
```
- **Files Created/Modified:**
  - `PROMPT_LOGGING_GUIDE.md` — Standardized structured entry template (`Timestamp`, `Author`, `Workflow Stage`, `Prompt/Instruction`, `Files Created/Modified`, `Test/Verification Result`)
  - `backend/models.py` — Added `SessionToken`, `SavedPost`, `PostInterest`, `DMThread`, `DMMessage`, `OfferProposal`, `Agreement`, `Project`, and `SocialPost` status/budget/timeline/completion fields
  - `backend/schemas.py` — Added schemas for OTP auth, Saved posts, Interests, DM threads/messages, Offers, AI Agreements, Digital Signatures & Projects
  - `backend/ai_engine.py` — Added `generate_legal_agreement()` with Groq + deterministic Smart Fallback and SHA-256 hashing
  - `backend/seed.py` — Seeded 8 Belagavi Vendors, 4 Students (`maaz_mk`, `rashmi_rj`, `arsh_ak`, `priya_ux`), 12 Case 1 & Case 2 IG posts, Saved posts, 4 DM threads, Offers, Signed Agreements, and Active/Completed Projects
  - `backend/main.py` — Implemented `/api/auth/send-otp`, `/api/auth/verify-otp`, `/api/auth/me`, `/api/auth/logout`, `/api/posts/{id}/save`, `/api/posts/saved`, `/api/interests`, `/api/dm/threads`, `/api/offers/propose`, `/api/offers/{id}/respond`, `/api/agreements/generate`, `/api/agreements/{id}/sign`, `/api/projects`, `/api/projects/{id}/checklist`, and `/api/projects/{id}/complete`
  - `backend/tests/test_api.py` — Added `test_otp_auth_dm_offers_agreements_signatures_and_projects_flow` covering the full end-to-end closed loop
  - `frontend/src/api/client.js`, `frontend/src/App.jsx`, `frontend/src/components/Navbar.jsx`, `frontend/src/components/AuthModal.jsx`, `frontend/src/components/FeedPage.jsx`, `frontend/src/components/SocialPostCard.jsx`, `frontend/src/components/ProfilePage.jsx`
  - `frontend/src/components/MessagesPage.jsx` (new), `frontend/src/components/AgreementPage.jsx` (new), `frontend/src/components/ProjectsPage.jsx` (new)
- **Test/Verification Result:**
  - **SQLite Seed (`.venv/bin/python -m backend.seed`):** Populated 8 vendors, 12 profiles, 12 IG posts, saved posts, DM threads, agreements & projects cleanly.
  - **Backend Pytest Suite (`.venv/bin/pytest -v`):** **6/6 tests passed** in 4.31s.
  - **Frontend Production Build (`npm --prefix frontend run build`):** Built `1593 modules` in 3.15s with zero errors.
  - **Live E2E Server Checks:** Verified HTTP `200` across `/`, `/messages`, `/agreements/1`, `/projects`, `/squads`, `/shop/annapurna-mess-tiffin`, `/api/posts`, `/api/dm/threads`, `/api/agreements/1`, and `/api/projects`.

---

## [2026-12-01 22:42] | Entry #07 — Add .gitignore, Initialize Git Repo & Push to GitHub

- **Timestamp:** 2026-12-01 22:42
- **Author:** MuhammadMaaz Kole (`MK`)
- **Workflow Stage:** Version Control & GitHub Deployment
- **Prompt/Instruction:**
```text
Hey push the code in githib
https://github.com/Maaz-code-hub/SkillSwap

Add gitignore n alll
```
- **Files Created/Modified:**
  - `.gitignore` — Added Python, `.venv`, `.pytest_cache`, SQLite `*.db`, `backend/uploads/*`, `node_modules`, `dist`, `.env`, and OS/log exclusions
  - `backend/uploads/.gitkeep` — Preserved uploads directory structure in git without committing runtime uploads
- **Test/Verification Result:**
  - Updated `.gitignore` and `backend/uploads/.gitkeep`; initialized `git` on `main` with remote `origin` (`https://github.com/Maaz-code-hub/SkillSwap.git`).
  - Staged and committed **49 clean source files** (excluding `.venv/`, `node_modules/`, `dist/`, `.pytest_cache/`, `*.db`, `.env`, and runtime uploads).
  - **Blocked on Push:** `gh auth status` reports not logged in, HTTPS push failed (`could not read Username`), and SSH returned `Permission denied (publickey)`. Awaiting user `gh auth login` to run `git push -u origin main`.
