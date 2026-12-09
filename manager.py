import os
import json
import sys
import hashlib
import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(HERE, "manifest.json")

if "--rebuild-manifest" in sys.argv:
    py_path = os.path.join(HERE, "integrity.py")
    
    if not os.path.exists(py_path):
        sys.exit(1)
        
    spec = importlib.util.spec_from_file_location("integrity", py_path)
    integrity = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(integrity)
    integrity.build_manifest()
    sys.exit(0)

def _boot_check():
    if not os.path.exists(MANIFEST_PATH):
        return False
    try:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            expected = json.load(f).get("files", {})
    except Exception:
        return False
        
    py_path = os.path.join(HERE, "integrity.py")
    if not os.path.exists(py_path):
        return False
        
    with open(py_path, "rb") as f:
        data = f.read()
        
    data = data.replace(b"\r\n", b"\n")
    h = hashlib.sha256(data).hexdigest()
    
    if expected.get("integrity.py") != h:
        return False
        
    return True

if not _boot_check():
    print("\nSECURITY FAILURE: The integrity module is missing or has been tampered with.")
    print("The game cannot safely launch.")
    sys.exit(1)

py_path = os.path.join(HERE, "integrity.py")
spec = importlib.util.spec_from_file_location("integrity", py_path)
integrity = importlib.util.module_from_spec(spec)
sys.modules["integrity"] = integrity
spec.loader.exec_module(integrity)

from net_manager import NetworkManager, BT_SUPPORTED
from tictactoe import play_tictactoe, play_tictactoe_sp, SAVE_FILE as TTT_SAVE, SP_SAVE_FILE as TTT_SP_SAVE
from roulette import play_roulette, play_roulette_sp, SAVE_FILE as ROULETTE_SAVE, SP_SAVE_FILE as ROULETTE_SP_SAVE
from chess_game import play_chess, play_chess_sp, SAVE_FILE as CHESS_SAVE, SP_SAVE_FILE as CHESS_SP_SAVE
from wordle import play_wordle, play_wordle_sp, SAVE_FILE as WORDLE_SAVE, SP_SAVE_FILE as WORDLE_SP_SAVE
from connect_four import play_connect4, play_connect4_sp, SAVE_FILE as C4_SAVE, SP_SAVE_FILE as C4_SP_SAVE
from dots_boxes import play_dots_boxes, play_dots_sp, SAVE_FILE as DOTS_SAVE, SP_SAVE_FILE as DOTS_SP_SAVE
from battleship import play_battleship, play_battleship_sp, SAVE_FILE as BS_SAVE, SP_SAVE_FILE as BS_SP_SAVE
from blackjack import play_blackjack, play_blackjack_sp, SAVE_FILE as BJ_SAVE, SP_SAVE_FILE as BJ_SP_SAVE
from uno import play_uno, play_uno_sp, SAVE_FILE as UNO_SAVE, SP_SAVE_FILE as UNO_SP_SAVE
from mafia import play_mafia, play_mafia_sp, SAVE_FILE as MAFIA_SAVE, SP_SAVE_FILE as MAFIA_SP_SAVE
from signal_lost import play_signal_lost, SAVE_FILE as SL_SAVE
from manual import show_manual
import updater

GENERAL_PLEDGE = (
    "\nGROUND RULE:\n"
    "PLG is for after your work is done. Before you play, agree to this:\n"
    "  - I will finish the tasks my teacher gave me before I open this.\n"
    "  - I will not use it while any evaluation is going on, like a CS practical or a viva.\n"
    "  - I won't use this to skip work, or to mess with someone else's PC.\n"
    "  - If I'm told to stop, I stop.\n"
    "  - I will not modify any component of this project in any way.\n"
    "  - If I violate any of these pledges with others sworn later,\n"
    "    NoSignal will not be responsible for the damages and the burden\n"
    "    will fall on the offender."
)

def require_readme():
    consent_file = os.path.join(HERE, "consent.json")
    data = {}
    if os.path.exists(consent_file):
        try:
            with open(consent_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass

    if data.get("readme_accepted") is True:
        return True

    readme_path = os.path.join(HERE, "README.txt")
    if not os.path.exists(readme_path):
        return True

    print("\n" + "=" * 70)
    print("WELCOME TO PLG! Before you play for the first time, you must read the README.")
    print("=" * 70 + "\n")

    with open(readme_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    chunk_size = 20
    for i in range(0, len(lines), chunk_size):
        chunk = lines[i:i + chunk_size]
        for line in chunk:
            print(line, end="")
        
        if i + chunk_size < len(lines):
            input("\n--- [Press Enter to continue reading] ---")

    print("\n" + "=" * 70)
    print("To continue, you must agree to the rules and mission above.")
    while True:
        ans = input("Type 'agree' to accept and play: ").strip().lower()
        if ans == "agree":
            data["readme_accepted"] = True
            try:
                with open(consent_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
            except Exception:
                pass
            return True
        elif ans in ("no", "n", "exit", "quit"):
            return False
        print("You must type exactly 'agree' to continue.")

def general_pledge():
    print(GENERAL_PLEDGE)
    while True:
        ans = input("\nDo you agree? (yes/no): ").strip().lower()
        if ans in ("yes", "y"):
            return True
        if ans in ("no", "n"):
            print("\nThen come back when you're ready to agree. Closing.")
            return False
        print("please answer yes or no")

def pack_for_sharing():
    import zipfile
    zip_name = os.path.join(HERE, "PLG_Shareable.zip")
    
    if os.path.exists(zip_name):
        try:
            os.remove(zip_name)
        except OSError:
            print("Could not overwrite the old zip. Close it if it's open.")
            return

    print("\nPackaging PLG for a friend... (removing saves and consent)")
    
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(HERE):
            if "__pycache__" in root:
                continue
                
            for file in files:
                if file.endswith(".json") and ("save" in file or "consent" in file):
                    continue
                if file in ("PLG_Shareable.zip", "pack.py", "apply_update.bat", "_tmp_update.zip", "SHARE_GAME.bat"):
                    continue
                    
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, HERE)
                zipf.write(full_path, rel_path)

    print(f"\nSUCCESS! Created: {zip_name}")
    print("Send this zip file to your friend. They can unzip it and play.")
    input("Press Enter to return to the menu...")

def ask_int(prompt, default=None, min_val=None):
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            val = int(raw)
            if min_val is not None and val < min_val:
                print(f"must be at least {min_val}")
                continue
            return val
        except ValueError:
            print("enter a valid number")

def ask_mode():
    if not BT_SUPPORTED:
        return "lan"
    while True:
        m = input("connection [1. LAN (TCP)  2. Bluetooth] (blank=1): ").strip()
        if m in ('', '1'):
            return "lan"
        if m == '2':
            return "bt"
        print("pick 1 or 2")

def check_resume(save_path, label_fn):
    if os.path.exists(save_path):
        try:
            with open(save_path, 'r', encoding='utf-8') as f:
                saved = json.load(f)
            desc = label_fn(saved)
            ans = input(f"found saved game ({desc}). resume? (y/n): ").strip().lower()
            if ans == 'y':
                return saved
        except Exception:
            print("saved game file unreadable or outdated, starting fresh.")
    return None

def select_singleplayer(username):
    print("\n--- SINGLEPLAYER ---")
    print("1. Tic-Tac-Toe (vs Bot)")
    print("2. Connect Four (vs Bot)")
    print("3. Russian Roulette (vs Bots)")
    print("4. Wordle (Solo)")
    print("5. Chess (vs Bot)")
    print("6. Dots & Boxes (vs Bot)")
    print("7. Battleship (vs Bot)")
    print("8. Blackjack (vs Dealer)")
    print("9. UNO (vs Bots)")
    print("10. Mafia (vs Bots)")
    print("11. ★ SIGNAL LOST ★ (Flagship Sci-Fi Roguelike)")
    print("0. Back")
    c = input("choice: ").strip()

    if c == '1':
        res = check_resume(TTT_SP_SAVE, lambda s: f"score {s['scores']['1']}-{s['scores']['2']}")
        play_tictactoe_sp(username, resume_data=res)
    elif c == '2':
        res = check_resume(C4_SP_SAVE, lambda s: f"score {s['scores']['1']}-{s['scores']['2']}")
        play_connect4_sp(username, resume_data=res)
    elif c == '3':
        res = check_resume(ROULETTE_SP_SAVE, lambda s: f"Round {s['round_num']}, {len(s['avail'])}/{s['chambers']} chambers left, {len(s['alive'])} alive")
        play_roulette_sp(username, resume_data=res)
    elif c == '4':
        res = check_resume(WORDLE_SP_SAVE, lambda s: f"{len(s['guesses'])}/6 guesses, solved {s.get('wins', 0)}/{s.get('played', 0)}")
        play_wordle_sp(username, resume_data=res)
    elif c == '5':
        res = check_resume(CHESS_SP_SAVE, lambda s: f"{s['white']} vs {s['black']} [{s.get('difficulty', 'medium')}], {len(s['moves'])} moves")
        play_chess_sp(username, resume_data=res)
    elif c == '6':
        res = check_resume(DOTS_SP_SAVE, lambda s: f"{s['size']}x{s['size']}, score {s['scores']['1']}-{s['scores']['2']}")
        play_dots_sp(username, resume_data=res)
    elif c == '7':
        res = check_resume(BS_SP_SAVE, lambda s: "in-progress fleet battle")
        play_battleship_sp(username, resume_data=res)
    elif c == '8':
        res = check_resume(BJ_SP_SAVE, lambda s: f"Round {s['round_num']}, Bank ${s['chips'][0]}")
        play_blackjack_sp(username, resume_data=res)
    elif c == '9':
        res = check_resume(UNO_SP_SAVE, lambda s: f"{s['num_players']}p, {len(s['hands']['1'])} cards left")
        play_uno_sp(username, resume_data=res)
    elif c == '10':
        res = check_resume(MAFIA_SP_SAVE, lambda s: f"Day {s['day_num']}, {len(s['alive'])}/{s['n']} alive")
        play_mafia_sp(username, resume_data=res)
    elif c == '11':
        res = check_resume(SL_SAVE, lambda s: f"Deck {s['deck']}/6, Hull {s['hull']}/{s['max_hull']}, {s['class_name']}")
        play_signal_lost(username, resume_data=res)

def select_game(net, player_id, is_host, username):
    if is_host:
        if net.mode == "bt":
            endpoint = ask_int("bluetooth channel 1-30 (leave blank for 4): ", default=4, min_val=1)
        else:
            endpoint = ask_int("port (leave blank for 5555): ", default=5555, min_val=1)

        password = input("lobby password (leave blank for none): ")

        print("\n--- PICK A GAME ---")
        print("1. Tic-Tac-Toe (2p)")
        print("2. Chess (2p)")
        print("3. Russian Roulette (Np)")
        print("4. Wordle (Np)")
        print("5. Connect Four (2p)")
        print("6. Dots & Boxes (Np)")
        print("7. Battleship (2p)")
        print("8. Blackjack (Np)")
        print("9. UNO (Np)")
        print("10. Mafia (4-12p)")
        c = input("choice: ").strip()

        if c == '1':
            res = check_resume(TTT_SAVE, lambda s: f"{s['p1']} vs {s['p2']}, score {s['scores']['1']}-{s['scores']['2']}")
            net.host_game(endpoint, 2, username, password=password)
            if res:
                net.broadcast("GAME:1:RESUME")
                net.broadcast(json.dumps(res))
            else:
                net.broadcast("GAME:1")
            play_tictactoe(net, player_id, resume_data=res)

        elif c == '2':
            res = check_resume(CHESS_SAVE, lambda s: f"{s['white']} vs {s['black']}, {len(s['moves'])} moves")
            net.host_game(endpoint, 2, username, password=password)
            if res:
                net.broadcast("GAME:2:RESUME")
                net.broadcast(json.dumps(res))
            else:
                net.broadcast("GAME:2")
            play_chess(net, player_id, resume_data=res)

        elif c == '3':
            res = check_resume(ROULETTE_SAVE, lambda s: f"Round {s['round_num']}, {len(s['avail'])}/{s['chambers']} chambers left, {len(s['alive'])} alive")
            if res:
                n = len(res.get("alive", [1, 2]))
                print(f"resuming with {n} surviving player(s)...")
            else:
                n = ask_int("how many players total (including you)? ", min_val=2)
            net.host_game(endpoint, n, username, password=password)
            if res:
                net.broadcast(f"GAME:3:RESUME:{n}")
                net.broadcast(json.dumps(res))
            else:
                net.broadcast(f"GAME:3:{n}")
            play_roulette(net, player_id, n, resume_data=res)

        elif c == '4':
            res = check_resume(WORDLE_SAVE, lambda s: f"{s.get('max_players', 2)}p, round {s['round_num']}, {len(s['guesses'])}/6 guesses")
            if res:
                n = res.get("max_players", 2)
                print(f"resuming {n}-player Wordle...")
            else:
                n = ask_int("how many players total (including you)? ", min_val=2)
            net.host_game(endpoint, n, username, password=password)
            if res:
                net.broadcast(f"GAME:4:RESUME:{n}")
            else:
                net.broadcast(f"GAME:4:{n}")
            play_wordle(net, player_id, n, resume_data=res)

        elif c == '5':
            res = check_resume(C4_SAVE, lambda s: f"{s['p1']} vs {s['p2']}, score {s['scores']['1']}-{s['scores']['2']}")
            net.host_game(endpoint, 2, username, password=password)
            if res:
                net.broadcast("GAME:5:RESUME")
                net.broadcast(json.dumps(res))
            else:
                net.broadcast("GAME:5")
            play_connect4(net, player_id, resume_data=res)

        elif c == '6':
            res = check_resume(DOTS_SAVE, lambda s: f"{s.get('max_players', 2)}p, {s['size']}x{s['size']} grid")
            if res:
                n = res.get("max_players", 2)
                print(f"resuming {n}-player Dots & Boxes...")
            else:
                n = ask_int("how many players total (including you)? ", min_val=2)
            net.host_game(endpoint, n, username, password=password)
            if res:
                net.broadcast(f"GAME:6:RESUME:{n}")
            else:
                net.broadcast(f"GAME:6:{n}")
            play_dots_boxes(net, player_id, n, resume_data=res)

        elif c == '7':
            res = check_resume(BS_SAVE, lambda s: "in-progress fleet battle")
            net.host_game(endpoint, 2, username, password=password)
            if res:
                net.broadcast("GAME:7:RESUME")
            else:
                net.broadcast("GAME:7")
            play_battleship(net, player_id, resume_data=res)

        elif c == '8':
            res = check_resume(BJ_SAVE, lambda s: f"{s.get('max_players', 2)}p, Round {s['round_num']}")
            if res:
                n = res.get("max_players", 2)
                print(f"resuming {n}-player Blackjack...")
            else:
                n = ask_int("how many players total (including you)? ", min_val=2)
            net.host_game(endpoint, n, username, password=password)
            if res:
                net.broadcast(f"GAME:8:RESUME:{n}")
            else:
                net.broadcast(f"GAME:8:{n}")
            play_blackjack(net, player_id, n, resume_data=res)

        elif c == '9':
            res = check_resume(UNO_SAVE, lambda s: f"{s.get('max_players', 2)}p, top card [{s['discard'][-1]}]")
            if res:
                n = res.get("max_players", 2)
                print(f"resuming {n}-player UNO...")
            else:
                while True:
                    n = ask_int("how many players total (including you, 2-6)? ", min_val=2)
                    if n <= 6:
                        break
                    print("UNO supports 2 to 6 players")
            net.host_game(endpoint, n, username, password=password)
            if res:
                net.broadcast(f"GAME:9:RESUME:{n}")
            else:
                net.broadcast(f"GAME:9:{n}")
            play_uno(net, player_id, n, resume_data=res)

        elif c == '10':
            res = check_resume(MAFIA_SAVE, lambda s: f"{s.get('max_players', 4)}p, Day {s['day_num']}")
            if res:
                n = res.get("max_players", 4)
                print(f"resuming {n}-player Mafia...")
            else:
                while True:
                    n = ask_int("how many players total (including you, 4-12)? ", min_val=4)
                    if n <= 12:
                        break
                    print("Mafia supports 4 to 12 players")
            net.host_game(endpoint, n, username, password=password)
            if res:
                net.broadcast(f"GAME:10:RESUME:{n}")
            else:
                net.broadcast(f"GAME:10:{n}")
            play_mafia(net, player_id, n, resume_data=res)

        else:
            print("not a valid option")
    else:
        msg = net.receive()
        if msg == "GAME:1":
            play_tictactoe(net, player_id)
        elif msg == "GAME:1:RESUME":
            raw = net.receive()
            if raw: play_tictactoe(net, player_id, resume_data=json.loads(raw))
        elif msg == "GAME:2":
            play_chess(net, player_id)
        elif msg == "GAME:2:RESUME":
            raw = net.receive()
            if raw: play_chess(net, player_id, resume_data=json.loads(raw))
        elif msg and msg.startswith("GAME:3:RESUME:"):
            n = int(msg.split(":")[3])
            raw = net.receive()
            if raw: play_roulette(net, player_id, n, resume_data=json.loads(raw))
        elif msg and msg.startswith("GAME:3:"):
            n = int(msg.split(":")[2])
            play_roulette(net, player_id, n)
        elif msg and msg.startswith("GAME:4:RESUME:"):
            n = int(msg.split(":")[3])
            play_wordle(net, player_id, n)
        elif msg and msg.startswith("GAME:4:"):
            n = int(msg.split(":")[2])
            play_wordle(net, player_id, n)
        elif msg == "GAME:5":
            play_connect4(net, player_id)
        elif msg == "GAME:5:RESUME":
            raw = net.receive()
            if raw: play_connect4(net, player_id, resume_data=json.loads(raw))
        elif msg and msg.startswith("GAME:6:RESUME:"):
            n = int(msg.split(":")[3])
            play_dots_boxes(net, player_id, n)
        elif msg and msg.startswith("GAME:6:"):
            n = int(msg.split(":")[2])
            play_dots_boxes(net, player_id, n)
        elif msg == "GAME:7":
            play_battleship(net, player_id)
        elif msg == "GAME:7:RESUME":
            res = check_resume(BS_SAVE, lambda s: "in-progress fleet battle")
            if not res:
                net.send_to_host("NO_SAVE")
            play_battleship(net, player_id, resume_data=res)
        elif msg and msg.startswith("GAME:8:RESUME:"):
            n = int(msg.split(":")[3])
            play_blackjack(net, player_id, n)
        elif msg and msg.startswith("GAME:8:"):
            n = int(msg.split(":")[2])
            play_blackjack(net, player_id, n)
        elif msg and msg.startswith("GAME:9:RESUME:"):
            n = int(msg.split(":")[3])
            play_uno(net, player_id, n)
        elif msg and msg.startswith("GAME:9:"):
            n = int(msg.split(":")[2])
            play_uno(net, player_id, n)
        elif msg and msg.startswith("GAME:10:RESUME:"):
            n = int(msg.split(":")[3])
            play_mafia(net, player_id, n)
        elif msg and msg.startswith("GAME:10:"):
            n = int(msg.split(":")[2])
            play_mafia(net, player_id, n)
        else:
            print(f"unknown game signal: {msg}")

def main():
    print("=== PYTHON LAN / BT GAMES ===")
    
    if not integrity.verify():
        print("\nDo you want to attempt to revert to a clean local version?")
        print("(This requires a backup .zip file to be in the 'utils/versions' folder)")
        ans = input("Revert now? (y/n): ").strip().lower()
        if ans == 'y':
            updater.revert_local()
        return
        
    if not require_readme():
        print("\nYou must read and accept the README to play.")
        return

    if not general_pledge():
        return

    username = ""
    while not username:
        username = input("username: ").strip()

        if username.lower() == "nosignal":
            import base64
            import crypto

            print("\n[SYSTEM] Creator identity recognized.")
            key = input("[SYSTEM] Enter legacy key: ")
            print("[SYSTEM] Decrypting archive...")

            try:
                with open(os.path.join(HERE, "legacy.txt"), "r", encoding="utf-8") as f:
                    blob = base64.b64decode(f.read().strip())
            except (OSError, ValueError):
                print("\n[SYSTEM] Legacy archive missing or corrupted.")
                sys.exit(1)

            try:
                message = crypto.decrypt_message(blob, key)
            except ValueError as e:
                print(f"\n[SYSTEM] Access denied: {e}")
                sys.exit(1)

            import time

            bar = "=" * 60
            print("\n[SYSTEM] Access granted. Incoming transmission...")
            print(f"\n{bar}\n")

            for i, ch in enumerate(message):
                sys.stdout.write(ch)
                sys.stdout.flush()
                if ch == "\n":
                    time.sleep(1.0)
                elif ch in ".!?" and (i + 1 == len(message) or message[i + 1] in " \n"):
                    time.sleep(0.7)
                else:
                    time.sleep(0.055)

            print(f"\n\n{bar}\n")
            input("press enter to exit...")
            sys.exit(0)

    while True:
        print(f"\nlogged in as {username}")
        print("1. Host a Game")
        print("2. Join a Game")
        print("3. Singleplayer")
        print("4. Fetch Update / Revert")
        print("5. Game Manual")
        print("6. Package for Sharing")
        print("7. Exit")

        c = input("select: ").strip()

        if c == '1':
            mode = ask_mode()
            net = None
            try:
                net = NetworkManager(mode=mode)
                select_game(net, 1, True, username)
            except (KeyboardInterrupt, OSError, ConnectionError, RuntimeError) as e:
                if not isinstance(e, KeyboardInterrupt):
                    print(f"network error: {e}")
            finally:
                if net: net.close()

        elif c == '2':
            mode = ask_mode()
            net = None
            try:
                net = NetworkManager(mode=mode)
                if mode == "bt":
                    addr = input("host bluetooth MAC (e.g. AA:BB:CC:DD:EE:FF): ").strip().replace('-', ':').upper()
                    endpoint = ask_int("bluetooth channel (leave blank for 4): ", default=4, min_val=1)
                else:
                    addr = input("host ip: ").strip()
                    endpoint = ask_int("port (leave blank for 5555): ", default=5555, min_val=1)
                net.join_game(addr, endpoint, username)
                select_game(net, net.player_id, False, username)
            except (KeyboardInterrupt, OSError, ConnectionError, RuntimeError) as e:
                if not isinstance(e, KeyboardInterrupt):
                    print(f"connection failed: {e}")
            finally:
                if net: net.close()

        elif c == '3':
            select_singleplayer(username)

        elif c == '4':
            print("\n--- UPDATE / REVERT ---")
            print("1. Fetch Update from Repo")
            print("2. Revert to Local Version (from utils/versions folder)")
            print("0. Cancel")
            sub = input("choice: ").strip()
            
            if sub == '1':
                updater.fetch_update()
            elif sub == '2':
                updater.revert_local()

        elif c == '5':
            show_manual()

        elif c == '6':
            pack_for_sharing()

        elif c == '7':
            break

if __name__ == "__main__":
    main()