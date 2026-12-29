# 01 — From Notebook to Prototype 1

**Date:** _(fill in)_  
**Project:** Python TCP/IP Port Scanner — Prototype 1

## The idea

I wanted to build a simple port scanner to understand how TCP ports work —
which "doors" on a host are open and which are closed. Before touching code,
I sketched the logic in my notebook:

1. Pick a target host.
2. Pick a list of ports.
3. For each port, try to open a TCP connection.
4. If the connection succeeds, the port is open; otherwise it is closed.
5. Print the results.

## Hand-drawn blueprints

_(Placeholder: paste a photo of your hand-drawn flowchart here)_

```
[ photo of notebook blueprint goes here ]
```

## What I built

`port-scanner/prototype1_basic_scanner.py`

A beginner-friendly scanner using only the Python standard library (`socket`).
It scans a small, hard-coded list of common ports on a target host and reports
open vs. closed. It defaults to `127.0.0.1` (localhost) so it is safe to run
without scanning anything I do not own.

Key lines (explained so I can teach them):

- `socket.socket(socket.AF_INET, socket.SOCK_STREAM)` — creates a TCP socket
  (IPv4 + stream/TCP).
- `s.settimeout(1)` — gives up after 1 second if a port does not respond.
- `s.connect_ex((host, port))` — tries the TCP handshake; returns `0` if the
  port is open, an error code otherwise.
- `s.close()` in a `finally` block — always releases the socket.

## Problems faced

- I first hard-coded an external IP address. That is unsafe and could be an
  unauthorized scan, so I changed the default to `127.0.0.1` and added an
  ethical disclaimer at the top of the file.
- Without a timeout, a closed port could make the program hang waiting for a
  response that never comes. Adding `settimeout()` fixed that.

## Bugs found

- None in the final version. The early version crashed if the host could not
  be resolved; I wrapped that in a `socket.gaierror` handler so it prints a
  clean message instead of a traceback.

## AI & workflow note

I sketched the blueprint in my notebook first. AI helped me learn how
`socket.connect_ex()` works, structure the code, and debug the timeout and
DNS-error handling. I wrote the disclaimer, the comments, and ran the scanner
myself on `127.0.0.1` only.
