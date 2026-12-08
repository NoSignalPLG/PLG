import socket
import struct
import zipfile
import os
import sys

PORT = 9999

INSTALL_DISCLAIMER = (
    "\n" + "=" * 70 + "\n" +
    "DISCLAIMER: READ BEFORE INSTALLING\n" +
    "=" * 70 + "\n" +
    "An install unpacks PLG's files with code sent from another PC.\n"
    "  - Only install from someone you personally know and trust.\n"
    "  - PLG cannot verify this copy. The tamper check re-signs whatever\n"
    "    gets installed, so a bad copy will look perfectly clean.\n"
    "  - NoSignal is not responsible for anything a downloaded copy does.\n"
    "If you are not sure who is hosting it, do not continue.\n"
)

def _confirm_install_risk():
    print(INSTALL_DISCLAIMER)
    ans = input("Type 'yes' to continue: ").strip().lower()
    if ans != "yes":
        print("install cancelled.")
        return False
    return True

BLOCK_C = False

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

def main():
    print("=== PYTHON LAN / BT GAMES INSTALLER ===\n")
    if not _confirm_install_risk():
        return


    repo_ip = input("repo ip: ").strip()
    repo_port = input("port (leave blank for default): ").strip()
    repo_port = int(repo_port) if repo_port else PORT

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        print(f"connecting to {repo_ip}:{repo_port}...")
        sock.connect((repo_ip, repo_port))

        raw = _recv(sock)
        if not raw:
            print("repo closed connection")
            return

        msg = raw.decode('utf-8')
        if msg == "NO_VERSIONS":
            print("repo has no versions available")
            return

        versions = msg.strip().split('\n')
        print("\navailable versions:")
        for i, v in enumerate(versions):
            print(f"  {i+1}. {v}")

        while True:
            try:
                pick = int(input("pick a version: ")) - 1
                if 0 <= pick < len(versions):
                    break
                print("out of range")
            except ValueError:
                print("enter a number")

        chosen = versions[pick]
        _send(sock, chosen.encode('utf-8'))

        data = _recv(sock)
        if not data or data == b"BAD_VERSION":
            print("repo rejected that version")
            return

    except Exception as e:
        print(f"connection failed: {e}")
        sys.exit(1)
    finally:
        sock.close()

    default_dir = r"D:\PLG"
    dest = input(f"\ninstall folder (leave blank for '{default_dir}'): ").strip()
    if not dest:
        dest = default_dir

    abs_dest = os.path.abspath(dest)
    if BLOCK_C and abs_dest[0].upper() == 'C':
        print("cannot install on C drive. use D drive.")
        return

    if os.path.exists(dest) and os.listdir(dest):
        confirm = input(f"'{dest}' already exists and isn't empty. overwrite? (y/n): ").strip().lower()
        if confirm != 'y':
            print("cancelled.")
            return

    os.makedirs(dest, exist_ok=True)

    zip_path = os.path.join(dest, "_tmp_install.zip")
    with open(zip_path, 'wb') as f:
        f.write(data)

    print(f"installing {chosen}...")
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(dest)
    os.remove(zip_path)

    print(f'\nDone. run it by running the manager.py file in {dest}')
    print('\nthis file (install.py) is now useless, you can delete it.')

    launch = input("\nlaunch now? (y/n): ").strip().lower()
    if launch == 'y':
        manager_path = os.path.join(os.path.abspath(dest), 'manager.py')
        os.system(f'start "" /D "{os.path.abspath(dest)}" cmd /k ""{sys.executable}" "{manager_path}""')

if __name__ == "__main__":
    main()