# Python TCP/IP Port Scanner (Prototype 1 & Prototype 2)

Beginner-friendly port scanners built with only the Python standard library
(`socket`). Created as part of a first-semester BCS (Cybersecurity) portfolio.

**For authorized testing, local networks, and educational use only.** Only scan
hosts you own or have explicit written permission to test.

## Projects in this folder

| File | What it is |
|------|-----------|
| `prototype1_basic_scanner.py` | Prototype 1 — scans a small hard-coded port list on a target host (single-threaded, simple). |
| `prototype2_range_scanner.py` | Prototype 2 — lets you choose a target host and a port range, with input validation and a tidy summary. |

## Evolution: Prototype 1 → Prototype 2

- Prototype 1 uses a fixed port list and hard-coded target. Good for learning
  `socket.connect_ex()` but not flexible.
- Prototype 2 asks for the target host and a start/end port, validates the
  input, and prints a clean open/closed summary. It also adds a per-port
  timeout so a dead port does not hang the program.

## Safety

- Both prototypes default to `127.0.0.1` (localhost), so they are safe to run
  without touching any network you do not own.
- **Never scan external IPs or networks you do not own.**

## Install & run

No dependencies — just Python 3.

```bash
# Prototype 1 (localhost, fixed port list)
python3 prototype1_basic_scanner.py

# Prototype 2 (choose host + port range)
python3 prototype2_range_scanner.py
```

Example (Prototype 2, accept defaults):

```
Target host [127.0.0.1]:
Start port [1]:
End port [1024]:
Scanning 127.0.0.1 (ports 1-1024) ...
...
[+] Port 22 is OPEN
[-] Port 23 is closed
...
Scan complete. Scanned 1024 port(s) on 127.0.0.1.
Open ports: [22]
```

## Requirements

- Python 3.x (standard library only — `socket`)
- No `pip install` needed

## Known limitations

- Single-threaded: one port at a time, so large ranges are slow.
- No banner grabbing or service detection (kept beginner-friendly).
- Reports TCP open/closed state only; UDP is not covered.

## AI & workflow note

Blueprints were sketched in a notebook first. AI was used to learn concepts,
structure the workflow, and debug. Every line was reviewed and can be explained
by the author.
