import socket
import struct
import zipfile
import os
import sys
import subprocess
import glob
from consent import ask_pledge

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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

def _extract_and_apply(zip_path, version_name):
    print(f"extracting {version_name}. preparing update...")
    tmp_dir = os.path.join(BASE_DIR, "_update_tmp")
    
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(tmp_dir)
        
    bat_path = os.path.join(BASE_DIR, "apply_update.bat")
    manager_path = os.path.join(BASE_DIR, "manager.py")
    
    with open(bat_path, 'w', encoding='utf-8') as f:
        f.write("@echo off\n")
        f.write("timeout /t 1 /nobreak >nul\n")
        f.write(f'xcopy /Y /E "{tmp_dir}\\*" "{BASE_DIR}\\" >nul\n')
        f.write(f'del /F /S /Q "{tmp_dir}\\*" >nul 2>&1\n')
        f.write(f'rmdir /S /Q "{tmp_dir}" >nul 2>&1\n')
        f.write(f'del /F /Q "{BASE_DIR}\\_tmp_update.zip" >nul 2>&1\n')
        f.write(f'"{sys.executable}" "{manager_path}" --rebuild-manifest >nul\n')
        f.write(f'cd /d "{BASE_DIR}"\n')
        f.write(f'start "" cmd /k "{sys.executable}" "{manager_path}"\n')
        f.write('(goto) 2>nul & del "%~f0"\n')

    print("update will apply on restart...")
    subprocess.Popen([bat_path], shell=True, cwd=BASE_DIR)
    sys.exit(0)

def revert_local():
    versions_dir = os.path.join(BASE_DIR, "utils", "versions")
    if not os.path.exists(versions_dir):
        print("no versions folder found in utils.")
        return

    zips = glob.glob(os.path.join(versions_dir, "*.zip"))
    if not zips:
        print("no .zip files found in utils/versions folder.")
        return

    print("\navailable local versions:")
    for i, z in enumerate(zips):
        print(f"  {i+1}. {os.path.basename(z)}")

    while True:
        try:
            pick = int(input("pick a version to revert to: ")) - 1
            if 0 <= pick < len(zips):
                break
            print("out of range")
        except ValueError:
            print("enter a number")

    chosen_zip = zips[pick]
    _extract_and_apply(chosen_zip, os.path.basename(chosen_zip))

UPDATE_DISCLAIMER = (
    "\n" + "=" * 70 + "\n" +
    "DISCLAIMER: READ BEFORE UPDATING\n" +
    "=" * 70 + "\n" +
    "An update replaces PLG's files with code sent from another PC.\n"
    "  - Only update from someone you personally know and trust.\n"
    "  - PLG cannot verify an update. The tamper check re-signs whatever\n"
    "    gets installed, so a bad update will look perfectly clean.\n"
    "  - NoSignal is not responsible for anything a downloaded update does.\n"
    "If you are not sure who is hosting it, do not continue.\n" +
    "=" * 70 + "\n"
)

UPDATE_PLEDGE = (
    "\nBefore you update, you need to agree to this:\n"
    "  - You accept the risks in the disclaimer above.\n"
    "  - You will not hold NoSignal responsible for what a downloaded update does."
)

def fetch_update(repo_ip=None):
    print(UPDATE_DISCLAIMER)
    if not ask_pledge("updater", UPDATE_PLEDGE, "update cancelled."):
        return

    if not repo_ip:
        repo_ip = input("repo ip: ").strip()
    if not repo_ip:
        print("no ip entered.")
        return

    port_input = input("port (leave blank for 9999): ").strip()
    port = int(port_input) if port_input else 9999

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        print(f"connecting to repo {repo_ip}:{port}...")
        sock.connect((repo_ip, port))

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

        zip_path = os.path.join(BASE_DIR, "_tmp_update.zip")
        with open(zip_path, 'wb') as f:
            f.write(data)

        _extract_and_apply(zip_path, chosen)

    except Exception as e:
        print(f"update failed: {e}")
    finally:
        sock.close()