import os
import json
import time
import random
from consent import ask_pledge

SAVE_FILE = "roulette_save.json"
SP_SAVE_FILE = "roulette_sp_save.json"
SAFE_MODE = False

DISCLAIMER = (
    "DISCLAIMER: This is purely a fictional terminal game. No self harm or real life danger is\n"
    "endorsed in any way, and NOSIGNAL IS NOT RESPONSIBLE FOR ANYONE'S ACTIONS.\n"
    "Heads up: something \"interesting\" will happen if you get eliminated.\n"
    "If you're too much of a chicken, you can turn on safe mode by going into\n"
    "roulette.py and toggling SAFE_MODE to True."
)


def print_disclaimer():
    print("\n" + "=" * 70)
    print(DISCLAIMER)
    print("=" * 70 + "\n")


def check_consent():
    print_disclaimer()

    if SAFE_MODE:
        return True

    body = (
        "\nBefore you play Russian Roulette, you need to agree to this:\n"
        "  - You understand that getting eliminated will SHUT DOWN the PC you are\n"
        "    playing on, and anything unsaved will be lost.\n"
        "  - You accept that consequence and will not hold NoSignal or anyone else\n"
        "    responsible for it.\n"
        "  - You are responsible for any unsaved work or file corruption etc which happens due to the shutdown\n"
        "  - You are not using this to harm yourself or anyone else."
    )
    declined = (
        "\nUnderstood. Russian Roulette will not run without that agreement.\n"
        "If you want to play without the shutdown, open roulette.py and set\n"
        "SAFE_MODE = True. Delete consent.json if you change your mind."
    )
    return ask_pledge("roulette", body, declined)


def save_game(data, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def clear_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)

def shutdown_pc(is_host=False):
    print("\n*BANG* You found the bullet.")

    if is_host:
        print("[HOST PROTECTED] not shutting down the host.")
        return

    if SAFE_MODE:
        print("[SAFE MODE] returning to menu instead of shutting down.")
        return

    print("shutting down...")
    os.system("shutdown /s /t 1")

def play_roulette(net, player_id, max_players, resume_data=None):
    if not check_consent():
        return
    if net.is_host:
        if resume_data:
            chambers = resume_data["chambers"]
            bullet = resume_data["bullet"]
            avail = list(resume_data["avail"])
            round_num = resume_data["round_num"]
            alive = list(resume_data["alive"])
            if "names" in resume_data:
                saved_names = {int(k): v for k, v in resume_data["names"].items()}
                surviving_client_ids = [pid for pid in alive if pid != 1]
                new_names = {1: net.names[1]}
                for idx, old_pid in enumerate(surviving_client_ids):
                    if idx + 2 in net.names:
                        new_names[old_pid] = net.names[idx + 2]
                    else:
                        new_names[old_pid] = saved_names.get(old_pid, f"Player{old_pid}")
                net.names = new_names
            print(f"\n--- RUSSIAN ROULETTE RESUMED (Round {round_num}, {len(avail)}/{chambers} chambers left) ---")
            net.log(f"Game Resumed: Russian Roulette | Round {round_num} | Avail: {avail}")
        else:
            net.log(f"Game Started: Russian Roulette | Players: {max_players}")
            print("\n--- RUSSIAN ROULETTE (HOST) ---")
            while True:
                try:
                    chambers = int(input("total chambers (e.g. 6): "))
                    if chambers >= max_players:
                        break
                    print(f"need at least {max_players} chambers for {max_players} players")
                except ValueError:
                    print("enter a valid number")

            net.log(f"Chamber count set to {chambers}")
            alive = list(range(1, max_players + 1))
            bullet = random.randint(1, chambers)
            avail = list(range(1, chambers + 1))
            round_num = 1

        print("commands during pick: chamber number, 'say <msg>', 'clear'/'cls', 'pause', or 'resign'")

        try:
            while len(alive) > 1:
                if len(avail) < len(alive):
                    bullet = random.randint(1, chambers)
                    avail = list(range(1, chambers + 1))
                    net.broadcast("PRINT:\nPRINT:[cylinder spun & reset]")
                    print("\n[cylinder spun & reset]")

                round_snapshot = {
                    "chambers": chambers,
                    "bullet": bullet,
                    "avail": list(avail),
                    "round_num": round_num,
                    "alive": list(alive),
                    "names": {str(k): v for k, v in net.names.items()}
                }

                header = f"\n--- ROUND {round_num} ({len(avail)}/{chambers} chambers left) ---"
                net.broadcast(f"PRINT:{header}")
                print(header)
                net.log(f"--- Round {round_num} Start | Alive: {len(alive)} | Avail: {avail} ---")

                picks = {}

                for p in list(alive):
                    if len(alive) <= 1:
                        break
                    pname = net.names[p]
                    prompt = f"PRINT:Available chambers: {avail}\nINPUT:{pname}, pick a chamber (or 'say'/'pause'/'resign'): "

                    if p == 1:
                        while True:
                            raw = input(f"Available chambers: {avail}\n{pname} (Host), pick a chamber (or 'say'/'pause'/'resign'): ").strip()
                            if raw.lower().startswith("say "):
                                msg = f"CHAT:{pname}: {raw[4:]}"
                                net.broadcast(f"PRINT:{msg[5:]}")
                                print(msg[5:])
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                continue
                            if raw.lower() in ('pause', 'save'):
                                save_game(round_snapshot)
                                net.broadcast("PRINT:Host paused and saved the game.\nQUIT:")
                                print(f"game paused and saved to {SAVE_FILE}.")
                                net.log(f"Game Paused: Round {round_num}")
                                return
                            if raw.lower() == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                    net.broadcast(f"PRINT:{pname} (Host) resigned! Game over.\nQUIT:")
                                    print("you resigned.")
                                    net.log(f"Game Over: {pname} resigned.")
                                    clear_save()
                                    return
                                continue
                            try:
                                choice = int(raw)
                                if choice in avail:
                                    break
                                print("already tried or invalid, pick from available")
                            except ValueError:
                                print("enter a number, 'say', 'pause', or 'resign'")
                    else:
                        cidx = [pid for pid in alive if pid != 1].index(p) if resume_data else (p - 2)
                        net.send_to_client(cidx, prompt)
                        while True:
                            reply = net.receive_from_client(cidx)
                            if not reply:
                                print(f"{pname} disconnected.")
                                net.log(f"Disconnect: {pname} left the game.")
                                alive.remove(p)
                                break
                            if reply.startswith("CHAT:"):
                                net.broadcast(f"PRINT:{reply[5:]}")
                                print(reply[5:])
                                continue
                            if reply.lower() in ('pause', 'save'):
                                save_game(round_snapshot)
                                net.broadcast(f"PRINT:{pname} paused and saved the game.\nQUIT:")
                                print(f"{pname} paused the game. saved to {SAVE_FILE}.")
                                net.log(f"Game Paused: {pname} at Round {round_num}")
                                return
                            if reply.lower() == 'resign':
                                net.broadcast(f"PRINT:{pname} resigned and left the table!")
                                print(f"{pname} resigned!")
                                net.log(f"Action: {pname} resigned.")
                                net.send_to_client(cidx, "PRINT:you resigned.\nQUIT:")
                                alive.remove(p)
                                break
                            try:
                                choice = int(reply)
                                if choice in avail:
                                    net.send_to_client(cidx, "PRINT:locked in, waiting on others...")
                                    break
                                net.send_to_client(cidx, f"PRINT:invalid or already used ({avail}).\nINPUT:try again: ")
                            except ValueError:
                                net.send_to_client(cidx, "PRINT:needs to be a number.\nINPUT:try again: ")

                    if p in alive:
                        picks[p] = choice
                        avail.remove(choice)
                        msg = f"PRINT:{pname} pulled the trigger on chamber {choice}."
                        net.broadcast(msg)
                        print(msg[6:])
                        net.log(f"Action: {pname} selected chamber {choice}")

                if len(alive) <= 1:
                    break

                time.sleep(1.5)

                loser = None
                for p, choice in picks.items():
                    if choice == bullet:
                        loser = p
                        break

                if loser:
                    lname = net.names[loser]
                    net.log(f"Result: Bullet was in chamber {bullet} — {lname} hit!")
                    net.broadcast(f"PRINT:\nPRINT:*BANG!* Chamber {bullet} had the bullet!")
                    print(f"\n*BANG!* Chamber {bullet} had the bullet!")
                    time.sleep(1)

                    if loser == 1:
                        net.broadcast(f"PRINT:{lname} (Host) was shot! game over for everyone.\nQUIT:")
                        net.log(f"Fatality: {lname} (Host). Host is protected; ending game without shutdown.")
                        clear_save()
                        shutdown_pc(is_host=True)
                        return
                    else:
                        net.broadcast(f"PRINT:{lname} was shot! Cylinder reloads to {chambers} chambers.")
                        print(f"{lname} was shot! Cylinder reloads to {chambers} chambers.")
                        net.log(f"Fatality: {lname}. Resetting cylinder.")
                        loser_cidx = [pid for pid in alive if pid != 1].index(loser) if resume_data else (loser - 2)
                        net.send_to_client(loser_cidx, "SHUTDOWN:")
                        alive.remove(loser)

                        bullet = random.randint(1, chambers)
                        avail = list(range(1, chambers + 1))
                else:
                    used_list = [c for c in range(1, chambers + 1) if c not in avail]
                    net.log(f"Result: All survived. Used chambers so far: {used_list}")
                    net.broadcast(f"PRINT:\nPRINT:*CLICK* Empty! Chambers {used_list} are spent and stay locked.")
                    print(f"\n*CLICK* Empty! Chambers {used_list} are spent and stay locked.")

                round_num += 1
                time.sleep(1)

            clear_save()
            if len(alive) == 1:
                winner = alive[0]
                wname = net.names[winner]
                net.log(f"Game Over. Winner: {wname}")
                if winner == 1:
                    print(f"\n{wname}, you survived! you win.")
                else:
                    win_cidx = [pid for pid in alive if pid != 1].index(winner) if resume_data else (winner - 2)
                    net.send_to_client(win_cidx, f"PRINT:\nPRINT:{wname}, you survived! you win.\nQUIT:")
                    print(f"{wname} wins.")
        except KeyboardInterrupt:
            print("\ngame aborted by host.")

    else:
        print("\nconnected. waiting on host...")
        try:
            while True:
                data = net.receive()
                if not data:
                    print("host disconnected.")
                    break

                for cmd in data.split('\n'):
                    if cmd.startswith("PRINT:"):
                        print(cmd[6:])
                    elif cmd.startswith("INPUT:"):
                        while True:
                            ans = input(cmd[6:]).strip()
                            if not ans:
                                continue
                            if ans.lower().startswith("say "):
                                chat_msg = f"CHAT:{net.names[player_id]}: {ans[4:]}"
                                net.send_to_host(chat_msg)
                                continue
                            if ans.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                continue
                            if ans.lower() == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() != 'y':
                                    continue
                            net.send_to_host(ans)
                            break
                    elif cmd.startswith("SHUTDOWN:"):
                        shutdown_pc(is_host=False)
                        return
                    elif cmd.startswith("QUIT:"):
                        return
        except KeyboardInterrupt:
            print("\ndisconnected.")

def play_roulette_sp(username, resume_data=None):
    if not check_consent():
        return
    if resume_data:
        chambers = resume_data["chambers"]
        bullet = resume_data["bullet"]
        avail = list(resume_data["avail"])
        round_num = resume_data["round_num"]
        alive = list(resume_data["alive"])
        names = {int(k): v for k, v in resume_data["names"].items()}
        print(f"\n--- RUSSIAN ROULETTE SINGLEPLAYER RESUMED (Round {round_num}) ---")
    else:
        print("\n--- RUSSIAN ROULETTE SINGLEPLAYER ---")
        while True:
            try:
                total_p = int(input("total players including you (e.g. 2-6): "))
                if total_p >= 2:
                    break
                print("need at least 2 players")
            except ValueError:
                print("enter a valid number")
        while True:
            try:
                chambers = int(input(f"total chambers (at least {total_p}): "))
                if chambers >= total_p:
                    break
                print(f"need at least {total_p} chambers")
            except ValueError:
                print("enter a valid number")
        alive = list(range(1, total_p + 1))
        names = {1: username}
        for i in range(2, total_p + 1):
            names[i] = f"Bot {i - 1}"
        bullet = random.randint(1, chambers)
        avail = list(range(1, chambers + 1))
        round_num = 1

    print("commands: chamber number, 'clear'/'cls', 'pause', 'resign'")

    try:
        while len(alive) > 1 and 1 in alive:
            if len(avail) < len(alive):
                bullet = random.randint(1, chambers)
                avail = list(range(1, chambers + 1))
                print("\n[cylinder spun & reset]")

            snapshot = {
                "chambers": chambers,
                "bullet": bullet,
                "avail": list(avail),
                "round_num": round_num,
                "alive": list(alive),
                "names": {str(k): v for k, v in names.items()}
            }

            print(f"\n--- ROUND {round_num} ({len(avail)}/{chambers} chambers left) ---")
            picks = {}

            for p in list(alive):
                if len(alive) <= 1:
                    break
                pname = names[p]
                if p == 1:
                    while True:
                        raw = input(f"Available chambers: {avail}\n{pname}, pick a chamber: ").strip()
                        if raw.lower() in ('clear', 'cls'):
                            os.system('cls' if os.name == 'nt' else 'clear')
                            continue
                        if raw.lower() in ('pause', 'save'):
                            save_game(snapshot, SP_SAVE_FILE)
                            print(f"game paused and saved to {SP_SAVE_FILE}.")
                            return
                        if raw.lower() == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                print("you resigned.")
                                if os.path.exists(SP_SAVE_FILE):
                                    os.remove(SP_SAVE_FILE)
                                return
                            continue
                        try:
                            choice = int(raw)
                            if choice in avail:
                                break
                            print("already tried or invalid, pick from available")
                        except ValueError:
                            print("enter a number, 'clear', 'pause', or 'resign'")
                else:
                    choice = random.choice(avail)

                picks[p] = choice
                avail.remove(choice)
                print(f"{pname} pulled the trigger on chamber {choice}.")

            time.sleep(1.2)

            loser = None
            for p, choice in picks.items():
                if choice == bullet:
                    loser = p
                    break

            if loser:
                lname = names[loser]
                print(f"\n*BANG!* Chamber {bullet} had the bullet!")
                time.sleep(0.8)
                if loser == 1:
                    if os.path.exists(SP_SAVE_FILE):
                        os.remove(SP_SAVE_FILE)
                    shutdown_pc(is_host=False)
                    return
                else:
                    print(f"{lname} was eliminated! Cylinder reloads to {chambers} chambers.")
                    alive.remove(loser)
                    bullet = random.randint(1, chambers)
                    avail = list(range(1, chambers + 1))
            else:
                used_list = [c for c in range(1, chambers + 1) if c not in avail]
                print(f"\n*CLICK* Empty! Chambers {used_list} are spent and stay locked.")

            round_num += 1
            time.sleep(0.8)

        if os.path.exists(SP_SAVE_FILE):
            os.remove(SP_SAVE_FILE)
        if alive == [1]:
            print(f"\n{username}, you survived! you win.")
    except KeyboardInterrupt:
        print("\ngame exited.")