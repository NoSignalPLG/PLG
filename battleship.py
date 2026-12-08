import os
import json
import random

SAVE_FILE = "battleship_save.json"
SP_SAVE_FILE = "battleship_sp_save.json"
SIZE = 8
ROWS = "ABCDEFGH"
SHIPS = [("Carrier", 4), ("Battleship", 3), ("Submarine", 3), ("Destroyer", 2)]


def save_game(data, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_save(path=SAVE_FILE):
    if os.path.exists(path):
        os.remove(path)


def parse_coord(raw):
    s = raw.strip().upper().replace(' ', '')
    if len(s) != 2 or s[0] not in ROWS or not s[1].isdigit():
        return None
    col = int(s[1]) - 1
    if not (0 <= col < SIZE):
        return None
    return ROWS.index(s[0]), col


def coord_str(r, c):
    return f"{ROWS[r]}{c + 1}"


def can_place(grid, r, c, length, horiz):
    for i in range(length):
        nr = r if horiz else r + i
        nc = c + i if horiz else c
        if not (0 <= nr < SIZE and 0 <= nc < SIZE) or grid[nr][nc] != '~':
            return False
    return True


def place_ship_coords(r, c, length, horiz):
    return [(r, c + i) if horiz else (r + i, c) for i in range(length)]


def random_fleet():
    grid = [['~'] * SIZE for _ in range(SIZE)]
    fleet = {}
    for name, length in SHIPS:
        while True:
            horiz = random.choice([True, False])
            r = random.randint(0, SIZE - 1)
            c = random.randint(0, SIZE - 1)
            if can_place(grid, r, c, length, horiz):
                coords = place_ship_coords(r, c, length, horiz)
                for sr, sc in coords:
                    grid[sr][sc] = name[0]
                fleet[name] = [list(pt) for pt in coords]
                break
    return grid, fleet


def setup_fleet(player_name):
    while True:
        choice = input(f"{player_name}, ship placement [1. Auto-Random  2. Manual] (blank=1): ").strip()
        if choice in ('', '1'):
            grid, fleet = random_fleet()
            print_boards(grid, [['~'] * SIZE for _ in range(SIZE)])
            if input("keep this layout? (y/n, blank=y): ").strip().lower() in ('', 'y'):
                return grid, fleet
        elif choice == '2':
            grid = [['~'] * SIZE for _ in range(SIZE)]
            fleet = {}
            for name, length in SHIPS:
                print_boards(grid, [['~'] * SIZE for _ in range(SIZE)])
                while True:
                    raw = input(f"place {name} (len {length}) as '<coord> <h/v>' (e.g. B3 h): ").strip().lower()
                    parts = raw.split()
                    if len(parts) != 2 or parts[1] not in ('h', 'v'):
                        print("format: B3 h or D5 v")
                        continue
                    pt = parse_coord(parts[0])
                    if not pt:
                        print("invalid coordinate (A1-H8)")
                        continue
                    horiz = (parts[1] == 'h')
                    if can_place(grid, pt[0], pt[1], length, horiz):
                        coords = place_ship_coords(pt[0], pt[1], length, horiz)
                        for sr, sc in coords:
                            grid[sr][sc] = name[0]
                        fleet[name] = [list(p) for p in coords]
                        break
                    print("out of bounds or overlaps another ship")
            return grid, fleet
        else:
            print("pick 1 or 2")


def print_boards(own, radar):
    print("\n       YOUR FLEET                     ENEMY RADAR")
    print("    1 2 3 4 5 6 7 8                1 2 3 4 5 6 7 8")
    print("  +-----------------+            +-----------------+")
    for r in range(SIZE):
        left = " ".join(own[r])
        right = " ".join(radar[r])
        print(f"{ROWS[r]} | {left} |          {ROWS[r]} | {right} |")
    print("  +-----------------+            +-----------------+")
    print("  ~ water | C/B/S/D ship | X hit | o miss\n")


def evaluate_shot(own, fleet, r, c):
    cell = own[r][c]
    if cell in ('C', 'B', 'S', 'D'):
        own[r][c] = 'X'
        sunk_name = None
        for name, coords in fleet.items():
            if [r, c] in coords:
                if all(own[sr][sc] == 'X' for sr, sc in coords):
                    sunk_name = name
                break
        all_sunk = all(own[sr][sc] == 'X' for coords in fleet.values() for sr, sc in coords)
        return "HIT", sunk_name, all_sunk
    if cell == '~':
        own[r][c] = 'o'
    return "MISS", None, False


def bot_choose_shot(radar, sunk_coords=None):
    sunk_set = set(sunk_coords) if sunk_coords else set()
    hits = []
    unknown = []
    for r in range(SIZE):
        for c in range(SIZE):
            if radar[r][c] == 'X' and (r, c) not in sunk_set:
                hits.append((r, c))
            elif radar[r][c] == '~':
                unknown.append((r, c))

    targets = []
    for hr, hc in hits:
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = hr + dr, hc + dc
            if 0 <= nr < SIZE and 0 <= nc < SIZE and radar[nr][nc] == '~':
                targets.append((nr, nc))
    if targets:
        return random.choice(targets)

    parity = [(r, c) for r, c in unknown if (r + c) % 2 == 0]
    pool = parity if parity else unknown
    return random.choice(pool)


def play_battleship_sp(username, resume_data=None):
    if resume_data:
        own = resume_data["own"]
        fleet = resume_data["fleet"]
        radar = resume_data["radar"]
        bot_own = resume_data["bot_own"]
        bot_fleet = resume_data["bot_fleet"]
        bot_radar = resume_data["bot_radar"]
        print("\n--- BATTLESHIP SINGLEPLAYER RESUMED ---")
    else:
        print("\n--- BATTLESHIP SINGLEPLAYER ---")
        own, fleet = setup_fleet(username)
        radar = [['~'] * SIZE for _ in range(SIZE)]
        bot_own, bot_fleet = random_fleet()
        bot_radar = [['~'] * SIZE for _ in range(SIZE)]

    print("commands: <coord> (e.g. B4), 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            print_boards(own, radar)
            while True:
                raw = input(f"{username}, fire at coordinate (e.g. C5): ").strip()
                if raw.lower() in ('clear', 'cls'):
                    os.system('cls' if os.name == 'nt' else 'clear')
                    print_boards(own, radar)
                    continue
                if raw.lower() in ('pause', 'save'):
                    save_game({
                        "own": own, "fleet": fleet, "radar": radar,
                        "bot_own": bot_own, "bot_fleet": bot_fleet, "bot_radar": bot_radar
                    }, SP_SAVE_FILE)
                    print(f"game paused and saved to {SP_SAVE_FILE}.")
                    return
                if raw.lower() == 'resign':
                    if input("confirm resign? (y/n): ").strip().lower() == 'y':
                        print("you resigned. Bot wins.")
                        clear_save(SP_SAVE_FILE)
                        return
                    continue
                pt = parse_coord(raw)
                if not pt:
                    print("enter a coordinate from A1 to H8")
                    continue
                r, c = pt
                if radar[r][c] != '~':
                    print("already fired at that coordinate")
                    continue
                break

            res, sunk, won = evaluate_shot(bot_own, bot_fleet, r, c)
            radar[r][c] = 'X' if res == "HIT" else 'o'
            msg = f"You fired at {coord_str(r, c)} -> {res}!"
            if sunk:
                msg += f" You sank Bot's {sunk}!"
            print(msg)

            if won:
                print_boards(own, radar)
                clear_save(SP_SAVE_FILE)
                print(f"Victory! {username} sank the entire enemy fleet!")
                return

            sunk_user_cells = [
                (sr, sc) for coords in fleet.values()
                if all(own[sr][sc] == 'X' for sr, sc in coords)
                for sr, sc in coords
            ]
            br, bc = bot_choose_shot(bot_radar, sunk_user_cells)
            bres, bsunk, bwon = evaluate_shot(own, fleet, br, bc)
            bot_radar[br][bc] = 'X' if bres == "HIT" else 'o'
            bmsg = f"Bot fired at {coord_str(br, bc)} -> {bres}!"
            if bsunk:
                bmsg += f" Bot sank your {bsunk}!"
            print(bmsg)

            if bwon:
                print_boards(own, radar)
                clear_save(SP_SAVE_FILE)
                print("Defeat! Bot sank your entire fleet.")
                return
    except KeyboardInterrupt:
        print("\ngame exited.")


def play_battleship(net, player_id, resume_data=None):
    me = net.names[player_id]
    opp = net.names[2 if player_id == 1 else 1]

    def send_peer(msg):
        if net.is_host:
            net.broadcast(msg)
        else:
            net.send_to_host(msg)

    if resume_data:
        if net.is_host:
            status = net.receive()
            if status != "RESUME_OK":
                print(f"{opp} does not have a matching save file. Starting a fresh match instead.")
                resume_data = None
        else:
            send_peer("RESUME_OK")

    if resume_data:
        own = resume_data["own"]
        fleet = resume_data["fleet"]
        radar = resume_data["radar"]
        my_turn = resume_data["my_turn"]
        print(f"\n--- BATTLESHIP RESUMED ({me} vs {opp}) ---")
        if net.is_host:
            net.log(f"Game Resumed: Battleship | {me} vs {opp}")
    else:
        print(f"\n--- BATTLESHIP ({me} vs {opp}) ---")
        own, fleet = setup_fleet(me)
        radar = [['~'] * SIZE for _ in range(SIZE)]
        my_turn = net.is_host
        print(f"waiting for {opp} to finish ship placement...")
        send_peer("READY")
        while True:
            sig = net.receive()
            if not sig:
                print(f"{opp} disconnected.")
                return
            if sig == "READY":
                break
        if net.is_host:
            net.log(f"Game Started: Battleship | {me} vs {opp}")

    print("commands: <coord> (e.g. B4), 'say <msg>', 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            print_boards(own, radar)

            if my_turn:
                while True:
                    raw = input(f"{me}, fire at coordinate (e.g. C5) [say/clear/pause/resign]: ").strip()
                    low = raw.lower()
                    if low.startswith("say "):
                        chat_msg = f"{me}: {raw[4:]}"
                        print(chat_msg)
                        send_peer(f"CHAT:{chat_msg}")
                        continue
                    if low in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        print_boards(own, radar)
                        continue
                    if low in ('pause', 'save'):
                        save_game({"own": own, "fleet": fleet, "radar": radar, "my_turn": True})
                        send_peer("PAUSE_SYNC")
                        print(f"game paused and saved to {SAVE_FILE}.")
                        if net.is_host:
                            net.log("Game Paused: Battleship")
                        return
                    if low == 'resign':
                        if input("confirm resign? (y/n): ").strip().lower() == 'y':
                            send_peer("RESIGN")
                            print(f"you resigned. {opp} wins.")
                            if net.is_host:
                                net.log(f"Game Over: {me} resigned. Winner - {opp}")
                            clear_save()
                            return
                        continue

                    pt = parse_coord(raw)
                    if not pt:
                        print("enter a coordinate from A1 to H8")
                        continue
                    r, c = pt
                    if radar[r][c] != '~':
                        print("already fired at that coordinate")
                        continue

                    send_peer(f"SHOT:{r}:{c}")
                    while True:
                        rep = net.receive()
                        if not rep:
                            print(f"{opp} disconnected.")
                            return
                        if rep.startswith("CHAT:"):
                            print(rep[5:])
                            continue
                        if rep.startswith("RESULT:"):
                            _, outcome, sunk, won_flag = rep.split(":")
                            radar[r][c] = 'X' if outcome == "HIT" else 'o'
                            out_msg = f"Fired at {coord_str(r, c)} -> {outcome}!"
                            if sunk:
                                out_msg += f" You sank {opp}'s {sunk}!"
                            print(out_msg)
                            if net.is_host:
                                net.log(f"Action: {me} fired {coord_str(r, c)} ({outcome})")
                            if won_flag == "1":
                                print_boards(own, radar)
                                print(f"Victory! {me} sank {opp}'s entire fleet!")
                                if net.is_host:
                                    net.log(f"Game Over: Winner - {me}")
                                clear_save()
                                return
                            break
                    my_turn = False
                    break
            else:
                print(f"waiting on {opp} to fire...")
                while True:
                    msg = net.receive()
                    if not msg:
                        print(f"{opp} disconnected.")
                        return
                    if msg.startswith("CHAT:"):
                        print(msg[5:])
                        continue
                    if msg == "PAUSE_SYNC":
                        save_game({"own": own, "fleet": fleet, "radar": radar, "my_turn": False})
                        print(f"{opp} paused the game. saved to {SAVE_FILE}.")
                        return
                    if msg == "RESIGN":
                        print(f"{opp} resigned! {me} wins.")
                        if net.is_host:
                            net.log(f"Game Over: {opp} resigned. Winner - {me}")
                        clear_save()
                        return
                    if msg.startswith("SHOT:"):
                        _, rs, cs = msg.split(":")
                        r, c = int(rs), int(cs)
                        outcome, sunk, all_sunk = evaluate_shot(own, fleet, r, c)
                        inc_msg = f"{opp} fired at {coord_str(r, c)} -> {outcome}!"
                        if sunk:
                            inc_msg += f" Your {sunk} was sunk!"
                        print(inc_msg)
                        if net.is_host:
                            net.log(f"Action: {opp} fired {coord_str(r, c)} ({outcome})")
                        send_peer(f"RESULT:{outcome}:{sunk or ''}:{'1' if all_sunk else '0'}")
                        if all_sunk:
                            print_boards(own, radar)
                            print(f"Defeat! {opp} sank your entire fleet.")
                            if net.is_host:
                                net.log(f"Game Over: Winner - {opp}")
                            clear_save()
                            return
                        my_turn = True
                        break
    except KeyboardInterrupt:
        print("\ngame exited.")