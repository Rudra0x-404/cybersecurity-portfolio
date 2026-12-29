"""
================================================================================
Household Dropzone - Python Backend (MVP Skeleton)
================================================================================

Pipeline:
  Phone Snap  ->  Telegram Bot API  ->  Python Backend
                                           -> SHA-256 dedup + Archive
                                           -> Vision LLM (Ollama or API)
                                               (strict JSON + confidence check)
                                           -> Human-in-the-loop review if
                                               confidence is low
                                           -> SQLite DB + Actions

Actions supported:
  * Bill / Receipt        -> expense record + .ics reminder
  * Medicine dosage       -> dosage summary + reminder candidate
  * Warranty expiry       -> T-7d ping (reminder 7 days before expiry)
  * Notice                -> archive only

ETHICAL / SAFETY NOTES
----------------------
- OCR / LLM output is NOT a substitute for medical or financial verification.
  Always double-check dosages, amounts, and dates against the original paper.
- This MVP runs in dry-run mode by default: it reads a local image file
  instead of a live Telegram bot, so no Telegram token is required to test.
- Never hard-code real Telegram tokens or API keys. Use .env (see .env.example).

HOW TO RUN (dry-run, no Telegram token needed)
-----------------------------------------------
1. Copy .env.example to .env and fill in values you want to override.
   (A dry-run works with all defaults.)
2. Put a sample photo of a bill/receipt/notice in the archive_inbox/ folder,
   or pass any image path:
       python3 backend.py --image path/to/photo.jpg
3. Without --image, the backend scans archive_inbox/ for new images.

   python3 backend.py

Files created by default:
  archive_inbox/     incoming photos (drop new photos here)
  archive/           deduplicated, stored photos (by SHA-256 name)
  dropzone.db        SQLite database
  reviews/           low-confidence items awaiting human review

================================================================================
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, Optional

# ---------------------------------------------------------------------------
# Configuration (read from environment so secrets are not hard-coded)
# ---------------------------------------------------------------------------
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# Vision LLM backend: "ollama" or "api". Default "ollama" (local, free).
VISION_BACKEND = os.environ.get("VISION_BACKEND", "ollama")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llava")

# Confidence threshold. Below this -> flag for human-in-the-loop review.
CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.7"))

# Folders (relative to this file so the project is portable).
BASE_DIR = Path(__file__).resolve().parent
INBOX_DIR = BASE_DIR / "archive_inbox"
ARCHIVE_DIR = BASE_DIR / "archive"
REVIEWS_DIR = BASE_DIR / "reviews"
DB_PATH = BASE_DIR / "dropzone.db"

for folder in (INBOX_DIR, ARCHIVE_DIR, REVIEWS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Step 1: SHA-256 dedup
# ---------------------------------------------------------------------------


def sha256_of_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file.

    Used for deduplication: if two photos have the same hash, they are the
    same photo and we store it only once.
    """
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def archive_path_for(hash_hex: str, original: Path) -> Path:
    """Where to store the deduplicated photo (hash + original extension)."""
    return ARCHIVE_DIR / f"{hash_hex}{original.suffix}"


# ---------------------------------------------------------------------------
# Step 2: Vision LLM (stubbed for the MVP)
# ---------------------------------------------------------------------------

# Strict schema the LLM must return. Keeping the schema fixed makes the
# backend easy to validate and explain.
EXPECTED_KEYS = {"category", "confidence", "summary", "action"}


def call_vision_llm(image_path: Path) -> Dict[str, Any]:
    """Ask a Vision LLM to categorize the photo and return strict JSON.

    This is a STUB for the MVP. Replace the body with a real call to
    Ollama (localhost) or an API. Whatever you wire up must return a dict
    with these keys:

        category: one of "bill", "medicine", "warranty", "notice"
        confidence: float between 0 and 1
        summary: short human-readable summary
        action: what to do (see ACTIONS below)

    Returns a dict matching EXPECTED_KEYS on success, or a low-confidence
    fallback dict on failure so the human-review path handles it.
    """
    # TODO(student): wire up a real Vision LLM call here.
    #   - Ollama: POST to http://localhost:11434/api/generate with model=llava
    #   - or an API of your choice, reading the key from os.environ.
    #   - Ask the model to return ONLY strict JSON, then json.loads() it.
    #   - Validate the result has all keys in EXPECTED_KEYS.
    print(f"[vision-llm STUB] would analyze {image_path.name}")
    return {
        "category": "notice",
        "confidence": 0.5,
        "summary": "Stub result - replace with real Vision LLM call.",
        "action": "archive",
    }


def validate_llm_output(output: Dict[str, Any]) -> Dict[str, Any]:
    """Make sure the LLM output has all expected keys with sane types.

    Fills in safe defaults for anything missing or wrong-typed.
    """
    cleaned: Dict[str, Any] = {
        "category": "notice",
        "confidence": 0.0,
        "summary": "",
        "action": "archive",
    }
    if not isinstance(output, dict):
        return cleaned
    for key in EXPECTED_KEYS:
        if key in output:
            cleaned[key] = output[key]
    # Clamp confidence to [0, 1].
    try:
        cleaned["confidence"] = max(0.0, min(1.0, float(cleaned["confidence"])))
    except (TypeError, ValueError):
        cleaned["confidence"] = 0.0
    return cleaned


# ---------------------------------------------------------------------------
# Step 3: Human-in-the-loop review (low confidence)
# ---------------------------------------------------------------------------

def needs_human_review(result: Dict[str, Any]) -> bool:
    """True if the LLM confidence is below the threshold."""
    return float(result.get("confidence", 0.0)) < CONFIDENCE_THRESHOLD


def save_for_review(image_path: Path, hash_hex: str, result: Dict[str, Any]) -> Path:
    """Write a low-confidence result to reviews/ for a human to check."""
    review_file = REVIEWS_DIR / f"{hash_hex}.json"
    payload = {
        "image": str(image_path),
        "archive_hash": hash_hex,
        "llm_result": result,
        "reviewed": False,
    }
    review_file.write_text(json.dumps(payload, indent=2))
    return review_file

    # TODO(student): decide how a human reviews these.
    #   Option A: a simple CLI that lists reviews/ and lets you approve/edit.
    #   Option B: just drop JSON files here and edit them by hand.
    #   Which fits your workflow better? Implement approve_review() if you
    #   choose Option A.


# ---------------------------------------------------------------------------
# Step 4: SQLite DB + Actions
# ---------------------------------------------------------------------------

def init_db(conn: sqlite3.Connection) -> None:
    """Create the items table if it does not exist."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            hash        TEXT UNIQUE NOT NULL,
            category    TEXT NOT NULL,
            confidence  REAL NOT NULL,
            summary     TEXT NOT NULL,
            action      TEXT NOT NULL,
            archived_at TEXT NOT NULL,
            reviewed    INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()


def add_item(conn: sqlite3.Connection, hash_hex: str, result: Dict[str, Any]) -> None:
    """Insert one processed item into the database."""
    conn.execute(
        """
        INSERT OR IGNORE INTO items
            (hash, category, confidence, summary, action, archived_at, reviewed)
        VALUES (?, ?, ?, ?, ?, ?, 0)
        """,
        (
            hash_hex,
            result.get("category", "notice"),
            result.get("confidence", 0.0),
            result.get("summary", ""),
            result.get("action", "archive"),
            date.today().isoformat(),
        ),
    )
    conn.commit()


# ---- Action helpers -------------------------------------------------------

def make_ics_reminder(title: str, when: date, description: str = "") -> Path:
    """Write a minimal .ics calendar reminder file and return its path."""
    ics_dir = BASE_DIR / "reminders"
    ics_dir.mkdir(parents=True, exist_ok=True)
    safe = "".join(c if c.isalnum() else "_" for c in title)
    path = ics_dir / f"{safe}_{when.isoformat()}.ics"
    content = (
        "BEGIN:VCALENDAR\n"
        "VERSION:2.0\n"
        "BEGIN:VEVENT\n"
        f"SUMMARY:{title}\n"
        f"DTSTART;VALUE=DATE:{when.isoformat()}\n"
        f"DESCRIPTION:{description}\n"
        "END:VEVENT\n"
        "END:VCALENDAR\n"
    )
    path.write_text(content)
    return path


def perform_action(category: str, summary: str) -> Optional[str]:
    """Run the action for a category and return a human note about it."""
    today = date.today()

    if category == "bill":
        # Expense + reminder (due soon). Set reminder for 3 days from now.
        reminder = today + timedelta(days=3)
        path = make_ics_reminder(
            f"Pay bill: {summary[:40]}", reminder,
            "Check the original receipt before paying.",
        )
        return f"Expense logged; reminder .ics written to {path.name}"

    if category == "medicine":
        # Dosage summary + reminder candidate.
        return (
            "Medicine dosage summary logged. "
            "Verify dosage against the original packaging before use. "
            "Reminder candidate created (review in reviews/)."
        )

    if category == "warranty":
        # Warranty expiry T-7d ping. We don't know the expiry date from the
        # stub, so we set a reminder 7 days from now as a placeholder.
        reminder = today + timedelta(days=7)
        path = make_ics_reminder(
            f"Warranty check: {summary[:40]}", reminder,
            "Confirm the exact expiry date on the original document.",
        )
        return f"Warranty logged; T-7d reminder .ics written to {path.name}"

    # notice -> archive only
    return "Notice archived (no action needed)."


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def process_image(conn: sqlite3.Connection, image_path: Path) -> None:
    """Run the full dropzone pipeline for one photo."""
    print(f"\nProcessing: {image_path.name}")

    # 1. Dedup by SHA-256.
    hash_hex = sha256_of_file(image_path)
    dest = archive_path_for(hash_hex, image_path)

    # Skip if we already archived this exact photo.
    if dest.exists():
        print(f"  [dedup] duplicate (hash {hash_hex[:12]}...) already archived.")
        return

    # Copy the photo into the archive.
    dest.write_bytes(image_path.read_bytes())
    print(f"  [archive] stored as {dest.name}")

    # 2. Vision LLM categorization.
    raw_result = call_vision_llm(image_path)
    result = validate_llm_output(raw_result)
    print(
        f"  [llm] category={result['category']} "
        f"confidence={result['confidence']:.2f} "
        f"summary={result['summary']}"
    )

    # 3. Human-in-the-loop review if low confidence.
    if needs_human_review(result):
        review_file = save_for_review(image_path, hash_hex, result)
        print(
            f"  [review] LOW CONFIDENCE -> saved for human review: "
            f"{review_file.name}"
        )

    # 4. SQLite + action.
    add_item(conn, hash_hex, result)
    note = perform_action(result.get("category", "notice"), result.get("summary", ""))
    print(f"  [action] {note}")


def scan_inbox(conn: sqlite3.Connection) -> None:
    """Process every new image in archive_inbox/."""
    extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
    images = sorted(
        p for p in INBOX_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in extensions
    )
    if not images:
        print("No new images in archive_inbox/. Drop a photo there and re-run.")
        return
    for image_path in images:
        process_image(conn, image_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Household Dropzone MVP backend (dry-run by default)."
    )
    parser.add_argument(
        "--image", help="Path to a single photo to process (dry-run)."
    )
    args = parser.parse_args()

    print("=" * 60)
    print("Household Dropzone - MVP Backend (dry-run mode)")
    print("=" * 60)
    print("Safety: OCR/LLM output is NOT a substitute for medical or financial")
    print("        verification. Check originals before acting on results.")
    print("=" * 60)

    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        if args.image:
            image_path = Path(args.image)
            if not image_path.exists():
                print(f"[!] Image not found: {image_path}")
                return
            process_image(conn, image_path)
        else:
            scan_inbox(conn)

    print("\nDone.")


if __name__ == "__main__":
    main()
