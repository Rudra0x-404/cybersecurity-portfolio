"""
================================================================================
Prototype 2 - Python TCP/IP Port Scanner (improved)
================================================================================
Python TCP/IP Port Scanner - Prototype 2
Beginner-friendly, standard library only (socket).

PURPOSE
-------
An improved port scanner over Prototype 1. It lets you choose a port range
(or scan the defaults), reports open/closed ports in a neat table, and adds
better timeout handling and error handling.

ETHICAL / LEGAL DISCLAIMER
--------------------------
For authorized testing, local networks, and educational use only.
Only scan hosts you own or have explicit written permission to test.
This prototype defaults to 127.0.0.1 (localhost) so you can run it safely
without touching any network you do not own.

HOW IT WORKS
------------
1. Prompt for target host (defaults to 127.0.0.1).
2. Prompt for start/end port (defaults to 1-1024).
3. For each port in the range:
     a. Create a TCP socket (AF_INET, SOCK_STREAM).
     b. settimeout() so a dead port does not hang the program.
     c. connect_ex((host, port)) -> 0 means OPEN.
     d. Print the result; close the socket in a finally block.
4. Print a summary of open ports at the end.

STUDENT NOTES
-------------
- Still single-threaded (one port at a time) so the logic stays simple.
- Input validation: if you type a non-number or a bad range, the program
  tells you instead of crashing with a traceback.
- Timeout matters: without settimeout(), a closed port can make the scanner
  pause for a long time waiting for a response that never comes.

RUN
---
    python3 prototype2_range_scanner.py

Then enter the target host and port range when prompted. Press Enter to use
the defaults (127.0.0.1, ports 1-1024).
================================================================================
"""

import socket


# Defaults are localhost-only so the script is safe to run out of the box.
DEFAULT_HOST = "127.0.0.1"
DEFAULT_START_PORT = 1
DEFAULT_END_PORT = 1024

# Per-port connection timeout in seconds.
CONNECT_TIMEOUT = 0.5


def ask_host():
    """Ask the user for the target host, defaulting to localhost."""
    host = input(f"Target host [{DEFAULT_HOST}]: ").strip()
    if not host:
        host = DEFAULT_HOST
    return host


def ask_port_range():
    """Ask for a start and end port, returning (start, end) ints.

    Validates the input so the program never crashes on bad typing.
    """
    start_raw = input(f"Start port [{DEFAULT_START_PORT}]: ").strip()
    end_raw = input(f"End port [{DEFAULT_END_PORT}]: ").strip()

    start_port = int(start_raw) if start_raw else DEFAULT_START_PORT
    end_port = int(end_raw) if end_raw else DEFAULT_END_PORT

    # Sanity checks so the scan is sensible.
    if not (1 <= start_port <= 65535):
        raise ValueError("Start port must be between 1 and 65535.")
    if not (1 <= end_port <= 65535):
        raise ValueError("End port must be between 1 and 65535.")
    if start_port > end_port:
        raise ValueError("Start port must be less than or equal to end port.")

    return start_port, end_port


def scan_port(host, port):
    """Try to open a TCP connection to (host, port).

    Returns True if the port is open, False if closed/filtered.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(CONNECT_TIMEOUT)
    try:
        result = s.connect_ex((host, port))
        return result == 0
    except socket.gaierror:
        print(f"[!] Could not resolve host: {host}")
        return False
    except socket.error as err:
        print(f"[!] Socket error on port {port}: {err}")
        return False
    finally:
        s.close()


def main():
    print("=" * 60)
    print("  Prototype 2 - TCP/IP Port Scanner (range scanner)")
    print("=" * 60)
    print("Reminder: Only scan hosts you own or have permission to test.")
    print()

    host = ask_host()

    try:
        start_port, end_port = ask_port_range()
    except ValueError as err:
        print(f"[!] Invalid input: {err}")
        print("    Using defaults instead.")
        start_port, end_port = DEFAULT_START_PORT, DEFAULT_END_PORT

    print()
    print(f"Scanning {host} (ports {start_port}-{end_port}) ...")
    print("=" * 60)

    open_ports = []
    scanned = 0

    for port in range(start_port, end_port + 1):
        scanned += 1
        if scan_port(host, port):
            print(f"[+] Port {port} is OPEN")
            open_ports.append(port)
        else:
            print(f"[-] Port {port} is closed")

    print("=" * 60)
    print(f"Scan complete. Scanned {scanned} port(s) on {host}.")
    if open_ports:
        print(f"Open ports: {open_ports}")
    else:
        print("No open ports found.")
    print("=" * 60)


if __name__ == "__main__":
    main()
