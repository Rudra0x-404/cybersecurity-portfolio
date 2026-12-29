# 03 — Designing the Household Dropzone

**Date:** _(fill in)_  
**Project:** Household Dropzone (concept / MVP scaffold)

## Concept

A "household dropzone" for paper clutter: snap a photo of a bill, receipt,
medicine box, warranty card, or notice with your phone, send it through a
Telegram bot to a Python backend, and let the backend file it away, extract
what matters, and remind you when something needs attention.

## Workflow

1. Phone Snap — photograph a piece of paper.
2. Telegram Bot API — send the photo to your private bot.
3. Python Backend — receives the photo (MVP dry-run: reads a local file).
4. SHA-256 dedup + Archive — hash the photo; store it once under its hash so
   duplicate snaps are not stored twice.
5. Vision LLM (Ollama or API) — categorize the photo (bill / medicine /
   warranty / notice) and return strict JSON with a confidence score.
6. Human-in-the-loop review — if confidence is below threshold, save the item
   to `reviews/` for a human to check before trusting it.
7. SQLite DB + Actions — log the item and act:
   - Bill/Receipt → expense record + .ics reminder
   - Medicine dosage → dosage summary + reminder candidate
   - Warranty expiry → T-7d ping (reminder 7 days before expiry)
   - Notice → archive only

## Why dedup + confidence checks matter

**Dedup (SHA-256):** The same paper snapped twice produces the same hash, so
we store the photo once and skip reprocessing. This keeps the archive small and
avoids duplicate reminders.

**Confidence check:** A Vision LLM can misread a blurry photo or confuse a bill
with a notice. Low-confidence results go to `reviews/` so a human verifies them
before any action is trusted — especially medicine dosages or bill amounts,
which must never be fully automated.

## Safety

- OCR / LLM output is NOT a substitute for medical or financial verification.
  Always check dosages, amounts, and dates against the original paper.
- Never hard-code Telegram tokens or API keys — use `.env` (see `.env.example`).
- The MVP runs in dry-run mode by default; no live Telegram token is needed.

## Files

- `household-dropzone/backend.py` — MVP backend (dry-run by default)
- `household-dropzone/.env.example` — example environment variables
- `household-dropzone/docs/DESIGN.md` — full design notes

## AI & workflow note

I sketched the pipeline in my notebook first. AI helped me think through the
dedup + confidence-check design, the strict-JSON schema for the Vision LLM,
and the .ics reminder format. I wrote the safety disclaimers and the
human-in-the-loop review decision myself.
