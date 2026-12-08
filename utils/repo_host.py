import socket
import struct
import os
import threading

VERSIONS_DIR = "versions"
PORT = 9999

def _rx_n(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(min(4096, n - len(buf)))
        if not chunk:
            return b''
        buf.extend(chunk)
    return bytes(buf)

def _send(sock, data: bytes):
    sock.sendall(struct.pack('>I', len(data)) + data)

def _recv(sock):
    hdr = _rx_n(sock, 4)
    if not hdr:
        return b''
    (length,) = struct.unpack('>I', hdr)
    return _rx_n(sock, length)

def get_versions():
    if not os.path.exists(VERSIONS_DIR):
        return []
    return sorted(f for f in os.listdir(VERSIONS_DIR) if f.endswith('.zip'))

def handle(conn, addr):
    try:
        versions = get_versions()
        if not versions:
            _send(conn, b"NO_VERSIONS")
            return

        _send(conn, '\n'.join(versions).encode('utf-8'))
        print(f"{addr[0]} connected, sent version list")

        raw = _recv(conn)
        if not raw:
            return

        chosen = raw.decode('utf-8').strip()
        if chosen not in versions:
            _send(conn, b"BAD_VERSION")
            print(f"{addr[0]} asked for unknown version: {chosen}")
            return

        path = os.path.join(VERSIONS_DIR, chosen)
        with open(path, 'rb') as f:
            data = f.read()

        _send(conn, data)
        print(f"sent {chosen} ({len(data)} bytes) to {addr[0]}")

    except Exception as e:
        print(f"error with {addr[0]}: {e}")
    finally:
        conn.close()

def main():
    if not os.path.exists(VERSIONS_DIR):
        os.makedirs(VERSIONS_DIR)
        print(f"created {VERSIONS_DIR}/ - put your .zip versions in there")

    versions = get_versions()
    print(f"found {len(versions)} version(s): {', '.join(versions) or 'none'}")

    port_input = input("port (leave blank for 9999): ").strip()
    port = int(port_input) if port_input else PORT

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('0.0.0.0', port))
    sock.listen(5)
    print(f"repo up on port {port}, waiting for clients...")

    try:
        while True:
            conn, addr = sock.accept()
            t = threading.Thread(target=handle, args=(conn, addr), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\nrepo shut down.")
    finally:
        sock.close()

if __name__ == "__main__":
    main()