# Abhijeet Duwadi | Cybersecurity Portfolio

First-semester BCS (Cybersecurity) student portfolio — beginner-friendly security and automation tools, each with its own README, known limitations, and AI-transparency note.

## Projects in this repo

| Folder | Project | What it is |
|---|---|---|
| `port-scanner/` | TCP/IP Port Scanner (Prototype 1 & 2) | Standard-library-only (`socket`) TCP port scanners. Defaults to `127.0.0.1` so they are safe to run out of the box. |
| `phishlens/` | PhishLens | Phishing-email scanner with a beginner version (`scanner_simple.py`) and a modular weighted version (`scanner.py`). Defanged URLs, control-character escaping, sender/Reply-To mismatch detection. |
| `library-management-system/` | Library Management System | Class 12 IP project: Tkinter GUI + PyMySQL/MySQL for books, members, issues/returns, fines, and overdue tracking. Includes `library_db.sql` schema. |
| `household-dropzone/` | Household Dropzone | Photo-to-action pipeline: Telegram bot → dry-run Python backend → SHA-256 dedup → Vision LLM stub → human-in-the-loop review → SQLite + `.ics` reminders. Includes `docs/DESIGN.md` and `.env.example`. |
| `dev-journal/` | Dev Journal | Grounded drafts 01–04: notebook-to-prototype blueprints, bugs faced, and responsible AI use as a student. |
| `portfolio-site/` | Portfolio Site | Single-page HTML/CSS site (services, projects, creative lane, contact). Plain HTML/CSS/JS, no frameworks. |

## Safety rules (read before running any tool)

- **Localhost only.** The port scanners default to `127.0.0.1`. Never scan external IPs or networks you do not own or have explicit written permission to test.
- **Educational use only.** PhishLens and the port scanners are learning prototypes — they do not replace real email-security or network-security tools.
- **No secrets in code.** Tokens and credentials are read from environment variables (see `.env.example` in `household-dropzone/`). Never commit real Telegram tokens, API keys, or passwords.
- **LLM/OCR output is not medical or financial advice.** The Household Dropzone explicitly flags low-confidence results for human review before any action is trusted.

## AI & workflow transparency

Blueprints were sketched in a notebook first. AI was used to learn concepts, structure workflows, and debug. Every line was reviewed and can be explained by the author. Each project folder and dev-journal entry carries its own "AI & workflow note."

## Contact

Placeholders — replace with your real details when you're ready (see `portfolio-site/index.html`):

- Email: `your@email.com`
- GitHub: `github.com/Rudra0x-404`
- LinkedIn: `linkedin.com/in/yourname`
- WhatsApp: `+1 234 567 890`

---

For educational use. Security tools only on networks you own or have permission to test.
