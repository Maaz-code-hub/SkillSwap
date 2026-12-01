# SkillSwap Street — AI Co-Founder for Neighborhood Micro-Businesses

> Bridging Udyambag / KLS GIT (Belagavi) student rescue squads with local neighborhood micro-businesses via 30-second multilingual AI audits, 48-hour launch sprints, live QR storefronts, and verified campus impact credits.

## Quick Start (Single Command)

```bash
./start.sh
```

This installs Python & Node dependencies (if needed), seeds `backend/skillswap.db` with 8 realistic Belagavi vendors and student squads (`MK`, `RJ`, `AK`), and launches:
- **Frontend UI:** `http://localhost:5173`
- **FastAPI Backend & Swagger Docs:** `http://localhost:8000/docs`

### Optional Groq API Configuration
Copy `.env.example` to `.env` and add `GROQ_API_KEY` to enable live `llama-3.3-70b-versatile` (multilingual text) and `llama-3.2-11b-vision-preview` (shopfront/menu photo) inference.
If `GROQ_API_KEY` is omitted or rate-limited, **Smart Fallback / Demo Mode** automatically powers every workflow deterministically.

## Core Workflows
1. **30-Second Shop Rescue (`/audit`):** Upload a shopfront/menu image or record/paste Kannada, Hindi, Marathi, or English notes to generate a structured Digital Blind-Spot Audit, visibility score (`/100`), estimated weekly revenue uplift, and an instant 48-Hour Campus Rescue Sprint.
2. **Live Campus Sprint Bounty Board (`/`):** Filter open, 48h in-progress, and launched sprints; claim bounties as a 2-student squad (`MK + RJ`, `AK + MK`, `RJ + AK`); track the live 48h countdown timer and interactive checklist.
3. **Instant Mobile Storefront & QR Kit (`/shop/:slug`):** Regional language toggle (`English / ಕನ್ನಡ / हिंदी`), WhatsApp 1-tap order builder, UPI instant payment QR, and printable Shop QR Poster.
4. **Proof-of-Impact Student Portfolio (`/squads`):** Verified Campus Impact Badges, live customer clicks, and experiential credits leaderboard.

## Verification
```bash
# Seed database
.venv/bin/python -m backend.seed

# Run automated backend tests
.venv/bin/pytest -v

# Build production frontend bundle
npm run build
```
