# PhishLens

A beginner-friendly phishing-email scanner written in Python. Given an email
message, PhishLens scores suspicious signals (urgency/pressure language,
sender/Reply-To mismatch, embedded URLs, credential-harvesting words, and
attachment lures) and returns a risk score with a tiered classification.

**For educational use only.** This is a learning prototype — it does not
replace a real email-security tool, and it should only be run on fake/sample
messages you create yourself.

## Projects in this folder

| File | What it is |
|------|-----------|
| `scanner.py` | Modular scanner (v2) — weighted signals, tunable thresholds, defanged URLs, structured report. |
| `scanner_simple.py` | Beginner-friendly version (v1) — lists, loops, if/else, string methods only. |

## How it works

PhishLens reads an email message you paste in, checks it against several
independent signal families, adds up a weighted score, and classifies the
message as LOW / MEDIUM / HIGH / CRITICAL risk.

Signals checked:
- Urgency / pressure phrases (e.g. "urgent", "verify immediately",
  "account suspended")
- Sender vs Reply-To domain mismatch
- Raw IPv4 hosts in URLs, URL shorteners, suspicious TLDs, punycode/IDN hosts,
  sensitive keywords inside hostnames, `@` redirect tricks, long URLs,
  deep subdomains
- Credential-harvesting language (password, PIN, OTP, 2FA, etc.)
- Attachment lure language (invoice, receipt, overdue, etc.)

URLs are "defanged" (`http` → `hxxp`, `.` → `[.]`) in the output so they are
never clickable in reports or logs. Control characters (ESC, BEL, etc.) are
escaped before printing so terminal reports stay safe. Host names shown in
reports are also defanged.

## Install & run

No dependencies — just Python 3 (standard library only).

```bash
# Modular scanner (recommended)
python3 scanner.py

# Simple beginner version
python3 scanner_simple.py
```

Then paste the email text when prompted and press Enter on a blank line to finish.

Example run (scanner_simple.py):

```
Paste the email text below, then press Enter twice:
Your account is suspended. Verify at http://evil.example.com
(blank line)

--- Result ---
Verdict: HIGH RISK
Score: 6
Why:
- Found word: suspended
- Found word: verify
- Found link: hxxp://evil[.]example[.]com
```

## Safety

- Only scan **fake/sample phishing messages** you write yourself.
- Never paste real private emails or credentials into the scanner.
- The scanner does not send anything over the network — it works entirely
  offline on your input.

## Known limitations

- Keyword-based detection, so it can miss cleverly worded phishing and flag
  legitimate urgent mail (false positives).
- Does not check SPF/DKIM/DMARC, real-time blocklists, or follow redirects.
- Host normalization is best-effort (urlparse-based); a determined attacker
  can still obfuscate URLs in ways a real mail client would render but this
  prototype won't catch. Treat results as a learning aid, not a verdict.
- Thresholds and weights are tunable constants in `scanner.py` — adjust them
  to match your risk tolerance.

## Security improvements

- Printed URLs and host names are defanged and stripped of control
  characters (no terminal-escape injection).
- Sender/Reply-To extraction uses `email.utils.parseaddr` so display names
  like `"PayPal <x@evil.com>"` resolve to the real address.
- Keyword checks run on normalized text (HTML-unescaped, zero-width/format
  characters removed, NFKC normalized) to reduce obfuscation evasion.

## AI & workflow note

Blueprints were sketched in a notebook first. AI was used to learn concepts,
structure workflows, and debug. Every line was reviewed and can be explained
by the author.
