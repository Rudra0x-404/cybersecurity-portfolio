"""PhishLens - Simple Version (beginner-friendly).

A first-semester-friendly phishing email scanner.
Uses only: lists, loops, if/else, string methods, input/print.
"""

import re

# Words that often show up in phishing emails.
DANGER_WORDS = [
    "urgent",
    "suspended",
    "verify",
    "password",
    "reset",
    "account",
]


def strip_controls(value: str) -> str:
    """Strip/escape C0/C1 control characters so output stays safe to share."""
    out: list[str] = []
    for ch in value:
        code = ord(ch)
        if code < 0x20 or 0x7F <= code < 0xA0:
            out.append(f"\\x{code:02X}")
        else:
            out.append(ch)
    return "".join(out)


def defang_url(url: str) -> str:
    """Make a URL non-clickable: http -> hxxp, '.' -> '[.]'."""
    url = strip_controls(url)
    url = re.sub(r"^https://", "hxxps://", url, flags=re.IGNORECASE)
    url = re.sub(r"^http://", "hxxp://", url, flags=re.IGNORECASE)
    return url.replace(".", "[.]")


def scan(message):
    """Look at an email message and return a score, verdict, and reasons."""
    score = 0
    reasons = []

    # Make everything lowercase so "Urgent" and "urgent" match.
    lowered = message.lower()

    # 1. Check for danger words.
    for word in DANGER_WORDS:
        if word in lowered:
            score = score + 1
            reasons.append("Found word: " + word)

    # 2. Check for links (anything starting with http or www).
    for part in message.split():
        if part.startswith("http") or part.startswith("www"):
            score = score + 2
            reasons.append("Found link: " + defang_url(part))

    # 3. Decide the verdict based on the score.
    if score >= 5:
        verdict = "HIGH RISK"
    elif score >= 3:
        verdict = "SUSPICIOUS"
    else:
        verdict = "LOW RISK"

    return score, verdict, reasons


def main():
    print("PhishLens - Simple Version")
    print("Paste the email text below, then press Enter twice:\n")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            # Input was piped in; stop reading when the pipe ends.
            break
        if line == "":
            break
        lines.append(line)

    message = "\n".join(lines)

    if message.strip() == "":
        print("Nothing to scan.")
        return

    score, verdict, reasons = scan(message)

    print("\n--- Result ---")
    print("Verdict:", verdict)
    print("Score:", score)
    if reasons:
        print("Why:")
        for reason in reasons:
            print("-", strip_controls(reason))
    else:
        print("No warning signs found.")


if __name__ == "__main__":
    main()
