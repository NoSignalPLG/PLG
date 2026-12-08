import os
import json
import random

SAVE_FILE = "c4_save.json"
SP_SAVE_FILE = "c4_sp_save.json"
ROWS = 6
COLS = 7


def save_game(data, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_save(path=SAVE_FILE):
    if os.path.exists(path):
        os.remove(path)


def new_board():
    return [['.' for _ in range(COLS)] for _ in range(ROWS)]


def print_board(board, last_mv=None):
    print("\n  1   2   3   4   5   6   7")
    print("+---+---+---+---+---+---+---+")
    for r in range(ROWS):
        cells = []
        for c in range(COLS):
            ch = board[r][c]
            if last_mv == (r, c):
                cells.append(f"[{ch}]")
            else:
                cells.append(f" {ch} ")
        print("|" + "|".join(cells) + "|")
        print("+---+---+---+---+---+---+---+")
    print()


def drop_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == '.':
            return r
    return -1


def check_win(b, piece):
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(b[r][c + i] == piece for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(b[r + i][c] == piece for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(b[r + i][c + i] == piece for i in range(4)):
                return True
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(b[r - i][c + i] == piece for i in range(4)):
                return True
    return False


def is_full(b):
    return all(b[0][c] != '.' for c in range(COLS))


def bot_pick(board, bot_pc, user_pc):
    valid = [c for c in range(COLS) if board[0][c] == '.']
    for c in valid:
        r = drop_row(board, c)
        board[r][c] = bot_pc
        won = check_win(board, bot_pc)
        board[r][c] = '.'
        if won:
            return c
    for c in valid:
        r = drop_row(board, c)
        board[r][c] = user_pc
        won = check_win(board, user_pc)
        board[r][c] = '.'
        if won:
            return c
    safe = []
    for c in valid:
        r = drop_row(board, c)
        board[r][c] = bot_pc
        gives_win = False
        if r - 1 >= 0:
            board[r - 1][c] = user_pc
            gives_win = check_win(board, user_pc)
            board[r - 1][c] = '.'
        board[r][c] = '.'
        if not gives_win:
            safe.append(c)
    pool = safe if safe else valid
    center_order = [3, 2, 4, 1, 5, 0, 6]
    ranked = [c for c in center_order if c in pool]
    top = ranked[:2] if len(ranked) >= 2 else ranked
    return random.choice(top)


def play_connect4_sp(username, resume_data=None):
    p1, p2 = username, "Bot"
    if resume_data:
        board = resume_data["board"]
        turn = resume_data["turn"]
        scores = {int(k): v for k, v in resume_data["scores"].items()}
        starter = resume_data["starter"]
        last_mv = tuple(resume_data["last_mv"]) if resume_data.get("last_mv") else None
        print(f"\n--- CONNECT FOUR SINGLEPLAYER RESUMED ({p1} vs {p2}) ---")
    else:
        board = new_board()
        turn = 1
        scores = {1: 0, 2: 0}
        starter = 1
        last_mv = None
        print(f"\n--- CONNECT FOUR SINGLEPLAYER ({p1} vs {p2}) ---")

    print("commands: 1-7, 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            mark = 'X' if turn == starter else 'O'
            other_turn = 2 if turn == 1 else 1
            print_board(board, last_mv)

            if turn == 1:
                while True:
                    raw = input(f"{p1} ({mark}), choose column (1-7): ").strip()
                    if raw.lower() in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        print_board(board, last_mv)
                        continue
                    if raw.lower() in ('pause', 'save'):
                        save_game({
                            "board": board, "turn": turn,
                            "scores": {str(k): v for k, v in scores.items()},
                            "starter": starter, "last_mv": list(last_mv) if last_mv else None
                        }, SP_SAVE_FILE)
                        print(f"game paused and saved to {SP_SAVE_FILE}.")
                        return
                    if raw.lower() == 'resign':
                        if input("confirm resign? (y/n): ").strip().lower() == 'y':
                            print("you resigned.")
                            clear_save(SP_SAVE_FILE)
                            return
                        continue
                    try:
                        col = int(raw) - 1
                        if 0 <= col < COLS and board[0][col] == '.':
                            r = drop_row(board, col)
                            board[r][col] = mark
                            last_mv = (r, col)
                            break
                        print("invalid column or column is full")
                    except ValueError:
                        print("enter a number 1-7")
            else:
                user_mark = 'O' if mark == 'X' else 'X'
                col = bot_pick(board, mark, user_mark)
                r = drop_row(board, col)
                board[r][col] = mark
                last_mv = (r, col)
                print(f"Bot dropped in column {col + 1}.")

            if check_win(board, mark):
                print_board(board, last_mv)
                clear_save(SP_SAVE_FILE)
                scores[turn] += 1
                wname = p1 if turn == 1 else p2
                print(f"{wname} wins this round!")
                print(f"Score -> {p1}: {scores[1]} | {p2}: {scores[2]}")
                if input("play again? (y/n): ").strip().lower() != 'y':
                    break
                board = new_board()
                last_mv = None
                starter = 2 if starter == 1 else 1
                turn = starter
                continue

            if is_full(board):
                print_board(board, last_mv)
                clear_save(SP_SAVE_FILE)
                print("It's a draw!")
                print(f"Score -> {p1}: {scores[1]} | {p2}: {scores[2]}")
                if input("play again? (y/n): ").strip().lower() != 'y':
                    break
                board = new_board()
                last_mv = None
                starter = 2 if starter == 1 else 1
                turn = starter
                continue

            turn = other_turn
    except KeyboardInterrupt:
        print("\ngame exited.")


def play_connect4(net, player_id, resume_data=None):
    if net.is_host:
        p1 = net.names[1]
        p2 = net.names[2]
        if resume_data:
            board = resume_data["board"]
            turn = resume_data["turn"]
            scores = {int(k): v for k, v in resume_data["scores"].items()}
            starter = resume_data["starter"]
            last_mv = tuple(resume_data["last_mv"]) if resume_data.get("last_mv") else None
            print(f"\n--- CONNECT FOUR RESUMED ({p1} vs {p2}) ---")
            net.log(f"Game Resumed: Connect Four | {p1} vs {p2}")
        else:
            board = new_board()
            turn = 1
            scores = {1: 0, 2: 0}
            starter = 1
            last_mv = None
            net.log(f"Game Started: Connect Four | {p1} vs {p2}")

        print("commands: 1-7, 'say <msg>', 'clear'/'cls', 'pause', 'resign'")

        try:
            while True:
                curr_name = net.names[turn]
                mark = 'X' if turn == starter else 'O'
                other_turn = 2 if turn == 1 else 1

                snapshot = {
                    "p1": p1, "p2": p2,
                    "board": board,
                    "turn": turn,
                    "scores": {str(k): v for k, v in scores.items()},
                    "starter": starter,
                    "last_mv": list(last_mv) if last_mv else None
                }

                payload = json.dumps({"board": board, "last_mv": list(last_mv) if last_mv else None})
                net.broadcast(f"BOARD:{payload}")
                net.broadcast(f"PRINT:Turn: {curr_name} ({mark})")
                print_board(board, last_mv)
                print(f"Turn: {curr_name} ({mark})")

                if turn == 1:
                    while True:
                        raw = input(f"{p1} (Host), choose column (1-7): ").strip()
                        if raw.lower().startswith("say "):
                            msg = f"CHAT:{p1}: {raw[4:]}"
                            net.broadcast(f"PRINT:{msg[5:]}")
                            print(msg[5:])
                            continue
                        if raw.lower() in ('clear', 'cls'):
                            os.system('cls' if os.name == 'nt' else 'clear')
                            print_board(board, last_mv)
                            continue
                        if raw.lower() in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast("ABORT:Host paused and saved the game.")
                            print(f"game paused and saved to {SAVE_FILE}.")
                            net.log("Game Paused: Connect Four")
                            return
                        if raw.lower() == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                net.broadcast(f"ABORT:{p1} resigned! {p2} wins.")
                                print("you resigned.")
                                net.log(f"Game Over: {p1} resigned. Winner - {p2}")
                                clear_save()
                                return
                            continue
                        try:
                            col = int(raw) - 1
                            if 0 <= col < COLS and board[0][col] == '.':
                                r = drop_row(board, col)
                                board[r][col] = mark
                                last_mv = (r, col)
                                net.log(f"Action: {p1} dropped col {col + 1}")
                                break
                            print("invalid column or column is full")
                        except ValueError:
                            print("enter a number 1-7")
                else:
                    net.send_to_client(0, f"YOUR_TURN:{payload}")
                    while True:
                        reply = net.receive_from_client(0)
                        if not reply:
                            net.broadcast(f"ABORT:{p2} disconnected.")
                            print(f"{p2} disconnected.")
                            net.log(f"Disconnect: {p2} left the game.")
                            return
                        if reply.startswith("CHAT:"):
                            net.broadcast(f"PRINT:{reply[5:]}")
                            print(reply[5:])
                            continue
                        if reply.lower() in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast("ABORT:Client paused and saved the game.")
                            print(f"game paused and saved to {SAVE_FILE}.")
                            net.log(f"Game Paused: {p2}")
                            return
                        if reply.lower() == 'resign':
                            net.broadcast(f"ABORT:{p2} resigned! {p1} wins.")
                            print(f"{p2} resigned!")
                            net.log(f"Game Over: {p2} resigned. Winner - {p1}")
                            clear_save()
                            return
                        try:
                            col = int(reply) - 1
                            if 0 <= col < COLS and board[0][col] == '.':
                                r = drop_row(board, col)
                                board[r][col] = mark
                                last_mv = (r, col)
                                net.log(f"Action: {p2} dropped col {col + 1}")
                                break
                            net.send_to_client(0, f"PRINT:invalid or full column.\nYOUR_TURN:{payload}")
                        except ValueError:
                            net.send_to_client(0, f"PRINT:enter 1-7.\nYOUR_TURN:{payload}")

                won = check_win(board, mark)
                full = is_full(board)
                if won or full:
                    end_payload = json.dumps({"board": board, "last_mv": list(last_mv) if last_mv else None})
                    net.broadcast(f"BOARD:{end_payload}")
                    print_board(board, last_mv)
                    clear_save()
                    if won:
                        scores[turn] += 1
                        msg = f"{net.names[turn]} wins this round!"
                    else:
                        msg = "It's a draw!"
                    net.broadcast(f"PRINT:{msg}")
                    print(msg)
                    net.log(f"Round Over: {msg}")
                    sb = f"Score -> {p1}: {scores[1]} | {p2}: {scores[2]}"
                    net.broadcast(f"PRINT:{sb}")
                    print(sb)

                    again = input("play again? (y/n): ").strip().lower()
                    net.broadcast("AGAIN" if again == 'y' else "STOP")
                    if again != 'y':
                        break
                    board = new_board()
                    last_mv = None
                    starter = 2 if starter == 1 else 1
                    turn = starter
                    continue

                turn = other_turn
        except KeyboardInterrupt:
            print("\ngame aborted by host.")

    else:
        board = new_board()
        last_mv = None
        try:
            while True:
                data = net.receive()
                if not data:
                    print("host disconnected.")
                    return
                for msg in data.split('\n'):
                    if not msg:
                        continue
                    if msg.startswith("BOARD:"):
                        obj = json.loads(msg[6:])
                        board = obj["board"]
                        last_mv = tuple(obj["last_mv"]) if obj.get("last_mv") else None
                        print_board(board, last_mv)
                    elif msg.startswith("PRINT:"):
                        print(msg[6:])
                    elif msg.startswith("ABORT:"):
                        print(msg[6:])
                        return
                    elif msg.startswith("YOUR_TURN:"):
                        obj = json.loads(msg[10:])
                        board = obj["board"]
                        last_mv = tuple(obj["last_mv"]) if obj.get("last_mv") else None
                        while True:
                            raw = input("your turn (1-7) [say/clear/pause/resign]: ").strip()
                            if not raw:
                                continue
                            if raw.lower().startswith("say "):
                                chat_msg = f"CHAT:{net.names[player_id]}: {raw[4:]}"
                                net.send_to_host(chat_msg)
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                print_board(board, last_mv)
                                continue
                            if raw.lower() == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() != 'y':
                                    continue
                                net.send_to_host("resign")
                                break
                            if raw.lower() in ('pause', 'save'):
                                net.send_to_host(raw)
                                break
                            try:
                                val = int(raw)
                                if 1 <= val <= COLS:
                                    net.send_to_host(str(val))
                                    break
                                print("enter 1-7")
                            except ValueError:
                                print("invalid input")
                    elif msg == "AGAIN":
                        continue
                    elif msg == "STOP":
                        return
        except KeyboardInterrupt:
            print("\ndisconnected.")