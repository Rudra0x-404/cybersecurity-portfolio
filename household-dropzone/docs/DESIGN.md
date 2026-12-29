# Household Dropzone - Design

## Concept

A "household dropzone" for paper clutter: snap a photo of a bill, receipt,
medicine box, warranty card, or notice with your phone, send it through a
Telegram bot to a Python backend, and let the backend file it away, extract
what matters, and remind you when something needs attention.

## Workflow

1. **Phone Snap** — photograph a piece of paper.
2. **Telegram Bot API** — send the photo to your private bot.
3. **Python Backend** — receives the photo (dry-run: reads a local file).
4. **SHA-256 dedup + Archive** — hash the photo; store it once under its hash
   so duplicate snaps are not stored twice.
5. **Vision LLM (Ollama or API)** — categorize the photo (bill / medicine /
   warranty / notice) and return strict JSON with a confidence score.
6. **Human-in-the-loop review** — if confidence is below threshold, save the
   item to `reviews/` for a human to check before trusting it.
7. **SQLite DB + Actions** — log the item and act:
   - Bill/Receipt -> expense record + .ics reminder
   - Medicine dosage -> dosage summary + reminder candidate
   - Warranty expiry -> T-7d ping (reminder 7 days before expiry)
   - Notice -> archive only

## Why dedup + confidence checks matter

**Dedup (SHA-256):** The same paper snapped twice (or re-sent) produces the
same hash, so we store the photo once and skip reprocessing. This keeps the
archive small and avoids duplicate reminders.

**Confidence check:** A Vision LLM can misread a blurry photo or confuse a
bill with a notice. Low-confidence results are routed to `reviews/` so a human
verifies them before any action (especially medicine dosages or bill amounts)
is trusted. This keeps the system honest instead of fully automated.

## Safety

- OCR / LLM output is NOT a substitute for medical or financial verification.
  Always double-check dosages, amounts, and dates against the original paper.
- Never hard-code Telegram tokens or API keys — use `.env` (see `.env.example`).
- The MVP runs in dry-run mode by default; no live Telegram token is needed.

## Files

```
household-dropzone/
├── backend.py          # MVP backend (dry-run by default)
├── .env.example        # example environment variables (copy to .env)
├── .gitignore          # ignore __pycache__, .env, venv, *.db
├── requirements.txt    # Python dependencies
├── docs/DESIGN.md      # this file
├── archive_inbox/      # drop photos here (created at run time)
├── archive/            # deduplicated stored photos (created at run time)
├── reviews/            # low-confidence items for human review (created at run time)
├── reminders/          # generated .ics files (created at run time)
└── dropzone.db         # SQLite database (created at run time, gitignored)
```

## Run

```bash
# Dry-run: process any photos in archive_inbox/
python3 backend.py

# Process a single photo
python3 backend.py --image path/to/photo.jpg
```

## AI & workflow note

Blueprints were sketched in a notebook first. AI was used to learn concepts,
structure workflows, and debug. Every line was reviewed and can be explained
by the author.
