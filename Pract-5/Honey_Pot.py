

# honeypot.py
# Simple TCP honeypot with clean terminal output for Windows/Linux
# NOTE: Use responsibly — only on networks you own or explicitly allowed to test.

import socket
import threading
import sys
from datetime import datetime

# Bind address and port
LHOST = '0.0.0.0'     # listen on all interfaces
LPORT = 2323          # default non-privileged port (change to 23 only if running as admin)

# Remote collector (optional) - set to an IP address to enable
RHOST = None          # e.g. '192.168.1.210' or leave as None to disable
RPORT = 9000

# Text shown on connect
BANNER = "Ubuntu 14.04 LTS\n"

# socket timeout in seconds for receiving client data
TIMEOUT = 20

# Maximum bytes to recv in one call
RECV_SIZE = 2048

# Connection counter
connection_count = 0
connection_lock = threading.Lock()

def log(msg):
    """Print with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {msg}")
    sys.stdout.flush()  # Force output on Windows

def safe_decode(b):
    """Try utf-8, fallback to latin-1, strip nulls and control sequences."""
    if not b:
        return ''
    try:
        return b.decode('utf-8', errors='ignore')
    except Exception:
        return b.decode('latin-1', errors='ignore')

def send_to_collector(from_ip, message):
    """Send a log entry to a remote collector (if configured). Handles errors gracefully."""
    if RHOST is None:  # Fixed: properly check if disabled
        return
    try:
        with socket.create_connection((RHOST, RPORT), timeout=5) as s:
            out = f"IP:{from_ip} Port:{LPORT} | {message}"
            s.sendall(out.encode('utf-8', errors='ignore'))
    except Exception as e:
        log(f"Collector error: {e}")

def handle_client(conn, addr):
    """Handle a single client connection (runs in its own thread)."""
    global connection_count
    
    conn.settimeout(TIMEOUT)
    client_ip = addr[0]
    client_port = addr[1]
    
    try:
        log(f"Honeypot connection from {client_ip}:{client_port} on port {LPORT}")
        
        with connection_lock:
            connection_count += 1
            current_count = connection_count

        # Send banner
        try:
            conn.sendall(BANNER.encode('utf-8', errors='ignore'))
        except Exception:
            pass

        # Ask for username
        conn.sendall(b'login: ')
        
        # Read username
        username = ''
        while True:
            try:
                chunk = conn.recv(RECV_SIZE)
            except socket.timeout:
                break
            except Exception:
                break

            if not chunk:
                break

            text = safe_decode(chunk)
            username += text
            if '\n' in text or '\r' in text:
                username = username.strip()
                break
            if len(username) > 2048:
                username = username[:2048]
                break

        # Ask for password
        conn.sendall(b'password: ')
        password = ''
        while True:
            try:
                chunk = conn.recv(RECV_SIZE)
            except socket.timeout:
                break
            except Exception:
                break

            if not chunk:
                break

            text = safe_decode(chunk)
            password += text
            if '\n' in text or '\r' in text:
                password = password.strip()
                break
            if len(password) > 2048:
                password = password[:2048]
                break

        # If empty, fallback to placeholder
        username = username or '<empty>'
        password = password or '<empty>'

        # Send fake alert back
        reply = f"\nAlert!!! Your action has been reported {username} | {password}\n"
        try:
            conn.sendall(reply.encode('utf-8', errors='ignore'))
        except Exception:
            pass

        # Log captured credentials
        log(f"Username: {username} | Password: {password}")
        
        # Send to collector if configured
        if RHOST is not None:
            entry = f"Username: {username} | Password: {password}"
            send_to_collector(client_ip, entry)

    except Exception as e:
        log(f"Error: {e}")
    finally:
        try:
            conn.close()
        except Exception:
            pass
        log(f"Connection from {client_ip}:{client_port} closed")


def start_listener():
    """Start the TCP listener and spawn new threads for incoming clients."""
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        listener.bind((LHOST, LPORT))
    except PermissionError:
        log(f"ERROR: Permission denied binding to port {LPORT}")
        log(f"SOLUTION: Use a non-privileged port (>1024) or run as administrator")
        sys.exit(1)
    except Exception as e:
        log(f"ERROR: Failed to bind listener - {e}")
        sys.exit(1)

    listener.listen(50)
    
    # Startup message
    log(f"Honeypot starting on {LHOST}:{LPORT}")
    print("")

    try:
        while True:
            try:
                conn, addr = listener.accept()
            except KeyboardInterrupt:
                raise
            except Exception as e:
                log(f"Accept error: {e}")
                continue

            # spawn a thread to handle the client
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()

    except KeyboardInterrupt:
        print("")
        log("Honeypot is shutting down!")
    finally:
        listener.close()

if __name__ == "__main__":
    start_listener()


# First of all write this command in external powershell as administrator 
#  dism /online /Enable-Feature /FeatureName:TelnetClient

# Python Honey_Pot.py
# Write this command in first terminal , VS code

# telnet localhost 2323
# Write this command in second terminal, VS code

