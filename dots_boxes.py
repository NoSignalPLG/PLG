import os
import json
import random

SAVE_FILE = "dots_save.json"
SP_SAVE_FILE = "dots_sp_save.json"


def save_game(data, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_save(path=SAVE_FILE):
    if os.path.exists(path):
        os.remove(path)


def make_initials(names):
    used = set()
    tags = {}
    for pid in sorted(names.keys()):
        ch = names[pid].strip()[0].upper()
        if not ch.isalpha() or ch in used:
            for alt in "ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789":
                if alt not in used:
                    ch = alt
                    break
        used.add(ch)
        tags[pid] = ch
    return tags


def new_state(size):
    h = [[False] * size for _ in range(size + 1)]
    v = [[False] * (size + 1) for _ in range(size)]
    boxes = [[' ' for _ in range(size)] for _ in range(size)]
    return h, v, boxes


def print_board(h, v, boxes, last_edge=None):
    size = len(boxes)
    hdr = "    " + "   ".join(str(c + 1) for c in range(size + 1))
    print("\n" + hdr)
    for r in range(size + 1):
        row_str = f" {r + 1}  "
        for c in range(size):
            if h[r][c]:
                seg = "===" if last_edge == ('h', r, c) else "---"
            else:
                seg = "   "
            row_str += "+" + seg
        row_str += "+"
        print(row_str)

        if r < size:
            mid_str = "    "
            for c in range(size + 1):
                if v[r][c]:
                    bar = "!" if last_edge == ('v', r, c) else "|"
                else:
                    bar = " "
                mid_str += bar
                if c < size:
                    mid_str += f" {boxes[r][c]} "
            print(mid_str)
    print()


def box_sides(h, v, r, c):
    return int(h[r][c]) + int(h[r + 1][c]) + int(v[r][c]) + int(v[r][c + 1])


def apply_move(h, v, boxes, kind, r, c, tag):
    size = len(boxes)
    if kind == 'h':
        if not (0 <= r <= size and 0 <= c < size) or h[r][c]:
            return -1
        h[r][c] = True
    elif kind == 'v':
        if not (0 <= r < size and 0 <= c <= size) or v[r][c]:
            return -1
        v[r][c] = True
    else:
        return -1

    claimed = 0
    for br in range(size):
        for bc in range(size):
            if boxes[br][bc] == ' ' and box_sides(h, v, br, bc) == 4:
                boxes[br][bc] = tag
                claimed += 1
    return claimed


def parse_edge(raw, size):
    parts = raw.lower().replace(',', ' ').split()
    if len(parts) != 3 or parts[0] not in ('h', 'v'):
        return None
    try:
        r = int(parts[1]) - 1
        c = int(parts[2]) - 1
    except ValueError:
        return None
    kind = parts[0]
    if kind == 'h' and 0 <= r <= size and 0 <= c < size:
        return kind, r, c
    if kind == 'v' and 0 <= r < size and 0 <= c <= size:
        return kind, r, c
    return None


def all_open_edges(h, v):
    size = len(v)
    edges = []
    for r in range(size + 1):
        for c in range(size):
            if not h[r][c]:
                edges.append(('h', r, c))
    for r in range(size):
        for c in range(size + 1):
            if not v[r][c]:
                edges.append(('v', r, c))
    return edges


def bot_pick_edge(h, v, boxes):
    size = len(boxes)
    open_edges = all_open_edges(h, v)
    scoring = []
    safe = []
    for kind, r, c in open_edges:
        adj = []
        if kind == 'h':
            if r > 0:
                adj.append((r - 1, c))
            if r < size:
                adj.append((r, c))
        else:
            if c > 0:
                adj.append((r, c - 1))
            if c < size:
                adj.append((r, c))

        counts = [box_sides(h, v, br, bc) for br, bc in adj]
        if 3 in counts:
            scoring.append((kind, r, c))
        elif 2 not in counts:
            safe.append((kind, r, c))

    if scoring:
        return random.choice(scoring)
    if safe:
        return random.choice(safe)
    return random.choice(open_edges)


def is_game_over(boxes):
    return all(cell != ' ' for row in boxes for cell in row)


def play_dots_sp(username, resume_data=None):
    tags = {1: username.strip()[0].upper() if username.strip()[0].isalpha() else 'P', 2: 'B'}
    if tags[1] == 'B':
        tags[1] = 'P'

    if resume_data:
        size = resume_data["size"]
        h = resume_data["h"]
        v = resume_data["v"]
        boxes = resume_data["boxes"]
        turn = resume_data["turn"]
        scores = {int(k): val for k, val in resume_data["scores"].items()}
        last_edge = tuple(resume_data["last_edge"]) if resume_data.get("last_edge") else None
        print(f"\n--- DOTS & BOXES SINGLEPLAYER RESUMED ({size}x{size}) ---")
    else:
        print("\n--- DOTS & BOXES SINGLEPLAYER ---")
        while True:
            raw_sz = input("grid size in boxes (3-6, blank=4): ").strip()
            if raw_sz == '':
                size = 4
                break
            if raw_sz.isdigit() and 3 <= int(raw_sz) <= 6:
                size = int(raw_sz)
                break
            print("enter a number between 3 and 6")
        h, v, boxes = new_state(size)
        turn = 1
        scores = {1: 0, 2: 0}
        last_edge = None

    print("commands: 'h <row> <col>' or 'v <row> <col>' (e.g. h 1 2), 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            print_board(h, v, boxes, last_edge)
            print(f"Scores -> {username} [{tags[1]}]: {scores[1]} | Bot [{tags[2]}]: {scores[2]}")

            if is_game_over(boxes):
                clear_save(SP_SAVE_FILE)
                if scores[1] > scores[2]:
                    print(f"{username} wins!")
                elif scores[2] > scores[1]:
                    print("Bot wins!")
                else:
                    print("It's a tie!")
                break

            if turn == 1:
                while True:
                    raw = input(f"{username} [{tags[1]}], draw edge (e.g. h 1 2): ").strip()
                    if raw.lower() in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        print_board(h, v, boxes, last_edge)
                        continue
                    if raw.lower() in ('pause', 'save'):
                        save_game({
                            "size": size, "h": h, "v": v, "boxes": boxes,
                            "turn": turn, "scores": {str(k): val for k, val in scores.items()},
                            "last_edge": list(last_edge) if last_edge else None
                        }, SP_SAVE_FILE)
                        print(f"game paused and saved to {SP_SAVE_FILE}.")
                        return
                    if raw.lower() == 'resign':
                        if input("confirm resign? (y/n): ").strip().lower() == 'y':
                            print("you resigned.")
                            clear_save(SP_SAVE_FILE)
                            return
                        continue

                    edge = parse_edge(raw, size)
                    if not edge:
                        print(f"invalid format. use 'h <1-{size+1}> <1-{size}>' or 'v <1-{size}> <1-{size+1}>'")
                        continue
                    claimed = apply_move(h, v, boxes, edge[0], edge[1], edge[2], tags[1])
                    if claimed < 0:
                        print("edge already drawn, pick another")
                        continue
                    last_edge = edge
                    if claimed > 0:
                        scores[1] += claimed
                        print(f"you claimed {claimed} box(es)! go again.")
                    else:
                        turn = 2
                    break
            else:
                edge = bot_pick_edge(h, v, boxes)
                claimed = apply_move(h, v, boxes, edge[0], edge[1], edge[2], tags[2])
                last_edge = edge
                print(f"Bot drew {edge[0]} {edge[1] + 1} {edge[2] + 1}.")
                if claimed > 0:
                    scores[2] += claimed
                    print(f"Bot claimed {claimed} box(es) and goes again!")
                else:
                    turn = 1
    except KeyboardInterrupt:
        print("\ngame exited.")


def play_dots_boxes(net, player_id, max_players, resume_data=None):
    tags = make_initials(net.names)

    if net.is_host:
        if resume_data:
            size = resume_data["size"]
            h = resume_data["h"]
            v = resume_data["v"]
            boxes = resume_data["boxes"]
            turn = resume_data["turn"]
            scores = {int(k): val for k, val in resume_data["scores"].items()}
            last_edge = tuple(resume_data["last_edge"]) if resume_data.get("last_edge") else None
            print(f"\n--- DOTS & BOXES RESUMED ({size}x{size}, {max_players}p) ---")
            net.log(f"Game Resumed: Dots & Boxes ({size}x{size}, {max_players}p)")
        else:
            print("\n--- DOTS & BOXES (HOST) ---")
            while True:
                raw_sz = input("grid size in boxes (3-6, blank=4): ").strip()
                if raw_sz == '':
                    size = 4
                    break
                if raw_sz.isdigit() and 3 <= int(raw_sz) <= 6:
                    size = int(raw_sz)
                    break
                print("enter a number between 3 and 6")
            h, v, boxes = new_state(size)
            turn = 1
            scores = {p: 0 for p in range(1, max_players + 1)}
            last_edge = None
            net.log(f"Game Started: Dots & Boxes ({size}x{size}, {max_players}p)")

        print("commands: 'h <row> <col>' or 'v <row> <col>', 'say <msg>', 'clear'/'cls', 'pause', 'resign'")

        try:
            while True:
                curr_name = net.names[turn]
                curr_tag = tags[turn]
                sb = " | ".join(f"{net.names[p]} [{tags[p]}]: {scores[p]}" for p in range(1, max_players + 1))

                snapshot = {
                    "max_players": max_players,
                    "size": size,
                    "h": h, "v": v, "boxes": boxes,
                    "turn": turn,
                    "scores": {str(k): val for k, val in scores.items()},
                    "last_edge": list(last_edge) if last_edge else None
                }

                payload = json.dumps({
                    "h": h, "v": v, "boxes": boxes,
                    "last_edge": list(last_edge) if last_edge else None,
                    "sb": sb
                })
                net.broadcast(f"STATE:{payload}")
                print_board(h, v, boxes, last_edge)
                print(f"Scores -> {sb}")

                if is_game_over(boxes):
                    clear_save()
                    top = max(scores.values())
                    winners = [net.names[p] for p, sc in scores.items() if sc == top]
                    if len(winners) == 1:
                        end_msg = f"Game Over! {winners[0]} wins with {top} boxes!"
                    else:
                        end_msg = f"Game Over! Tie between {', '.join(winners)} with {top} boxes!"
                    net.broadcast(f"PRINT:{end_msg}\nQUIT:")
                    print(end_msg)
                    net.log(end_msg)
                    return

                net.broadcast(f"PRINT:Turn: {curr_name} [{curr_tag}]")
                print(f"Turn: {curr_name} [{curr_tag}]")

                if turn == 1:
                    while True:
                        raw = input(f"{curr_name} [{curr_tag}], draw edge (e.g. h 1 2): ").strip()
                        if raw.lower().startswith("say "):
                            msg = f"{curr_name}: {raw[4:]}"
                            net.broadcast(f"PRINT:{msg}")
                            print(msg)
                            continue
                        if raw.lower() in ('clear', 'cls'):
                            os.system('cls' if os.name == 'nt' else 'clear')
                            print_board(h, v, boxes, last_edge)
                            continue
                        if raw.lower() in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast("PRINT:Host paused and saved the game.\nQUIT:")
                            print(f"game paused and saved to {SAVE_FILE}.")
                            net.log("Game Paused: Dots & Boxes")
                            return
                        if raw.lower() == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                net.broadcast(f"PRINT:{curr_name} (Host) resigned! Game over.\nQUIT:")
                                print("you resigned.")
                                net.log(f"Game Over: {curr_name} resigned.")
                                clear_save()
                                return
                            continue

                        edge = parse_edge(raw, size)
                        if not edge:
                            print(f"use 'h <1-{size+1}> <1-{size}>' or 'v <1-{size}> <1-{size+1}>'")
                            continue
                        claimed = apply_move(h, v, boxes, edge[0], edge[1], edge[2], curr_tag)
                        if claimed < 0:
                            print("edge already drawn")
                            continue
                        last_edge = edge
                        net.log(f"Action: {curr_name} drew {edge[0]} {edge[1]+1} {edge[2]+1}")
                        if claimed > 0:
                            scores[turn] += claimed
                            bonus = f"{curr_name} claimed {claimed} box(es) and goes again!"
                            net.broadcast(f"PRINT:{bonus}")
                            print(bonus)
                        else:
                            turn = (turn % max_players) + 1
                        break
                else:
                    cidx = turn - 2
                    net.send_to_client(cidx, f"YOUR_TURN:{size}")
                    while True:
                        reply = net.receive_from_client(cidx)
                        if not reply:
                            save_game(snapshot)
                            net.broadcast(f"PRINT:{curr_name} disconnected. Progress saved.\nQUIT:")
                            print(f"{curr_name} disconnected. auto-saved to {SAVE_FILE}.")
                            net.log(f"Disconnect: {curr_name} left the game.")
                            return
                        if reply.startswith("CHAT:"):
                            net.broadcast(f"PRINT:{reply[5:]}")
                            print(reply[5:])
                            continue
                        if reply.lower() in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast(f"PRINT:{curr_name} paused and saved the game.\nQUIT:")
                            print(f"{curr_name} paused the game. saved to {SAVE_FILE}.")
                            net.log(f"Game Paused: {curr_name}")
                            return
                        if reply.lower() == 'resign':
                            net.broadcast(f"PRINT:{curr_name} resigned! Game over.\nQUIT:")
                            print(f"{curr_name} resigned!")
                            net.log(f"Game Over: {curr_name} resigned.")
                            clear_save()
                            return

                        edge = parse_edge(reply, size)
                        if not edge:
                            net.send_to_client(cidx, f"PRINT:invalid edge.\nYOUR_TURN:{size}")
                            continue
                        claimed = apply_move(h, v, boxes, edge[0], edge[1], edge[2], curr_tag)
                        if claimed < 0:
                            net.send_to_client(cidx, f"PRINT:edge already drawn.\nYOUR_TURN:{size}")
                            continue
                        last_edge = edge
                        net.log(f"Action: {curr_name} drew {edge[0]} {edge[1]+1} {edge[2]+1}")
                        if claimed > 0:
                            scores[turn] += claimed
                            bonus = f"{curr_name} claimed {claimed} box(es) and goes again!"
                            net.broadcast(f"PRINT:{bonus}")
                            print(bonus)
                        else:
                            turn = (turn % max_players) + 1
                        break
        except KeyboardInterrupt:
            print("\ngame aborted by host.")

    else:
        h, v, boxes, last_edge = [], [], [], None
        try:
            while True:
                data = net.receive()
                if not data:
                    print("host disconnected.")
                    return
                for line in data.split('\n'):
                    if not line:
                        continue
                    if line.startswith("STATE:"):
                        obj = json.loads(line[6:])
                        h, v, boxes = obj["h"], obj["v"], obj["boxes"]
                        last_edge = tuple(obj["last_edge"]) if obj.get("last_edge") else None
                        print_board(h, v, boxes, last_edge)
                        print(f"Scores -> {obj['sb']}")
                    elif line.startswith("PRINT:"):
                        print(line[6:])
                    elif line.startswith("YOUR_TURN:"):
                        sz = int(line.split(":")[1])
                        my_tag = tags[player_id]
                        while True:
                            raw = input(f"your turn [{my_tag}] (e.g. h 1 2) [say/clear/pause/resign]: ").strip()
                            if not raw:
                                continue
                            if raw.lower().startswith("say "):
                                net.send_to_host(f"CHAT:{net.names[player_id]}: {raw[4:]}")
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                print_board(h, v, boxes, last_edge)
                                continue
                            if raw.lower() == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() != 'y':
                                    continue
                                net.send_to_host("resign")
                                break
                            if raw.lower() in ('pause', 'save'):
                                net.send_to_host(raw)
                                break
                            if parse_edge(raw, sz):
                                net.send_to_host(raw)
                                break
                            print(f"use 'h <1-{sz+1}> <1-{sz}>' or 'v <1-{sz}> <1-{sz+1}>'")
                    elif line.startswith("QUIT:"):
                        return
        except KeyboardInterrupt:
            print("\ndisconnected.")