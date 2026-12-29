# 02 — Upgrading to Prototype 2

**Date:** _(fill in)_  
**Project:** Python TCP/IP Port Scanner — Prototype 2

## What changed from Prototype 1

| Prototype 1 | Prototype 2 |
|-------------|-------------|
| Hard-coded target host | Asks for the host (defaults to `127.0.0.1`) |
| Hard-coded port list | Lets you choose a start/end port range |
| No input validation | Validates port numbers (1–65535, start ≤ end) |
| Simple open/closed print | Clean scan summary with counts |

I moved from a fixed list to a `range(start_port, end_port + 1)` so the user
can scan any range they want, while keeping it single-threaded and easy to
explain.

## Hand-drawn blueprints (updated)

_(Placeholder: paste an updated photo of your notebook here)_

```
[ photo of updated notebook blueprint goes here ]
```

## Problems faced

- Letting the user type anything meant the program could crash on a non-number
  or a backwards range. I added `try/except ValueError` and sanity checks so
  it falls back to defaults instead of crashing.
- Scanning a large range (e.g. 1–65535) is slow because it is still
  single-threaded — one port at a time. I noted this as a known limitation
  rather than adding threads, to keep the code beginner-friendly.

## Bugs found

- Early version let the user enter `start > end`, which produced an empty
  scan with no warning. Added a check that raises a clear error if start is
  greater than end.
- Without `socket.gaierror` handling, typing a bogus hostname crashed the
  program. Added a handler that prints a friendly message.

## What I learned

- `connect_ex()` returns an error code instead of raising, which keeps
  beginner code simpler than `connect()`.
- Timeouts matter: without `settimeout()`, a dead port hangs the scan.
- Input validation is a security + UX win: never trust user input, even in a
  tiny local tool.

## AI & workflow note

I planned the changes in my notebook before coding. AI helped me think through
the input-validation edge cases and the `finally: s.close()` pattern. I wrote
the disclaimer, chose localhost as the default, and verified both prototypes
run on `127.0.0.1` only.
