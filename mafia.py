import os
import sys
import json
import random
import threading
import time

if os.name == 'nt':
    import msvcrt
else:
    import select

SAVE_FILE = "mafia_save.json"
SP_SAVE_FILE = "mafia_sp_save.json"


def save_game(data, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_save(path=SAVE_FILE):
    if os.path.exists(path):
        os.remove(path)


def assign_roles(n):
    if n <= 5:
        pool = ["Mafia", "Doctor", "Detective"] + ["Villager"] * (n - 3)
    elif n <= 8:
        pool = ["Mafia", "Mafia", "Doctor", "Detective"] + ["Villager"] * (n - 4)
    else:
        pool = ["Mafia", "Mafia", "Mafia", "Doctor", "Detective", "Jester"] + ["Villager"] * (n - 6)
    random.shuffle(pool)
    return {i + 1: pool[i] for i in range(n)}


def role_brief(role, mafia_partners=None):
    if role == "Mafia":
        extra = f" Partners: {', '.join(mafia_partners)}." if mafia_partners else " You are the lone Mafia."
        return f"ROLE: MAFIA (Eliminate Town until Mafia >= Town.{extra})"
    if role == "Doctor":
        return "ROLE: DOCTOR (Each night, pick 1 alive player to protect from Mafia attacks.)"
    if role == "Detective":
        return "ROLE: DETECTIVE (Each night, investigate 1 alive player to learn if they are MAFIA or INNOCENT.)"
    if role == "Jester":
        return "ROLE: JESTER (Trick the Town into voting YOU out during the day to win instantly!)"
    return "ROLE: VILLAGER (Deduce who the Mafia are during Day chat and vote them out.)"


def check_winner(alive, roles, lynched_jester=None):
    if lynched_jester is not None:
        return f"JESTER VICTORY! {lynched_jester} tricked the town into voting them out!"
    mafia_alive = [p for p in alive if roles[p] == "Mafia"]
    town_alive = [p for p in alive if roles[p] != "Mafia"]
    if not mafia_alive:
        return "TOWN VICTORY! All Mafia members have been eliminated!"
    if len(mafia_alive) >= len(town_alive):
        return "MAFIA VICTORY! Mafia now outnumbers or equals the remaining Town!"
    return None


def fmt_roster(names, alive):
    lines = []
    for p in sorted(names.keys()):
        status = "ALIVE" if p in alive else "DEAD"
        lines.append(f"  [{p}] {names[p]} ({status})")
    return "\n".join(lines)


def pick_alive_id(raw, alive, exclude=None):
    s = raw.strip()
    if s.isdigit():
        pid = int(s)
        if pid in alive and pid != exclude:
            return pid
    return None


def play_mafia_sp(username, resume_data=None):
    if resume_data:
        n = resume_data["n"]
        names = {int(k): v for k, v in resume_data["names"].items()}
        roles = {int(k): v for k, v in resume_data["roles"].items()}
        alive = resume_data["alive"]
        day_num = resume_data["day_num"]
        last_saved = resume_data.get("last_saved")
        suspicion = {int(k): v for k, v in resume_data["suspicion"].items()}
        known_mafia = resume_data.get("known_mafia", [])
        print(f"\n--- MAFIA SINGLEPLAYER RESUMED (Day {day_num}) ---")
    else:
        print("\n--- MAFIA SINGLEPLAYER ---")
        while True:
            raw_b = input("total players including you (4-10, blank=6)? ").strip()
            if raw_b == '':
                n = 6
                break
            if raw_b.isdigit() and 4 <= int(raw_b) <= 10:
                n = int(raw_b)
                break
            print("enter a number between 4 and 10")

        names = {1: username}
        for i in range(2, n + 1):
            names[i] = f"Bot {i - 1}"
        roles = assign_roles(n)
        alive = list(range(1, n + 1))
        day_num = 1
        last_saved = None
        suspicion = {p: 50 for p in range(1, n + 1)}
        known_mafia = []

    my_role = roles[1]
    partners = [f"{names[p]} [{p}]" for p in range(2, n + 1) if roles[p] == "Mafia"] if my_role == "Mafia" else []
    print("\n========================================")
    print(role_brief(my_role, partners))
    print("========================================")

    chat_lines_mafia = [
        "I think we should look closely at who's been quiet.",
        "Something feels off about {target}, they're deflecting.",
        "Let's not rush a random vote without info.",
        "I'm Town, focus on actual leads!",
        "Anyone have solid reads from last night?"
    ]
    chat_lines_town = [
        "Who was acting suspicious yesterday?",
        "I don't trust {target} at all right now.",
        "Doctor and Detective, stay sharp tonight.",
        "We need to vote carefully so Mafia doesn't get majority.",
        "{target} has been pushing weird narratives."
    ]

    try:
        while True:
            win = check_winner(alive, roles)
            if win:
                clear_save(SP_SAVE_FILE)
                print(f"\n{win}")
                print("Final Roles:")
                for p in range(1, n + 1):
                    print(f"  [{p}] {names[p]} -> {roles[p]}")
                return

            print(f"\n================ NIGHT {day_num} ================")
            print(fmt_roster(names, alive))

            mafia_target = None
            doc_target = None
            det_target = None

            if 1 in alive:
                if my_role == "Mafia":
                    while True:
                        raw = input("Mafia Night Action -- enter player# to eliminate (or 'pause'/'resign'): ").strip().lower()
                        if raw in ('pause', 'save'):
                            save_game({
                                "n": n, "names": {str(k): v for k, v in names.items()},
                                "roles": {str(k): v for k, v in roles.items()},
                                "alive": alive, "day_num": day_num, "last_saved": last_saved,
                                "suspicion": {str(k): v for k, v in suspicion.items()},
                                "known_mafia": known_mafia
                            }, SP_SAVE_FILE)
                            print(f"game paused and saved to {SP_SAVE_FILE}.")
                            return
                        if raw == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                clear_save(SP_SAVE_FILE)
                                return
                            continue
                        t = pick_alive_id(raw, alive)
                        if t and roles[t] != "Mafia":
                            mafia_target = t
                            break
                        print("pick an alive non-Mafia player number")
                elif my_role == "Doctor":
                    while True:
                        raw = input("Doctor Night Action -- enter player# to protect (or 'pause'/'resign'): ").strip().lower()
                        if raw in ('pause', 'save'):
                            save_game({
                                "n": n, "names": {str(k): v for k, v in names.items()},
                                "roles": {str(k): v for k, v in roles.items()},
                                "alive": alive, "day_num": day_num, "last_saved": last_saved,
                                "suspicion": {str(k): v for k, v in suspicion.items()},
                                "known_mafia": known_mafia
                            }, SP_SAVE_FILE)
                            print(f"game paused and saved to {SP_SAVE_FILE}.")
                            return
                        if raw == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                clear_save(SP_SAVE_FILE)
                                return
                            continue
                        t = pick_alive_id(raw, alive)
                        if t and t != last_saved:
                            doc_target = t
                            break
                        print("pick an alive player number (cannot protect the same person twice in a row)")
                elif my_role == "Detective":
                    while True:
                        raw = input("Detective Night Action -- enter player# to investigate (or 'pause'/'resign'): ").strip().lower()
                        if raw in ('pause', 'save'):
                            save_game({
                                "n": n, "names": {str(k): v for k, v in names.items()},
                                "roles": {str(k): v for k, v in roles.items()},
                                "alive": alive, "day_num": day_num, "last_saved": last_saved,
                                "suspicion": {str(k): v for k, v in suspicion.items()},
                                "known_mafia": known_mafia
                            }, SP_SAVE_FILE)
                            print(f"game paused and saved to {SP_SAVE_FILE}.")
                            return
                        if raw == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                clear_save(SP_SAVE_FILE)
                                return
                            continue
                        t = pick_alive_id(raw, alive, exclude=1)
                        if t:
                            det_target = t
                            res_txt = "MAFIA (SUSPICIOUS)" if roles[t] == "Mafia" else "INNOCENT"
                            print(f"[Investigation Result] {names[t]} [{t}] is {res_txt}!")
                            break
                        print("pick another alive player number")
                else:
                    input("You sleep through the night... (press Enter to continue): ")

            if mafia_target is None:
                non_mafia = [p for p in alive if roles[p] != "Mafia"]
                if non_mafia:
                    mafia_target = random.choice(non_mafia)

            doc_alive = [p for p in alive if roles[p] == "Doctor" and p != 1]
            if doc_alive and doc_target is None:
                choices = [p for p in alive if p != last_saved]
                if choices:
                    doc_target = random.choice(choices)
            last_saved = doc_target

            det_alive = [p for p in alive if roles[p] == "Detective" and p != 1]
            if det_alive:
                d_bot = det_alive[0]
                cands = [p for p in alive if p != d_bot and p not in known_mafia]
                if cands:
                    inspected = random.choice(cands)
                    if roles[inspected] == "Mafia":
                        known_mafia.append(inspected)
                        suspicion[inspected] = 95

            print(f"\n================ DAY {day_num} ================")
            if mafia_target and mafia_target != doc_target:
                alive.remove(mafia_target)
                print(f"MORNING NEWS: {names[mafia_target]} [{mafia_target}] was eliminated overnight! Their role was {roles[mafia_target]}.")
            else:
                print("MORNING NEWS: Nobody died last night!")

            win = check_winner(alive, roles)
            if win:
                clear_save(SP_SAVE_FILE)
                print(f"\n{win}")
                print("Final Roles:")
                for p in range(1, n + 1):
                    print(f"  [{p}] {names[p]} -> {roles[p]}")
                return

            print(fmt_roster(names, alive))
            print("Discussion open! Type messages to argue your case, or type '/vote' to start voting:")
            speakers = [p for p in alive if p != 1]
            random.shuffle(speakers)
            for sp in speakers[:min(4, len(speakers))]:
                others = [p for p in alive if p != sp]
                targ = random.choice(others)
                if roles[sp] == "Mafia":
                    non_m = [p for p in others if roles[p] != "Mafia"]
                    if non_m:
                        targ = random.choice(non_m)
                    line = random.choice(chat_lines_mafia).format(target=f"{names[targ]} [{targ}]")
                else:
                    if known_mafia and any(km in alive for km in known_mafia):
                        targ = next(km for km in known_mafia if km in alive)
                    line = random.choice(chat_lines_town).format(target=f"{names[targ]} [{targ}]")
                print(f"  {names[sp]}: {line}")

            if 1 in alive:
                while True:
                    msg = input(f"{username} (chat or '/vote'): ").strip()
                    if not msg:
                        continue
                    if msg.lower() in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        print(fmt_roster(names, alive))
                        continue
                    if msg.lower() in ('pause', 'save'):
                        save_game({
                            "n": n, "names": {str(k): v for k, v in names.items()},
                            "roles": {str(k): v for k, v in roles.items()},
                            "alive": alive, "day_num": day_num, "last_saved": last_saved,
                            "suspicion": {str(k): v for k, v in suspicion.items()},
                            "known_mafia": known_mafia
                        }, SP_SAVE_FILE)
                        print(f"game paused and saved to {SP_SAVE_FILE}.")
                        return
                    if msg.lower() == '/vote':
                        break
                    print(f"  {username}: {msg}")
                    for sp in speakers[:2]:
                        if random.random() < 0.6:
                            others = [p for p in alive if p != sp]
                            targ = random.choice(others)
                            reply_pool = chat_lines_mafia if roles[sp] == "Mafia" else chat_lines_town
                            print(f"  {names[sp]}: {random.choice(reply_pool).format(target=f'{names[targ]} [{targ}]')}")

            votes = {}
            if 1 in alive:
                while True:
                    raw_v = input("Cast your vote -- enter player# to eliminate or 'skip': ").strip().lower()
                    if raw_v == 'skip':
                        votes[1] = None
                        break
                    t = pick_alive_id(raw_v, alive, exclude=1)
                    if t:
                        votes[1] = t
                        suspicion[t] = min(100, suspicion[t] + 15)
                        break
                    print("enter an alive player number or 'skip'")

            for p in alive:
                if p == 1:
                    continue
                if roles[p] == "Mafia":
                    cands = [x for x in alive if roles[x] != "Mafia"]
                    votes[p] = max(cands, key=lambda x: suspicion[x]) if cands else None
                else:
                    km_alive = [x for x in known_mafia if x in alive and x != p]
                    if km_alive:
                        votes[p] = km_alive[0]
                    else:
                        cands = [x for x in alive if x != p]
                        votes[p] = max(cands, key=lambda x: (suspicion[x], random.random()))

            print("\n--- VOTE TALLY ---")
            tally = {}
            for voter, target in votes.items():
                t_lbl = f"{names[target]} [{target}]" if target else "Skip"
                print(f"  {names[voter]} voted -> {t_lbl}")
                if target is not None:
                    tally[target] = tally.get(target, 0) + 1

            lynched_jester = None
            if tally:
                top_votes = max(tally.values())
                leaders = [pid for pid, cnt in tally.items() if cnt == top_votes]
                if len(leaders) == 1 and top_votes > len(alive) // 2:
                    elim = leaders[0]
                    alive.remove(elim)
                    print(f"\nTHE TOWN VOTED OUT: {names[elim]} [{elim}]! Their role was {roles[elim]}.")
                    if roles[elim] == "Jester":
                        lynched_jester = names[elim]
                else:
                    print("\nNo majority reached — nobody was voted out today.")
            else:
                print("\nEveryone skipped — nobody was voted out today.")

            win = check_winner(alive, roles, lynched_jester=lynched_jester)
            if win:
                clear_save(SP_SAVE_FILE)
                print(f"\n{win}")
                print("Final Roles:")
                for p in range(1, n + 1):
                    print(f"  [{p}] {names[p]} -> {roles[p]}")
                return

            day_num += 1
    except KeyboardInterrupt:
        print("\ngame exited.")


def play_mafia(net, player_id, max_players, resume_data=None):
    if net.is_host:
        if resume_data:
            roles = {int(k): v for k, v in resume_data["roles"].items()}
            alive = resume_data["alive"]
            day_num = resume_data["day_num"]
            last_saved = resume_data.get("last_saved")
            print(f"\n--- MAFIA RESUMED ({max_players}p, Day {day_num}) ---")
            net.log(f"Game Resumed: Mafia ({max_players}p, Day {day_num})")
        else:
            roles = assign_roles(max_players)
            alive = list(range(1, max_players + 1))
            day_num = 1
            last_saved = None
            print(f"\n--- MAFIA ({max_players}p) ---")
            net.log(f"Game Started: Mafia ({max_players}p)")

        for p in range(1, max_players + 1):
            partners = [f"{net.names[m]} [{m}]" for m in range(1, max_players + 1) if roles[m] == "Mafia" and m != p] if roles[p] == "Mafia" else []
            brief = role_brief(roles[p], partners)
            if p == 1:
                print("\n========================================")
                print(brief)
                print("========================================")
            else:
                net.send_to_client(p - 2, f"ROLE:{brief}")

        try:
            while True:
                win = check_winner(alive, roles)
                if win:
                    clear_save()
                    reveal = "\n".join(f"  [{p}] {net.names[p]} -> {roles[p]}" for p in range(1, max_players + 1))
                    net.broadcast(f"PRINT:\nPRINT:{win}\nPRINT:Final Roles:\nPRINT:{reveal}\nQUIT:")
                    print(f"\n{win}\nFinal Roles:\n{reveal}")
                    net.log(f"Game Over: {win}")
                    return

                snapshot = {
                    "max_players": max_players,
                    "roles": {str(k): v for k, v in roles.items()},
                    "alive": alive,
                    "day_num": day_num,
                    "last_saved": last_saved
                }

                roster = fmt_roster(net.names, alive)
                night_hdr = f"\n================ NIGHT {day_num} ================"
                net.broadcast(f"PRINT:{night_hdr}")
                for rline in roster.split('\n'):
                    net.broadcast(f"PRINT:{rline}")
                print(night_hdr)
                print(roster)

                night_choices = {}
                lock = threading.Lock()
                abort_flag = {"action": None, "who": None}

                def collect_night_client(p):
                    cidx = p - 2
                    r = roles[p]
                    if p not in alive:
                        net.send_to_client(cidx, "PRINT:You are dead. Waiting for night to end...")
                        with lock:
                            night_choices[p] = None
                        return
                    if r == "Mafia":
                        net.send_to_client(cidx, "NIGHT:MAFIA")
                    elif r == "Doctor":
                        net.send_to_client(cidx, f"NIGHT:DOCTOR:{last_saved or 0}")
                    elif r == "Detective":
                        net.send_to_client(cidx, "NIGHT:DETECTIVE")
                    else:
                        net.send_to_client(cidx, "NIGHT:SLEEP")

                    while True:
                        rep = net.receive_from_client(cidx)
                        if not rep:
                            with lock:
                                abort_flag["action"] = "disconnect"
                                abort_flag["who"] = net.names[p]
                            return
                        if rep.lower() in ('pause', 'save'):
                            with lock:
                                abort_flag["action"] = "pause"
                                abort_flag["who"] = net.names[p]
                            return
                        if rep.lower() == 'resign':
                            with lock:
                                abort_flag["action"] = "resign"
                                abort_flag["who"] = net.names[p]
                            return
                        if rep == "DONE":
                            with lock:
                                night_choices[p] = None
                            return
                        if rep.startswith("TARGET:"):
                            try:
                                t = int(rep.split(":")[1])
                            except ValueError:
                                t = None
                            valid = False
                            if t in alive:
                                if r == "Mafia" and roles.get(t) != "Mafia":
                                    valid = True
                                elif r == "Doctor" and t != last_saved:
                                    valid = True
                                elif r == "Detective" and t != p:
                                    valid = True
                            if not valid:
                                net.send_to_client(cidx, f"PRINT:Invalid target. Pick an eligible alive player number.\nNIGHT:{r.upper()}{':' + str(last_saved or 0) if r == 'Doctor' else ''}")
                                continue
                            if r == "Detective":
                                res_txt = "MAFIA (SUSPICIOUS)" if roles[t] == "Mafia" else "INNOCENT"
                                net.send_to_client(cidx, f"PRINT:[Investigation Result] {net.names[t]} [{t}] is {res_txt}!")
                            with lock:
                                night_choices[p] = t
                            return

                threads = []
                for p in range(2, max_players + 1):
                    th = threading.Thread(target=collect_night_client, args=(p,), daemon=True)
                    th.start()
                    threads.append(th)

                if 1 in alive:
                    r1 = roles[1]
                    if r1 == "Mafia":
                        while True:
                            raw = input("Mafia Night Action -- player# to eliminate [pause/resign]: ").strip().lower()
                            if raw in ('pause', 'save'):
                                save_game(snapshot)
                                net.broadcast("PRINT:Host paused and saved the game.\nQUIT:")
                                print(f"game paused and saved to {SAVE_FILE}.")
                                return
                            if raw == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                    net.broadcast("PRINT:Host resigned! Game over.\nQUIT:")
                                    clear_save()
                                    return
                                continue
                            t = pick_alive_id(raw, alive)
                            if t and roles[t] != "Mafia":
                                night_choices[1] = t
                                break
                            print("pick an alive non-Mafia player number")
                    elif r1 == "Doctor":
                        while True:
                            raw = input("Doctor Night Action -- player# to protect [pause/resign]: ").strip().lower()
                            if raw in ('pause', 'save'):
                                save_game(snapshot)
                                net.broadcast("PRINT:Host paused and saved the game.\nQUIT:")
                                print(f"game paused and saved to {SAVE_FILE}.")
                                return
                            if raw == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                    net.broadcast("PRINT:Host resigned! Game over.\nQUIT:")
                                    clear_save()
                                    return
                                continue
                            t = pick_alive_id(raw, alive)
                            if t and t != last_saved:
                                night_choices[1] = t
                                break
                            print("pick an alive player number (cannot protect same person twice in a row)")
                    elif r1 == "Detective":
                        while True:
                            raw = input("Detective Night Action -- player# to investigate [pause/resign]: ").strip().lower()
                            if raw in ('pause', 'save'):
                                save_game(snapshot)
                                net.broadcast("PRINT:Host paused and saved the game.\nQUIT:")
                                print(f"game paused and saved to {SAVE_FILE}.")
                                return
                            if raw == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                    net.broadcast("PRINT:Host resigned! Game over.\nQUIT:")
                                    clear_save()
                                    return
                                continue
                            t = pick_alive_id(raw, alive, exclude=1)
                            if t:
                                res_txt = "MAFIA (SUSPICIOUS)" if roles[t] == "Mafia" else "INNOCENT"
                                print(f"[Investigation Result] {net.names[t]} [{t}] is {res_txt}!")
                                night_choices[1] = t
                                break
                            print("pick another alive player number")
                    else:
                        input("You sleep through the night... (press Enter): ")
                        night_choices[1] = None
                else:
                    print("You are dead. Waiting for night actions...")
                    night_choices[1] = None

                print("waiting for remaining players to finish night actions...")
                for th in threads:
                    th.join()

                if abort_flag["action"] == "disconnect":
                    save_game(snapshot)
                    net.broadcast(f"PRINT:{abort_flag['who']} disconnected. Game saved.\nQUIT:")
                    print(f"{abort_flag['who']} disconnected. saved to {SAVE_FILE}.")
                    return
                if abort_flag["action"] == "pause":
                    save_game(snapshot)
                    net.broadcast(f"PRINT:{abort_flag['who']} paused and saved the game.\nQUIT:")
                    print(f"{abort_flag['who']} paused. saved to {SAVE_FILE}.")
                    return
                if abort_flag["action"] == "resign":
                    net.broadcast(f"PRINT:{abort_flag['who']} resigned! Game over.\nQUIT:")
                    clear_save()
                    return

                mafia_picks = [night_choices[p] for p in alive if roles[p] == "Mafia" and night_choices.get(p)]
                mafia_target = random.choice(mafia_picks) if mafia_picks else None
                doc_picks = [night_choices[p] for p in alive if roles[p] == "Doctor" and night_choices.get(p)]
                doc_target = doc_picks[0] if doc_picks else None
                last_saved = doc_target

                day_hdr = f"\n================ DAY {day_num} ================"
                net.broadcast(f"PRINT:{day_hdr}")
                print(day_hdr)

                if mafia_target and mafia_target != doc_target:
                    alive.remove(mafia_target)
                    news = f"MORNING NEWS: {net.names[mafia_target]} [{mafia_target}] was eliminated overnight! Their role was {roles[mafia_target]}."
                else:
                    news = "MORNING NEWS: Nobody died last night!"
                net.broadcast(f"PRINT:{news}")
                print(news)
                net.log(f"Day {day_num}: {news}")

                win = check_winner(alive, roles)
                if win:
                    clear_save()
                    reveal = "\n".join(f"  [{p}] {net.names[p]} -> {roles[p]}" for p in range(1, max_players + 1))
                    net.broadcast(f"PRINT:\nPRINT:{win}\nPRINT:Final Roles:\nPRINT:{reveal}\nQUIT:")
                    print(f"\n{win}\nFinal Roles:\n{reveal}")
                    net.log(f"Game Over: {win}")
                    return

                roster = fmt_roster(net.names, alive)
                for rline in roster.split('\n'):
                    net.broadcast(f"PRINT:{rline}")
                print(roster)

                disc_intro = "LIVE DISCUSSION OPEN -- Everyone can type messages simultaneously! Type '/vote' when ready to vote."
                net.broadcast(f"PRINT:{disc_intro}")
                print(disc_intro)

                ready_to_vote = set()
                disc_active = threading.Event()
                disc_active.set()

                for p in range(2, max_players + 1):
                    if p in alive:
                        net.send_to_client(p - 2, "DISCUSS_START:")
                    else:
                        net.send_to_client(p - 2, "PRINT:(You are dead -- observing discussion)")

                def discuss_reader(p):
                    cidx = p - 2
                    pname = net.names[p]
                    while disc_active.is_set():
                        msg = net.receive_from_client(cidx)
                        if not msg:
                            with lock:
                                abort_flag["action"] = "disconnect"
                                abort_flag["who"] = pname
                            disc_active.clear()
                            return
                        if not disc_active.is_set():
                            return
                        if msg == "READY_VOTE":
                            with lock:
                                ready_to_vote.add(p)
                                rem = len([x for x in alive if x not in ready_to_vote])
                            status_msg = f"[Vote Check] {pname} is ready to vote ({len(ready_to_vote)}/{len(alive)} ready)."
                            net.broadcast(f"PRINT:{status_msg}")
                            print(status_msg)
                            if rem == 0:
                                disc_active.clear()
                            return
                        if msg.startswith("CHAT:"):
                            line = msg[5:]
                            net.broadcast(f"PRINT:{line}")
                            print(line)
                            net.log(f"Chat: {line}")

                d_threads = []
                for p in range(2, max_players + 1):
                    if p in alive:
                        th = threading.Thread(target=discuss_reader, args=(p,), daemon=True)
                        th.start()
                        d_threads.append(th)

                if 1 in alive:
                    print("(Type message to chat, '/vote' when ready, or '/startvote' as Host to open ballot immediately)")
                    while disc_active.is_set():
                        raw = input().strip()
                        if not disc_active.is_set():
                            break
                        if not raw:
                            continue
                        if raw.lower() in ('clear', 'cls'):
                            os.system('cls' if os.name == 'nt' else 'clear')
                            print(fmt_roster(net.names, alive))
                            continue
                        if raw.lower() == '/startvote':
                            disc_active.clear()
                            break
                        if raw.lower() == '/vote':
                            with lock:
                                ready_to_vote.add(1)
                                rem = len([x for x in alive if x not in ready_to_vote])
                            status_msg = f"[Vote Check] {net.names[1]} is ready to vote ({len(ready_to_vote)}/{len(alive)} ready)."
                            net.broadcast(f"PRINT:{status_msg}")
                            print(status_msg)
                            if rem == 0:
                                disc_active.clear()
                                break
                            print("waiting for others to type '/vote' (or type '/startvote' to force ballot)...")
                            while disc_active.is_set():
                                time.sleep(0.2)
                            break
                        line = f"  {net.names[1]}: {raw}"
                        net.broadcast(f"PRINT:{line}")
                        print(line)
                        net.log(f"Chat: {line}")
                else:
                    print("(You are dead -- watching live discussion...)")
                    while disc_active.is_set():
                        time.sleep(0.2)

                disc_active.clear()
                net.broadcast("DISCUSS_END:")
                for th in d_threads:
                    th.join(timeout=0.5)

                if abort_flag["action"] == "disconnect":
                    save_game(snapshot)
                    net.broadcast(f"PRINT:{abort_flag['who']} disconnected. Game saved.\nQUIT:")
                    print(f"{abort_flag['who']} disconnected. saved to {SAVE_FILE}.")
                    return

                net.broadcast("PRINT:\nPRINT:--- VOTING BALLOT OPEN ---")
                print("\n--- VOTING BALLOT OPEN ---")

                votes = {}

                def collect_vote_client(p):
                    cidx = p - 2
                    if p not in alive:
                        return
                    net.send_to_client(cidx, "VOTE_REQ:")
                    while True:
                        rep = net.receive_from_client(cidx)
                        if not rep:
                            with lock:
                                abort_flag["action"] = "disconnect"
                                abort_flag["who"] = net.names[p]
                            return
                        if rep.startswith("VOTE:"):
                            val = rep.split(":")[1]
                            if val == "SKIP":
                                with lock:
                                    votes[p] = None
                                return
                            try:
                                t = int(val)
                            except ValueError:
                                t = None
                            if t in alive and t != p:
                                with lock:
                                    votes[p] = t
                                return
                            net.send_to_client(cidx, "PRINT:Invalid vote. Enter another alive player number or 'skip'.\nVOTE_REQ:")

                v_threads = []
                for p in range(2, max_players + 1):
                    if p in alive:
                        th = threading.Thread(target=collect_vote_client, args=(p,), daemon=True)
                        th.start()
                        v_threads.append(th)

                if 1 in alive:
                    while True:
                        raw_v = input("Cast your vote -- enter player# to eliminate or 'skip': ").strip().lower()
                        if raw_v == 'skip':
                            votes[1] = None
                            break
                        t = pick_alive_id(raw_v, alive, exclude=1)
                        if t:
                            votes[1] = t
                            break
                        print("enter an alive player number or 'skip'")

                print("waiting for remaining ballots...")
                for th in v_threads:
                    th.join()

                if abort_flag["action"] == "disconnect":
                    save_game(snapshot)
                    net.broadcast(f"PRINT:{abort_flag['who']} disconnected. Game saved.\nQUIT:")
                    print(f"{abort_flag['who']} disconnected. saved to {SAVE_FILE}.")
                    return

                net.broadcast("PRINT:\nPRINT:--- VOTE TALLY ---")
                print("\n--- VOTE TALLY ---")
                tally = {}
                for voter in sorted(votes.keys()):
                    target = votes[voter]
                    t_lbl = f"{net.names[target]} [{target}]" if target else "Skip"
                    vline = f"  {net.names[voter]} voted -> {t_lbl}"
                    net.broadcast(f"PRINT:{vline}")
                    print(vline)
                    if target is not None:
                        tally[target] = tally.get(target, 0) + 1

                lynched_jester = None
                if tally:
                    top_votes = max(tally.values())
                    leaders = [pid for pid, cnt in tally.items() if cnt == top_votes]
                    if len(leaders) == 1 and top_votes > len(alive) // 2:
                        elim = leaders[0]
                        alive.remove(elim)
                        out_msg = f"\nTHE TOWN VOTED OUT: {net.names[elim]} [{elim}]! Their role was {roles[elim]}."
                        if roles[elim] == "Jester":
                            lynched_jester = net.names[elim]
                    else:
                        out_msg = "\nNo majority reached -- nobody was voted out today."
                else:
                    out_msg = "\nEveryone skipped -- nobody was voted out today."

                net.broadcast(f"PRINT:{out_msg}")
                print(out_msg)
                net.log(f"Day {day_num} Vote: {out_msg.strip()}")

                win = check_winner(alive, roles, lynched_jester=lynched_jester)
                if win:
                    clear_save()
                    reveal = "\n".join(f"  [{p}] {net.names[p]} -> {roles[p]}" for p in range(1, max_players + 1))
                    net.broadcast(f"PRINT:\nPRINT:{win}\nPRINT:Final Roles:\nPRINT:{reveal}\nQUIT:")
                    print(f"\n{win}\nFinal Roles:\n{reveal}")
                    net.log(f"Game Over: {win}")
                    return

                day_num += 1
        except KeyboardInterrupt:
            print("\ngame aborted by host.")

    else:
        in_discuss = threading.Event()
        try:
            while True:
                data = net.receive()
                if not data:
                    print("host disconnected.")
                    return
                for line in data.split('\n'):
                    if not line:
                        continue
                    if line.startswith("ROLE:"):
                        print("\n========================================")
                        print(line[5:])
                        print("========================================")
                    elif line.startswith("PRINT:"):
                        print(line[6:])
                    elif line.startswith("NIGHT:"):
                        parts = line.split(":")
                        kind = parts[1]
                        if kind == "SLEEP":
                            input("You sleep through the night... (press Enter): ")
                            net.send_to_host("DONE")
                        elif kind == "MAFIA":
                            while True:
                                raw = input("Mafia Night Action -- player# to eliminate [pause/resign]: ").strip().lower()
                                if raw in ('pause', 'save', 'resign'):
                                    net.send_to_host(raw)
                                    break
                                if raw.isdigit() and int(raw) >= 1:
                                    net.send_to_host(f"TARGET:{int(raw)}")
                                    break
                                print("enter a valid player number")
                        elif kind == "DOCTOR":
                            forbidden = int(parts[2])
                            while True:
                                raw = input("Doctor Night Action -- player# to protect [pause/resign]: ").strip().lower()
                                if raw in ('pause', 'save', 'resign'):
                                    net.send_to_host(raw)
                                    break
                                if raw.isdigit() and int(raw) >= 1 and int(raw) != forbidden:
                                    net.send_to_host(f"TARGET:{int(raw)}")
                                    break
                                print("enter an alive player number (cannot protect same person twice in a row)")
                        elif kind == "DETECTIVE":
                            while True:
                                raw = input("Detective Night Action -- player# to investigate [pause/resign]: ").strip().lower()
                                if raw in ('pause', 'save', 'resign'):
                                    net.send_to_host(raw)
                                    break
                                if raw.isdigit() and int(raw) >= 1 and int(raw) != player_id:
                                    net.send_to_host(f"TARGET:{int(raw)}")
                                    break
                                print("enter another alive player number")
                    elif line.startswith("DISCUSS_START:"):
                        in_discuss.set()

                        def client_chat_sender():
                            print("(Type message anytime to chat, or '/vote' when ready to vote)")
                            buf = []
                            while in_discuss.is_set():
                                msg = None
                                if os.name == 'nt':
                                    if msvcrt.kbhit():
                                        ch = msvcrt.getwch()
                                        if ch in ('\r', '\n'):
                                            print()
                                            msg = ''.join(buf).strip()
                                            buf.clear()
                                        elif ch == '\b':
                                            if buf:
                                                buf.pop()
                                                sys.stdout.write('\b \b')
                                                sys.stdout.flush()
                                        elif ch == '\x03':
                                            raise KeyboardInterrupt
                                        else:
                                            buf.append(ch)
                                            sys.stdout.write(ch)
                                            sys.stdout.flush()
                                    else:
                                        time.sleep(0.05)
                                else:
                                    rlist, _, _ = select.select([sys.stdin], [], [], 0.05)
                                    if rlist:
                                        line_in = sys.stdin.readline()
                                        if line_in:
                                            msg = line_in.strip()

                                if msg is None or not in_discuss.is_set():
                                    continue
                                if not msg:
                                    continue
                                if msg.lower() in ('clear', 'cls'):
                                    os.system('cls' if os.name == 'nt' else 'clear')
                                    continue
                                if msg.lower() == '/vote':
                                    net.send_to_host("READY_VOTE")
                                    print("Marked ready! Waiting for others to finish chatting...")
                                    break
                                net.send_to_host(f"CHAT:  {net.names[player_id]}: {msg}")

                        threading.Thread(target=client_chat_sender, daemon=True).start()
                    elif line.startswith("DISCUSS_END:"):
                        in_discuss.clear()
                    elif line.startswith("VOTE_REQ:"):
                        in_discuss.clear()
                        while True:
                            raw_v = input("Cast your vote -- enter player# to eliminate or 'skip': ").strip().lower()
                            if raw_v == 'skip':
                                net.send_to_host("VOTE:SKIP")
                                break
                            if raw_v.isdigit() and int(raw_v) >= 1 and int(raw_v) != player_id:
                                net.send_to_host(f"VOTE:{int(raw_v)}")
                                break
                            print("enter another alive player number or 'skip'")
                    elif line.startswith("QUIT:"):
                        in_discuss.clear()
                        return
        except KeyboardInterrupt:
            print("\ndisconnected.")