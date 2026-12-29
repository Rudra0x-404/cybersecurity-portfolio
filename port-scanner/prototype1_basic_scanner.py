"""
================================================================================
Prototype 1 - Basic Python TCP/IP Port Scanner
================================================================================
Python TCP/IP Port Scanner - Prototype 1
Beginner-friendly, standard library only (socket).

PURPOSE
-------
A first attempt at a port scanner. It tries to open a TCP connection to each
port in a small, hard-coded list on a target host and reports whether the port
is open or closed.

ETHICAL / LEGAL DISCLAIMER
--------------------------
For authorized testing, local networks, and educational use only.
Only scan hosts you own or have explicit written permission to test.
This prototype defaults to 127.0.0.1 (localhost) so you can run it safely
without touching any network you do not own.

HOW IT WORKS
------------
1. socket.socket(AF_INET, SOCK_STREAM) creates a TCP socket.
2. s.settimeout(1) gives up after 1 second if a port does not respond.
3. s.connect_ex((host, port)) tries the TCP handshake.
   - returns 0  -> the port is OPEN
   - returns != 0 -> the port is CLOSED / filtered
4. s.close() always releases the socket (in a finally block).

STUDENT NOTES
-------------
- This is single-threaded: it checks ports one at a time, so it is slow
  but very easy to read and explain.
- connect_ex() is used instead of connect() because it returns an error code
  instead of raising an exception, which keeps the beginner code simple.
- Prototype 2 (prototype2_range_scanner.py) improves on this by letting you
  choose a port range and adding clearer output formatting.

RUN
---
    python3 prototype1_basic_scanner.py
================================================================================
"""

import socket


# Target host. DEFAULT TO LOCALHOST so this is safe to run out of the box.
# Change this only if you own the host or have written permission to test it.
TARGET_HOST = "127.0.0.1"

# A small, common set of ports to check. Keeping the list short makes the
# prototype fast and easy to follow.
PORTS_TO_SCAN = [21, 22, 25, 53, 80, 110, 443, 3306, 8080]

# How long to wait for each port before giving up (seconds).
CONNECT_TIMEOUT = 1


def scan_port(host, port):
    """Try to open a TCP connection to (host, port).

    Returns True if the port is open, False if it is closed/filtered.
    """
    # AF_INET = IPv4, SOCK_STREAM = TCP
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(CONNECT_TIMEOUT)
    try:
        # connect_ex returns 0 on success, an error code otherwise.
        result = s.connect_ex((host, port))
        return result == 0
    except socket.gaierror:
        # Hostname could not be resolved.
        print(f"[!] Could not resolve host: {host}")
        return False
    except socket.error as err:
        print(f"[!] Socket error while scanning port {port}: {err}")
        return False
    finally:
        # Always close the socket so we do not leak file descriptors.
        s.close()


def main():
    print("=" * 60)
    print("  Prototype 1 - Basic TCP/IP Port Scanner")
    print("=" * 60)
    print(f"Target host : {TARGET_HOST}")
    print(f"Ports       : {PORTS_TO_SCAN}")
    print(f"Timeout     : {CONNECT_TIMEOUT} second(s) per port")
    print("=" * 60)
    print()
    print("Reminder: Only scan hosts you own or have permission to test.")
    print()

    open_ports = []

    for port in PORTS_TO_SCAN:
        is_open = scan_port(TARGET_HOST, port)
        if is_open:
            print(f"[+] Port {port} is OPEN")
            open_ports.append(port)
        else:
            print(f"[-] Port {port} is closed")

    print()
    print("=" * 60)
    print("Scan complete.")
    if open_ports:
        print(f"Open ports: {open_ports}")
    else:
        print("No open ports found.")
    print("=" * 60)


if __name__ == "__main__":
    main()
