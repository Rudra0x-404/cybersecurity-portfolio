"""PhishLens - a modular phishing-email scanner.

Scores an email message across several independent signal families
(urgency language, sender spoofing, suspicious URLs, credential
harvesting, attachment lures) and returns a weighted risk score with
a tiered classification.

Signals are deliberately decoupled so you can adjust the weights and
thresholds below without touching the detection logic.
"""

from __future__ import annotations

import html
import re
import unicodedata
from dataclasses import dataclass, field
from email.utils import parseaddr
from typing import Optional
from urllib.parse import urlparse


# ---------------------------------------------------------------------------
# Configuration — tune these to match your risk tolerance.
# ---------------------------------------------------------------------------

# Urgency / pressure phrases commonly used in phishing.
URGENCY_PHRASES: list[str] = [
    "urgent",
    "verify immediately",
    "action required",
    "account suspended",
    "suspend",
    "24 hours",
    "unauthorized login",
    "password reset",
    "otp",
    "final notice",
    "immediate attention",
    "unusual activity",
]

# Keywords that look suspicious when they appear inside a URL host.
SENSITIVE_DOMAIN_KEYWORDS: list[str] = [
    "login", "verify", "secure", "signin", "update", "account",
    "password", "bank", "paypal", "microsoft", "apple",
]

# URL shorteners often abused to hide the final destination.
URL_SHORTENER_DOMAINS: list[str] = [
    "bit.ly", "tinyurl.com", "t.co", "ow.ly", "cutt.ly",
    "rebrand.ly", "shorturl.at", "is.gd", "buff.ly",
]

# TLDs frequently seen in throwaway phishing domains.
SUSPICIOUS_TLDS: list[str] = [
    ".xyz", ".top", ".buzz", ".click", ".loan", ".win",
    ".date", ".review", ".faith", ".download",
]

# Words that suggest the message is fishing for credentials.
CREDENTIAL_WORDS: list[str] = [
    "password", "passcode", "pin", "otp", "two-factor",
    "2fa", "security question", "social security",
    "credit card", "bank account", "wire transfer",
]

# Attachment-related lure words.
ATTACHMENT_LURES: list[str] = [
    "invoice", "receipt", "shipping label", "pending payment",
    "overdue", "remittance", "statement",
]

# Per-signal weights. TODO(you): tune these — heavier weights catch more
# phishing but raise false positives on legitimate mail.
WEIGHTS: dict[str, float] = {
    "urgency_phrase": 1.0,
    "sender_reply_mismatch": 2.5,
    "raw_ip_host": 4.0,
    "shortened_url": 2.0,
    "suspicious_tld": 2.0,
    "sensitive_host_keyword": 1.5,
    "at_sign_redirect": 3.0,
    "long_url": 1.0,
    "deep_subdomain": 1.5,
    "punycode_host": 3.0,
    "credential_request": 2.0,
    "attachment_lure": 1.0,
}

# Score bands. TODO(you): adjust these thresholds — they determine where
# the scanner moves from SUSPICIOUS to HIGH RISK.
THRESHOLDS: dict[str, float] = {
    "critical": 8.0,
    "high": 6.0,
    "medium": 3.0,
}

MAX_RISK_SCORE: float = 10.0


URL_PATTERN = re.compile(r"https?://[^\s<>\"']+|www\.[^\s<>\"']+", re.IGNORECASE)
IPV4_HOST_PATTERN = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?$")
PUNYCODE_PATTERN = re.compile(r"xn--")
EMAIL_PATTERN = re.compile(r"[\w.+-]+@([\w.-]+)")


@dataclass
class Finding:
    """A single detected phishing signal."""
    signal: str
    detail: str
    weight: float


@dataclass
class ScanResult:
    """Structured result of scanning one message."""
    sender_domain: str = ""
    reply_domain: str = ""
    domains_seen: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    risk_score: float = 0.0
    classification: str = "LOW RISK / SAFE"
    confidence: str = "low"


def strip_controls(value: str) -> str:
    """Strip/escape C0/C1 control characters so output stays safe to share.

    Phishing samples can contain ESC, BEL, backspace, etc. that would alter
    a terminal report. We escape them as backslash-x-hex so they print
    literally instead of being interpreted.
    """
    out: list[str] = []
    for ch in value:
        code = ord(ch)
        if code < 0x20 or 0x7F <= code < 0xA0:
            out.append(f"\\x{code:02X}")
        else:
            out.append(ch)
    return "".join(out)


def defang_url(url: str) -> str:
    """Make a URL non-clickable for safe notes, logs, and reports.

    Strips control characters first (terminal-escape safety), then defangs
    the scheme and dots.
    """
    url = strip_controls(url)
    defanged = re.sub(r"^https://", "hxxps://", url, flags=re.IGNORECASE)
    defanged = re.sub(r"^http://", "hxxp://", defanged, flags=re.IGNORECASE)
    return defanged.replace(".", "[.]")


def defang_host(host: str) -> str:
    """Defang a hostname for safe display (replaces '.' with '[.'])."""
    return strip_controls(host).replace(".", "[.]")


def normalize_text(text: str) -> str:
    """Normalize text the way an email client renders it.

    HTML-unescapes, removes zero-width/format characters, and applies NFKC
    normalization so look-alike/homoglyph obfuscation collapses toward ASCII
    before keyword matching.
    """
    text = html.unescape(text)
    # Remove zero-width and other format (Cf) characters.
    text = "".join(
        ch for ch in text if unicodedata.category(ch) != "Cf"
    )
    return unicodedata.normalize("NFKC", text)


def extract_domain(value: str) -> str:
    """Pull the domain portion out of a From / Reply-To value.

    Uses email parsing so display names like "PayPal <x@evil.com>" resolve to
    the actual addr-spec instead of the first regex match.
    """
    _, addr = parseaddr(value.strip())
    if not addr:
        # Fall back to the regex for bare addresses.
        match = EMAIL_PATTERN.search(value.strip())
        return match.group(1).lower() if match else ""
    domain = addr.split("@")[-1].lower() if "@" in addr else ""
    return domain.rstrip(".")


def _check_urgency(text: str, findings: list[Finding]) -> None:
    norm = normalize_text(text).lower()
    for phrase in URGENCY_PHRASES:
        if phrase in norm:
            _add(findings, "urgency_phrase", f"Urgency cue: {phrase}",
                 WEIGHTS["urgency_phrase"])


def _check_credentials(text: str, findings: list[Finding]) -> None:
    norm = normalize_text(text).lower()
    hits = [word for word in CREDENTIAL_WORDS if word in norm]
    if hits:
        _add(findings, "credential_request",
             f"Credential-harvesting language: {', '.join(hits)}",
             WEIGHTS["credential_request"])


def _add(findings: list[Finding], signal: str, detail: str, weight: float) -> None:
    findings.append(Finding(signal=signal, detail=detail, weight=weight))


def normalize_url_for_parsing(url: str) -> str:
    """Ensure urlparse() reads a host even if the sample starts with www."""
    if url.lower().startswith("www."):
        return f"http://{url}"
    return url


def _check_sender_reply_mismatch(sender: str, reply_to: str,
                                 findings: list[Finding]) -> None:
    sender_domain = extract_domain(sender)
    reply_domain = extract_domain(reply_to)
    if sender_domain and reply_domain and sender_domain != reply_domain:
        _add(findings, "sender_reply_mismatch",
             f"Sender/Reply-To domain mismatch: {sender_domain} vs {reply_domain}",
             WEIGHTS["sender_reply_mismatch"])


def _check_urls(text: str, findings: list[Finding]) -> list[str]:
    """Inspect every URL in the message; return the hosts seen."""
    domains_seen: list[str] = []
    for raw_url in URL_PATTERN.findall(text):
        parsed = urlparse(normalize_url_for_parsing(raw_url))
        host = (parsed.hostname or "").lower()
        if not host:
            continue
        domains_seen.append(host)

        if IPV4_HOST_PATTERN.match(host):
            _add(findings, "raw_ip_host",
                 f"URL uses raw IPv4 host: {defang_url(raw_url)}",
                 WEIGHTS["raw_ip_host"])

        if any(host.endswith(d) for d in URL_SHORTENER_DOMAINS):
            _add(findings, "shortened_url",
                 f"URL shortener used: {defang_url(raw_url)}",
                 WEIGHTS["shortened_url"])

        if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
            _add(findings, "suspicious_tld",
                 f"Suspicious TLD in {host}: {defang_url(raw_url)}",
                 WEIGHTS["suspicious_tld"])

        if PUNYCODE_PATTERN.search(host):
            _add(findings, "punycode_host",
                 f"Punycode / IDN host (homoglyph risk): {host}",
                 WEIGHTS["punycode_host"])

        if any(word in host for word in SENSITIVE_DOMAIN_KEYWORDS):
            _add(findings, "sensitive_host_keyword",
                 f"Sensitive lure keyword inside host: {host}",
                 WEIGHTS["sensitive_host_keyword"])

        if "@" in raw_url:
            _add(findings, "at_sign_redirect",
                 f"URL contains '@' redirect trick: {defang_url(raw_url)}",
                 WEIGHTS["at_sign_redirect"])

        if len(raw_url) > 85:
            _add(findings, "long_url",
                 f"Unusually long URL ({len(raw_url)} chars): {defang_url(raw_url)}",
                 WEIGHTS["long_url"])

        if IPV4_HOST_PATTERN.match(host):
            pass  # already flagged above as raw_ip_host
        elif host.count(".") >= 3:
            _add(findings, "deep_subdomain",
                 f"Deep/chained subdomain structure: {host}",
                 WEIGHTS["deep_subdomain"])

    return domains_seen


def _check_credentials(text: str, findings: list[Finding]) -> None:
    lower_text = text.lower()
    hits = [word for word in CREDENTIAL_WORDS if word in lower_text]
    if hits:
        _add(findings, "credential_request",
             f"Credential-harvesting language: {', '.join(hits)}",
             WEIGHTS["credential_request"])


def _check_attachments(text: str, findings: list[Finding]) -> None:
    norm = normalize_text(text).lower()
    hits = [word for word in ATTACHMENT_LURES if word in norm]
    if hits:
        _add(findings, "attachment_lure",
             f"Attachment lure language: {', '.join(hits)}",
             WEIGHTS["attachment_lure"])


def _classify(score: float) -> tuple[str, str]:
    if score >= THRESHOLDS["critical"]:
        return "CRITICAL RISK / LIKELY MALICIOUS", "high"
    if score >= THRESHOLDS["high"]:
        return "HIGH RISK / MALICIOUS", "high"
    if score >= THRESHOLDS["medium"]:
        return "MEDIUM RISK / SUSPICIOUS", "medium"
    return "LOW RISK / SAFE", "low"


def analyze_sample(text: str, sender: str = "", reply_to: str = "") -> ScanResult:
    """Run all phishing checks and return a structured ScanResult."""
    findings: list[Finding] = []

    sender_domain = extract_domain(sender)
    reply_domain = extract_domain(reply_to)

    _check_urgency(text, findings)
    _check_sender_reply_mismatch(sender, reply_to, findings)
    domains_seen = _check_urls(text, findings)
    _check_credentials(text, findings)
    _check_attachments(text, findings)

    risk_score = round(min(sum(f.weight for f in findings), MAX_RISK_SCORE), 1)
    classification, confidence = _classify(risk_score)

    return ScanResult(
        sender_domain=sender_domain,
        reply_domain=reply_domain,
        domains_seen=sorted(set(domains_seen)),
        findings=findings,
        risk_score=risk_score,
        classification=classification,
        confidence=confidence,
    )


def format_report(result: ScanResult) -> str:
    """Render a human-readable, safe-to-share report."""
    lines: list[str] = [
        "=" * 56,
        "PHISHLENS SCAN REPORT",
        "=" * 56,
        f"Classification : {result.classification}",
        f"Risk score     : {result.risk_score} / {MAX_RISK_SCORE}",
        f"Confidence     : {result.confidence}",
        f"Sender domain  : {defang_host(result.sender_domain) or '(none found)'}",
        f"Reply-To domain: {defang_host(result.reply_domain) or '(none found)'}",
        f"URLs found     : {len(result.domains_seen)}",
        f"Domains seen   : {', '.join(defang_host(d) for d in result.domains_seen) or '(none)'}",
        "",
        "FINDINGS:",
    ]
    if result.findings:
        for finding in result.findings:
            lines.append(f"  [{finding.weight:>4}] {finding.signal}: {finding.detail}")
    else:
        lines.append("  No phishing indicators detected.")
    lines.append("=" * 56)
    return "\n".join(lines)


def main() -> None:
    print("PhishLens - paste the email text below, then press Enter twice:")
    print("(End input with a blank line.)\n")
    message_lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == "":
            break
        message_lines.append(line)
    message = "\n".join(message_lines)

    if not message.strip():
        print("No input provided. Nothing to scan.")
        return

    try:
        sender = input("Sender (From) address [optional]: ").strip()
    except EOFError:
        sender = ""
    try:
        reply_to = input("Reply-To address [optional]: ").strip()
    except EOFError:
        reply_to = ""

    result = analyze_sample(text=message, sender=sender, reply_to=reply_to)
    print("\n" + format_report(result))


if __name__ == "__main__":
    main()
