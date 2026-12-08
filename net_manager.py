import json
import os
import re
import socket
import struct
import subprocess

BT_SUPPORTED = hasattr(socket, "AF_BLUETOOTH") and hasattr(socket, "BTPROTO_RFCOMM")

def enc(text):
    return text

def dec(text):
    return text

def _rx_n(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(min(4096, n - len(buf)))
        if not chunk:
            return b''
        buf.extend(chunk)
    return bytes(buf)

def _send(sock, payload: bytes):
    sock.sendall(struct.pack('>I', len(payload)) + payload)

def _recv(sock):
    hdr = _rx_n(sock, 4)
    if not hdr:
        return b''
    (length,) = struct.unpack('>I', hdr)
    return _rx_n(sock, length)

def get_local_ips():
    ips = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip and not ip.startswith("127."):
            ips.append(ip)
    except Exception:
        pass

    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass

    return ips if ips else ["127.0.0.1"]

def get_bt_mac():
    if os.name == "nt":
        try:
            out = subprocess.check_output(["getmac", "/v", "/fo", "csv"], text=True, stderr=subprocess.DEVNULL)
            for line in out.splitlines():
                if "bluetooth" in line.lower():
                    m = re.search(r"([0-9A-Fa-f]{2}[-:]){5}[0-9A-Fa-f]{2}", line)
                    if m:
                        return m.group(0).replace("-", ":").upper()
        except Exception:
            pass
    return None


class NetworkManager:
    def __init__(self, mode="lan"):
        self.mode = mode
        if self.mode == "bt":
            if not BT_SUPPORTED:
                raise RuntimeError("this Python build does not support AF_BLUETOOTH")
            self.sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
        else:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        self.is_host = False
        self.clients = []
        self.conn = None
        self.names = {}
        self.player_id = None
        self.log_file = "last_game.log"

    def log(self, message):
        if self.is_host:
            try:
                with open(self.log_file, "a", encoding="utf-8") as f:
                    f.write(message + "\n")
            except Exception:
                pass

    def _unique_name(self, base_name):
        base = base_name.strip() or "Player"
        existing = {n.lower() for n in self.names.values()}
        if base.lower() not in existing:
            return base
        suffix = 2
        while f"{base}#{suffix}".lower() in existing:
            suffix += 1
        return f"{base}#{suffix}"

    def host_game(self, endpoint, max_players, username, password=""):
        self.is_host = True
        self.player_id = 1
        self.names[1] = username

        pw_label = "Yes (required)" if password else "None"

        if self.mode == "bt":
            bound = False
            start_ch = endpoint
            for ch in range(start_ch, min(start_ch + 7, 31)):
                try:
                    self.sock.bind(("00:00:00:00:00:00", ch))
                    endpoint = ch
                    bound = True
                    break
                except OSError:
                    continue
            if not bound:
                raise RuntimeError(f"could not bind any RFCOMM channel in {start_ch}..{min(start_ch+6, 30)}")

            self.sock.listen(max_players - 1)
            bt_mac = get_bt_mac() or "Unavailable (run 'getmac /v' in cmd)"
            print("\n=== JOIN DETAILS (BLUETOOTH) ===")
            print(f"  Host Name     : {username}")
            print(f"  Bluetooth MAC : {bt_mac}")
            print(f"  Channel       : {endpoint}")
            print(f"  Password      : {pw_label}")
            print(f"  Players Needed: {max_players - 1}")
            print("================================\n")
        else:
            self.sock.bind(('0.0.0.0', endpoint))
            self.sock.listen(max_players - 1)
            ips = get_local_ips()
            print("\n=== JOIN DETAILS (LAN) ===")
            print(f"  Host Name     : {username}")
            print(f"  Host IP(s)    : {', '.join(ips)}")
            print(f"  Port          : {endpoint}")
            print(f"  Password      : {pw_label}")
            print(f"  Players Needed: {max_players - 1}")
            print("==========================\n")

        with open(self.log_file, "w", encoding="utf-8") as f:
            f.write(f"--- NEW SESSION HOSTED BY {username} ({self.mode.upper()}) ---\n")

        print(f"waiting for {max_players - 1} player(s) to join (press Ctrl+C to cancel)...")

        joined = 0
        try:
            while joined < max_players - 1:
                conn, addr = self.sock.accept()
                peer = addr[0] if isinstance(addr, tuple) else str(addr)

                if password:
                    _send(conn, enc("AUTH_REQ").encode('utf-8'))
                    pw_raw = _recv(conn)
                    client_pw = dec(pw_raw.decode('utf-8')) if pw_raw else ""
                    if client_pw != password:
                        _send(conn, enc("AUTH_FAIL").encode('utf-8'))
                        conn.close()
                        print(f"[rejected] wrong password from {peer}")
                        self.log(f"Rejected connection (wrong password) from {peer}")
                        continue
                    _send(conn, enc("AUTH_OK").encode('utf-8'))
                else:
                    _send(conn, enc("AUTH_OK").encode('utf-8'))

                self.clients.append(conn)
                raw = _recv(conn)
                requested = dec(raw.decode('utf-8')) if raw else f"Player{joined + 2}"
                cname = self._unique_name(requested)
                self.names[joined + 2] = cname
                joined += 1
                print(f"[{joined}/{max_players - 1}] {cname} connected from {peer}")
                self.log(f"Connection: {cname} joined from {peer}")
        except KeyboardInterrupt:
            print("\nhosting cancelled.")
            self.close()
            raise

        print("everyone's in, starting.")

        for idx, c in enumerate(self.clients):
            pid = idx + 2
            sync_payload = json.dumps({"names": self.names, "your_id": pid})
            _send(c, enc(f"SYNC:{sync_payload}").encode('utf-8'))

    def join_game(self, host_addr, endpoint, username):
        self.is_host = False
        label = f"{host_addr} (ch {endpoint})" if self.mode == "bt" else f"{host_addr}:{endpoint}"
        print(f"connecting to {label}...")
        self.sock.connect((host_addr, endpoint))
        self.conn = self.sock

        auth_raw = _recv(self.conn)
        auth_msg = dec(auth_raw.decode('utf-8')) if auth_raw else ''
        if auth_msg == "AUTH_REQ":
            pw = input("lobby password: ")
            _send(self.conn, enc(pw).encode('utf-8'))
            res_raw = _recv(self.conn)
            res_msg = dec(res_raw.decode('utf-8')) if res_raw else ''
            if res_msg != "AUTH_OK":
                raise RuntimeError("wrong lobby password")
        elif auth_msg != "AUTH_OK":
            raise RuntimeError("unexpected handshake from host")

        _send(self.conn, enc(username).encode('utf-8'))
        raw = _recv(self.conn)
        sync = dec(raw.decode('utf-8')) if raw else ''

        if sync.startswith("SYNC:"):
            data = json.loads(sync[5:])
            self.names = {int(k): v for k, v in data["names"].items()}
            self.player_id = int(data["your_id"])

        print(f"connected! lobby: {', '.join(self.names.values())}")
        if self.player_id:
            assigned = self.names.get(self.player_id, username)
            print(f"you're player {self.player_id} ({assigned})")

    def broadcast(self, data):
        if not self.is_host: return
        payload = enc(str(data)).encode('utf-8')
        for c in self.clients:
            try: _send(c, payload)
            except Exception as e: print(f"[net warning] broadcast failed: {e}")

    def send_to_host(self, data):
        if self.is_host: return
        _send(self.conn, enc(str(data)).encode('utf-8'))

    def send_to_client(self, client_index, data):
        if self.is_host and 0 <= client_index < len(self.clients):
            try: _send(self.clients[client_index], enc(str(data)).encode('utf-8'))
            except Exception as e: print(f"[net warning] send_to_client failed: {e}")

    def receive(self):
        if self.is_host:
            raw = _recv(self.clients[0])
        else:
            raw = _recv(self.conn)
        return dec(raw.decode('utf-8')) if raw else ''

    def receive_from_client(self, client_index):
        if self.is_host and 0 <= client_index < len(self.clients):
            try:
                raw = _recv(self.clients[client_index])
                return dec(raw.decode('utf-8')) if raw else None
            except Exception:
                return None
        return None

    def close(self):
        if self.is_host:
            for c in self.clients:
                try: c.close()
                except Exception: pass
        try: self.sock.close()
        except Exception: pass