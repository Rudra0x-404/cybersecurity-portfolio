# Household Dropzone

A "household dropzone" for paper clutter: snap a photo of a bill, receipt,
medicine box, warranty card, or notice with your phone, send it through a
Telegram bot to a Python backend, and let the backend file it away, extract
what matters, and remind you when something needs attention.

**MVP scaffold / concept stage.** The backend runs in dry-run mode by default
— no Telegram token required to test.

## Concept & workflow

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
   - Bill/Receipt → expense record + `.ics` reminder
   - Medicine dosage → dosage summary + reminder candidate
   - Warranty expiry → T-7d ping (reminder 7 days before expiry)
   - Notice → archive only

## Files

| File | Purpose |
|------|---------|
| `backend.py` | MVP backend (dry-run by default) |
| `.env.example` | Example environment variables (copy to `.env`) |
| `.gitignore` | Ignores `__pycache__`, `.env`, `venv`, `*.db` |
| `requirements.txt` | Python dependencies (standard library only by default) |
| `docs/DESIGN.md` | Full design notes |

## Safety

- OCR / LLM output is **NOT** a substitute for medical or financial
  verification. Always double-check dosages, amounts, and dates against the
  original paper.
- Never hard-code Telegram tokens or API keys — use `.env` (see
  `.env.example`).
- The MVP runs in dry-run mode by default; no live Telegram token is needed.

## Install & run

No dependencies are required for the dry-run (standard library only).

```bash
# Dry-run: process any photos dropped in archive_inbox/
python3 backend.py

# Process a single photo
python3 backend.py --image path/to/photo.jpg
```

First run creates `archive_inbox/`, `archive/`, `reviews/`, `reminders/`, and
`dropzone.db` automatically.

## AI & workflow note

Blueprints were sketched in a notebook first. AI was used to learn concepts,
structure workflows, and debug. Every line was reviewed and can be explained
by the author.
