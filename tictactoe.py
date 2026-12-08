import os
import json
import random

SAVE_FILE = "ttt_save.json"
SP_SAVE_FILE = "ttt_sp_save.json"

def save_game(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def clear_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)

def print_board(board):
    print(f"\n {board[0]} | {board[1]} | {board[2]} ")
    print("---+---+---")
    print(f" {board[3]} | {board[4]} | {board[5]} ")
    print("---+---+---")
    print(f" {board[6]} | {board[7]} | {board[8]} \n")

def check_win(b):
    wins = [
        (0,1,2), (3,4,5), (6,7,8),
        (0,3,6), (1,4,7), (2,5,8),
        (0,4,8), (2,4,6)
    ]
    for x, y, z in wins:
        if b[x] == b[y] == b[z] and b[x] in ('X', 'O'):
            return b[x]
    if all(cell in ('X', 'O') for cell in b):
        return "DRAW"
    return None

def play_tictactoe(net, player_id, resume_data=None):
    if net.is_host:
        p1 = net.names[1]
        p2 = net.names[2]
        if resume_data:
            board = resume_data["board"]
            turn = resume_data["turn"]
            scores = {int(k): v for k, v in resume_data["scores"].items()}
            starter = resume_data["starter"]
            print(f"\n--- TIC-TAC-TOE RESUMED ({p1} vs {p2}) ---")
        else:
            board = [str(i) for i in range(1, 10)]
            turn = 1
            scores = {1: 0, 2: 0}
            starter = 1

        print("commands: 1-9, 'say <msg>', 'clear'/'cls', 'pause', 'resign'")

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
                    "starter": starter
                }

                net.broadcast(f"BOARD:{json.dumps(board)}")
                net.broadcast(f"PRINT:Turn: {curr_name} ({mark})")
                print_board(board)
                print(f"Turn: {curr_name} ({mark})")

                if turn == 1:
                    while True:
                        raw = input(f"{p1} (Host), enter move (1-9): ").strip()
                        if raw.lower().startswith("say "):
                            msg = f"CHAT:{p1}: {raw[4:]}"
                            net.broadcast(f"PRINT:{msg[5:]}")
                            print(msg[5:])
                            continue
                        if raw.lower() in ('clear', 'cls'):
                            os.system('cls' if os.name == 'nt' else 'clear')
                            print_board(board)
                            continue
                        if raw.lower() in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast("ABORT:Host paused and saved the game.")
                            print("game paused and saved.")
                            return
                        if raw.lower() == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                net.broadcast(f"ABORT:{p1} resigned! {p2} wins.")
                                print("you resigned.")
                                clear_save()
                                return
                            continue
                        try:
                            pos = int(raw) - 1
                            if 0 <= pos <= 8 and board[pos] not in ('X', 'O'):
                                board[pos] = mark
                                break
                            print("invalid move, slot taken or out of range")
                        except ValueError:
                            print("enter a number 1-9")
                else:
                    net.send_to_client(0, f"YOUR_TURN:{json.dumps(board)}")
                    while True:
                        reply = net.receive_from_client(0)
                        if not reply:
                            net.broadcast(f"ABORT:{p2} disconnected.")
                            print(f"{p2} disconnected.")
                            return
                        if reply.startswith("CHAT:"):
                            net.broadcast(f"PRINT:{reply[5:]}")
                            print(reply[5:])
                            net.send_to_client(0, f"YOUR_TURN:{json.dumps(board)}")
                            continue
                        if reply.lower() in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast("ABORT:Client paused and saved the game.")
                            print("game paused and saved.")
                            return
                        if reply.lower() == 'resign':
                            net.broadcast(f"ABORT:{p2} resigned! {p1} wins.")
                            print(f"{p2} resigned!")
                            clear_save()
                            return
                        try:
                            pos = int(reply) - 1
                            if 0 <= pos <= 8 and board[pos] not in ('X', 'O'):
                                board[pos] = mark
                                break
                            net.send_to_client(0, f"PRINT:invalid slot.\nYOUR_TURN:{json.dumps(board)}")
                        except ValueError:
                            net.send_to_client(0, f"PRINT:enter 1-9.\nYOUR_TURN:{json.dumps(board)}")

                res = check_win(board)
                if res:
                    net.broadcast(f"BOARD:{json.dumps(board)}")
                    print_board(board)
                    clear_save()
                    if res == "DRAW":
                        msg = "It's a draw!"
                    else:
                        winner_id = starter if res == 'X' else other_turn
                        scores[winner_id] += 1
                        msg = f"{net.names[winner_id]} wins this round!"
                    net.broadcast(f"PRINT:{msg}")
                    print(msg)
                    sb = f"Score -> {p1}: {scores[1]} | {p2}: {scores[2]}"
                    net.broadcast(f"PRINT:{sb}")
                    print(sb)

                    again = input("play again? (y/n): ").strip().lower()
                    net.broadcast("AGAIN" if again == 'y' else "STOP")
                    if again != 'y':
                        break
                    board = [str(i) for i in range(1, 10)]
                    starter = 2 if starter == 1 else 1
                    turn = starter
                    continue

                turn = other_turn
        except KeyboardInterrupt:
            print("\ngame aborted by host.")
            clear_save()

    else:
        try:
            while True:
                msg = net.receive()
                if not msg:
                    print("host disconnected.")
                    return
                if msg.startswith("BOARD:"):
                    board = json.loads(msg[6:])
                    print_board(board)
                elif msg.startswith("PRINT:"):
                    print(msg[6:])
                elif msg.startswith("ABORT:"):
                    print(msg[6:])
                    return
                elif msg.startswith("YOUR_TURN:"):
                    board = json.loads(msg[10:])
                    while True:
                        raw = input("your turn (1-9) [say/clear/pause/resign]: ").strip()
                        if not raw:
                            continue
                        if raw.lower().startswith("say "):
                            chat_msg = f"CHAT:{net.names[player_id]}: {raw[4:]}"
                            net.send_to_host(chat_msg)
                            continue
                        if raw.lower() in ('clear', 'cls'):
                            os.system('cls' if os.name == 'nt' else 'clear')
                            print_board(board)
                            continue
                        if raw.lower() in ('pause', 'save', 'resign'):
                            net.send_to_host(raw)
                            break
                        try:
                            val = int(raw)
                            if 1 <= val <= 9:
                                net.send_to_host(str(val))
                                break
                            print("enter 1-9")
                        except ValueError:
                            print("invalid input")
                elif msg == "AGAIN":
                    continue
                elif msg == "STOP":
                    return
        except KeyboardInterrupt:
            print("\ndisconnected.")

def _ttt_bot_move(board, bot_mark, user_mark):
    avail = [i for i in range(9) if board[i] not in ('X', 'O')]
    if len(avail) == 9:
        return random.choice([0, 2, 4, 6, 8])

    def minimax(b, is_max):
        res = check_win(b)
        if res == bot_mark:
            return 10
        if res == user_mark:
            return -10
        if res == "DRAW":
            return 0
        moves = [i for i in range(9) if b[i] not in ('X', 'O')]
        if is_max:
            best = -99
            for idx in moves:
                old = b[idx]
                b[idx] = bot_mark
                best = max(best, minimax(b, False))
                b[idx] = old
            return best
        else:
            best = 99
            for idx in moves:
                old = b[idx]
                b[idx] = user_mark
                best = min(best, minimax(b, True))
                b[idx] = old
            return best

    best_score = -99
    best_moves = []
    for idx in avail:
        old = board[idx]
        board[idx] = bot_mark
        sc = minimax(board, False)
        board[idx] = old
        if sc > best_score:
            best_score = sc
            best_moves = [idx]
        elif sc == best_score:
            best_moves.append(idx)
    return random.choice(best_moves)


def play_tictactoe_sp(username, resume_data=None):
    p1, p2 = username, "Bot"
    if resume_data:
        board = resume_data["board"]
        turn = resume_data["turn"]
        scores = {int(k): v for k, v in resume_data["scores"].items()}
        starter = resume_data["starter"]
        print(f"\n--- TIC-TAC-TOE SINGLEPLAYER RESUMED ({p1} vs {p2}) ---")
    else:
        board = [str(i) for i in range(1, 10)]
        turn = 1
        scores = {1: 0, 2: 0}
        starter = 1
        print(f"\n--- TIC-TAC-TOE SINGLEPLAYER ({p1} vs {p2}) ---")

    print("commands: 1-9, 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            mark = 'X' if turn == starter else 'O'
            other_turn = 2 if turn == 1 else 1
            print_board(board)

            if turn == 1:
                while True:
                    raw = input(f"{p1} ({mark}), enter move (1-9): ").strip()
                    if raw.lower() in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        print_board(board)
                        continue
                    if raw.lower() in ('pause', 'save'):
                        with open(SP_SAVE_FILE, "w", encoding="utf-8") as f:
                            json.dump({
                                "board": board, "turn": turn,
                                "scores": {str(k): v for k, v in scores.items()},
                                "starter": starter
                            }, f, indent=2)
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
                        pos = int(raw) - 1
                        if 0 <= pos <= 8 and board[pos] not in ('X', 'O'):
                            board[pos] = mark
                            break
                        print("invalid move, slot taken or out of range")
                    except ValueError:
                        print("enter a number 1-9")
            else:
                user_mark = 'O' if mark == 'X' else 'X'
                pos = _ttt_bot_move(board, mark, user_mark)
                board[pos] = mark
                print(f"Bot chose slot {pos + 1}.")

            res = check_win(board)
            if res:
                print_board(board)
                if os.path.exists(SP_SAVE_FILE):
                    os.remove(SP_SAVE_FILE)
                if res == "DRAW":
                    print("It's a draw!")
                else:
                    winner_id = starter if res == 'X' else other_turn
                    scores[winner_id] += 1
                    wname = p1 if winner_id == 1 else p2
                    print(f"{wname} wins this round!")
                print(f"Score -> {p1}: {scores[1]} | {p2}: {scores[2]}")
                if input("play again? (y/n): ").strip().lower() != 'y':
                    break
                board = [str(i) for i in range(1, 10)]
                starter = 2 if starter == 1 else 1
                turn = starter
                continue

            turn = other_turn
    except KeyboardInterrupt:
        print("\ngame exited.")