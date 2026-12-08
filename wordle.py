import os
import json
import random

SAVE_FILE = "wordle_save.json"
SP_SAVE_FILE = "wordle_sp_save.json"
WORDS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.txt")
FALLBACK_WORDS = ["APPLE", "BRAVE", "CRANE", "DREAM", "FLAME", "GHOST", "LIGHT", "OCEAN", "SPACE", "TRAIN"]


def save_game(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)


def load_words():
    if not os.path.exists(WORDS_FILE):
        return FALLBACK_WORDS
    with open(WORDS_FILE, "r", encoding="utf-8") as f:
        words = [line.strip().upper() for line in f if len(line.strip()) == 5 and line.strip().isalpha()]
    return words if words else FALLBACK_WORDS


def score_guess(secret, guess):
    res = ['_'] * 5
    pool = list(secret)
    for i in range(5):
        if guess[i] == secret[i]:
            res[i] = f"[{guess[i]}]"
            pool[i] = None
    for i in range(5):
        if res[i] == '_':
            if guess[i] in pool:
                res[i] = f"({guess[i]})"
                pool[pool.index(guess[i])] = None
            else:
                res[i] = f" {guess[i]} "
    return " ".join(res)


def compute_used(rows):
    present, absent = set(), set()
    for fb in rows:
        tokens = fb.split()
        present |= {t[1] for t in tokens if len(t) == 3 and t[0] in '[('}
        absent |= {t for t in tokens if len(t) == 1 and t.isalpha()}
    return absent - present


def print_board(rows, used_letters):
    print("\n--- WORDLE ---")
    print("[X] = right spot | (X) = wrong spot | X = not in word")
    for r in rows:
        print("  " + r)
    for _ in range(6 - len(rows)):
        print("   .   .   .   .   .")
    if used_letters:
        print("eliminated: " + " ".join(sorted(used_letters)))
    print()


def play_wordle(net, player_id, max_players, resume_data=None):
    words = load_words()

    if net.is_host:
        if resume_data:
            setter = resume_data["setter"]
            round_num = resume_data["round_num"]
            scores = {int(k): v for k, v in resume_data["scores"].items()}
            print(f"\n--- WORDLE RESUMED (Round {round_num}, {len(resume_data['guesses'])}/6 guesses) ---")
            net.log(f"Game Resumed: Wordle ({max_players}p) | Round {round_num}")
        else:
            setter = 1
            round_num = 1
            scores = {p: 0 for p in range(1, max_players + 1)}
            net.log(f"Game Started: Wordle ({max_players}p)")

        print("commands: 5-letter word, 'say <msg>', 'clear'/'cls', 'pause', 'resign'")
        first_loop = True

        try:
            while True:
                resuming_round = first_loop and (resume_data is not None)
                first_loop = False

                sname = net.names[setter]
                guessers = [p for p in range(1, max_players + 1) if p != setter]

                def send_to_player(pid, msg):
                    if pid == 1:
                        return
                    net.send_to_client(pid - 2, msg)

                def recv_from_player(pid):
                    if pid == 1:
                        return None
                    return net.receive_from_client(pid - 2)

                def snapshot(sec, gs):
                    return {
                        "max_players": max_players,
                        "setter": setter,
                        "round_num": round_num,
                        "secret": sec,
                        "guesses": list(gs),
                        "scores": {str(k): v for k, v in scores.items()}
                    }

                net.broadcast(f"ROUND:{round_num}:{setter}")
                print(f"\n=== ROUND {round_num} | Setter: {sname} | Guessers: {', '.join(net.names[g] for g in guessers)} ===")

                if resuming_round and resume_data.get("secret"):
                    secret = resume_data["secret"]
                    guesses = list(resume_data["guesses"])
                    rows = [score_guess(secret, g) for g in guesses]
                    used = compute_used(rows)
                    if setter == 1:
                        print(f"resuming — your secret word is: {secret}")
                    else:
                        send_to_player(setter, f"RESUME_SETTER:{secret}")
                    for g in guessers:
                        send_to_player(g, "RESUME_GUESSER:" + json.dumps(rows))
                else:
                    guesses, rows, used = [], [], set()
                    if setter == 1:
                        while True:
                            raw = input(f"{sname} (Host), enter a 5-letter secret word (or 'rand' / 'say' / 'clear' / 'pause' / 'resign'): ").strip()
                            if raw.lower().startswith("say "):
                                msg = f"CHAT:{sname}: {raw[4:]}"
                                net.broadcast(f"PRINT:{msg[5:]}")
                                print(msg[5:])
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                continue
                            up = raw.upper()
                            if up in ('PAUSE', 'SAVE'):
                                save_game(snapshot("", []))
                                net.broadcast("ABORT:Host paused and saved the game.")
                                print(f"game paused and saved to {SAVE_FILE}.")
                                return
                            if up == "RESIGN":
                                if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                    net.broadcast(f"ABORT:{sname} (Host) resigned! Game over.")
                                    print("you resigned.")
                                    clear_save()
                                    return
                                continue
                            if up == "RAND":
                                secret = random.choice(words)
                                print(f"secret word chosen: {secret}")
                                break
                            if len(up) == 5 and up.isalpha():
                                secret = up
                                break
                            print("must be exactly 5 letters (A-Z), 'rand', 'say', 'pause', or 'resign'.")
                    else:
                        for g in guessers:
                            if g != 1:
                                send_to_player(g, f"PRINT:waiting for {sname} to pick a secret word...")
                        print(f"waiting for {sname} to pick a secret word...")
                        send_to_player(setter, "PICK_WORD:")
                        while True:
                            reply = recv_from_player(setter)
                            if not reply:
                                net.broadcast(f"ABORT:{sname} disconnected.")
                                print(f"{sname} disconnected.")
                                return
                            if reply.startswith("CHAT:"):
                                net.broadcast(f"PRINT:{reply[5:]}")
                                print(reply[5:])
                                send_to_player(setter, "PICK_WORD:")
                                continue
                            low = reply.strip().upper()
                            if low in ('PAUSE', 'SAVE'):
                                save_game(snapshot("", []))
                                net.broadcast(f"ABORT:{sname} paused and saved the game.")
                                print(f"{sname} paused the game. saved to {SAVE_FILE}.")
                                return
                            if low == 'RESIGN':
                                net.broadcast(f"ABORT:{sname} resigned! Game over.")
                                print(f"{sname} resigned!")
                                clear_save()
                                return
                            if low == 'RAND':
                                secret = random.choice(words)
                                send_to_player(setter, f"PRINT:secret word chosen: {secret}")
                                break
                            if len(low) == 5 and low.isalpha():
                                secret = low
                                break
                            send_to_player(setter, "PRINT:must be 5 letters (A-Z), 'rand', 'pause', or 'resign'.\nPICK_WORD:")

                    net.broadcast("START_GUESSING:")

                print_board(rows, used)
                net.broadcast("BOARD:" + json.dumps(rows))

                solved = False
                start_attempt = len(guesses) + 1
                for attempt in range(start_attempt, 7):
                    g_pid = guessers[(attempt - 1) % len(guessers)]
                    gname = net.names[g_pid]

                    for p in range(2, max_players + 1):
                        if p != g_pid:
                            send_to_player(p, f"PRINT:waiting for {gname} (guess {attempt}/6)...")
                    if g_pid != 1:
                        print(f"waiting for {gname} (guess {attempt}/6)...")

                    if g_pid == 1:
                        while True:
                            raw = input(f"{gname} (Host), guess {attempt}/6 (or 'say'/'clear'/'pause'/'resign'): ").strip()
                            if raw.lower().startswith("say "):
                                msg = f"CHAT:{gname}: {raw[4:]}"
                                net.broadcast(f"PRINT:{msg[5:]}")
                                print(msg[5:])
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                print_board(rows, used)
                                continue
                            up = raw.upper()
                            if up in ('PAUSE', 'SAVE'):
                                save_game(snapshot(secret, guesses))
                                net.broadcast("ABORT:Host paused and saved the game.")
                                print(f"game paused and saved to {SAVE_FILE}.")
                                return
                            if up == 'RESIGN':
                                if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                    net.broadcast(f"ABORT:{gname} (Host) resigned! Game over.")
                                    print("you resigned.")
                                    clear_save()
                                    return
                                continue
                            if len(up) == 5 and up.isalpha():
                                guess = up
                                break
                            print("enter a 5-letter word, 'say', 'pause', or 'resign'.")
                    else:
                        send_to_player(g_pid, f"GUESS:{attempt}")
                        while True:
                            reply = recv_from_player(g_pid)
                            if not reply:
                                save_game(snapshot(secret, guesses))
                                net.broadcast(f"ABORT:{gname} disconnected. Progress saved.")
                                print(f"{gname} disconnected. auto-saved to {SAVE_FILE}.")
                                return
                            if reply.startswith("CHAT:"):
                                net.broadcast(f"PRINT:{reply[5:]}")
                                print(reply[5:])
                                send_to_player(g_pid, f"GUESS:{attempt}")
                                continue
                            low = reply.strip().upper()
                            if low in ('PAUSE', 'SAVE'):
                                save_game(snapshot(secret, guesses))
                                net.broadcast(f"ABORT:{gname} paused and saved the game.")
                                print(f"{gname} paused the game. saved to {SAVE_FILE}.")
                                return
                            if low == 'RESIGN':
                                net.broadcast(f"ABORT:{gname} resigned! Game over.")
                                print(f"{gname} resigned!")
                                clear_save()
                                return
                            if len(low) == 5 and low.isalpha():
                                guess = low
                                break
                            send_to_player(g_pid, f"PRINT:enter a 5-letter word, 'pause', or 'resign'.\nGUESS:{attempt}")

                    guesses.append(guess)
                    fb = score_guess(secret, guess)
                    rows.append(fb)
                    used = compute_used(rows)

                    net.broadcast(f"PRINT:{gname} guessed: {guess} ({attempt}/6)")
                    print(f"{gname} guessed: {guess} ({attempt}/6)")
                    net.broadcast("BOARD:" + json.dumps(rows))
                    print_board(rows, used)

                    if guess == secret:
                        scores[g_pid] += 1
                        win_msg = f"{gname} guessed '{secret}' in {attempt}/6 tries! (+1 pt)"
                        net.broadcast(f"PRINT:{win_msg}")
                        print(win_msg)
                        net.log(f"Wordle Round {round_num}: {win_msg}")
                        clear_save()
                        solved = True
                        break

                if not solved:
                    scores[setter] += 1
                    fail_msg = f"Out of guesses! The word was '{secret}'. {sname} gets +1 pt!"
                    net.broadcast(f"PRINT:{fail_msg}")
                    print(fail_msg)
                    net.log(f"Wordle Round {round_num}: {fail_msg}")
                    clear_save()

                sb = " | ".join(f"{net.names[p]}: {scores[p]}" for p in range(1, max_players + 1))
                net.broadcast(f"PRINT:\nPRINT:Scores -> {sb}")
                print(f"\nScores -> {sb}")

                again = input("\nrotate setter & play another round? (y/n): ").strip().lower()
                net.broadcast("AGAIN" if again == 'y' else "STOP")
                if again != 'y':
                    break

                setter = (setter % max_players) + 1
                round_num += 1
        except KeyboardInterrupt:
            print("\ngame aborted by host.")
            clear_save()

    else:
        try:
            while True:
                data = net.receive()
                if not data:
                    print("host disconnected.")
                    return

                for line in data.split('\n'):
                    if not line:
                        continue
                    if line.startswith("ROUND:"):
                        _, rnum, s_id = line.split(":")
                        s_id = int(s_id)
                        role = "SETTER" if player_id == s_id else "GUESSER"
                        print(f"\n=== ROUND {rnum} | Setter: {net.names[s_id]} | You are: {role} ===")
                    elif line.startswith("RESUME_SETTER:"):
                        print(f"resuming — your secret word is: {line.split(':', 1)[1]}")
                    elif line.startswith("RESUME_GUESSER:"):
                        print("resuming round...")
                    elif line.startswith("PICK_WORD:"):
                        while True:
                            raw = input("enter a 5-letter secret word (or 'say', 'pause', 'resign'): ").strip()
                            if not raw:
                                continue
                            if raw.lower().startswith("say "):
                                chat_msg = f"CHAT:{net.names[player_id]}: {raw[4:]}"
                                net.send_to_host(chat_msg)
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                continue
                            if raw.upper() == 'RESIGN':
                                if input("confirm resign? (y/n): ").strip().lower() != 'y':
                                    continue
                            net.send_to_host(raw)
                            break
                    elif line.startswith("START_GUESSING:"):
                        print("secret word locked in! guessing begins...")
                    elif line.startswith("BOARD:"):
                        rows = json.loads(line[6:])
                        print_board(rows, compute_used(rows))
                    elif line.startswith("GUESS:"):
                        att = line.split(":")[1]
                        while True:
                            raw = input(f"your guess {att}/6 (or 'say', 'pause', 'resign'): ").strip()
                            if not raw:
                                continue
                            if raw.lower().startswith("say "):
                                chat_msg = f"CHAT:{net.names[player_id]}: {raw[4:]}"
                                net.send_to_host(chat_msg)
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                continue
                            if raw.upper() == 'RESIGN':
                                if input("confirm resign? (y/n): ").strip().lower() != 'y':
                                    continue
                            net.send_to_host(raw)
                            break
                    elif line.startswith("PRINT:"):
                        print(line[6:])
                    elif line.startswith("ABORT:"):
                        print(line[6:])
                        return
                    elif line == "AGAIN":
                        continue
                    elif line == "STOP":
                        return
        except KeyboardInterrupt:
            print("\ndisconnected.")

def play_wordle_sp(username, resume_data=None):
    words = load_words()
    if resume_data:
        secret = resume_data["secret"]
        guesses = list(resume_data["guesses"])
        wins = resume_data.get("wins", 0)
        played = resume_data.get("played", 0)
        rows = [score_guess(secret, g) for g in guesses]
        used = compute_used(rows)
        print(f"\n--- WORDLE SINGLEPLAYER RESUMED ({len(guesses)}/6 guesses) ---")
    else:
        secret = random.choice(words)
        guesses, rows, used = [], [], set()
        wins, played = 0, 0
        print(f"\n--- WORDLE SINGLEPLAYER ({username}) ---")

    print("commands: 5-letter word, 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            print_board(rows, used)
            solved = False
            start_attempt = len(guesses) + 1

            for attempt in range(start_attempt, 7):
                while True:
                    raw = input(f"guess {attempt}/6: ").strip()
                    if raw.lower() in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        print_board(rows, used)
                        continue
                    up = raw.upper()
                    if up in ('PAUSE', 'SAVE'):
                        with open(SP_SAVE_FILE, "w", encoding="utf-8") as f:
                            json.dump({
                                "secret": secret, "guesses": guesses,
                                "wins": wins, "played": played
                            }, f, indent=2)
                        print(f"game paused and saved to {SP_SAVE_FILE}.")
                        return
                    if up == 'RESIGN':
                        if input("confirm resign? (y/n): ").strip().lower() == 'y':
                            print(f"you resigned. the word was '{secret}'.")
                            if os.path.exists(SP_SAVE_FILE):
                                os.remove(SP_SAVE_FILE)
                            return
                        continue
                    if len(up) == 5 and up.isalpha():
                        guess = up
                        break
                    print("enter a 5-letter word, 'clear', 'pause', or 'resign'.")

                guesses.append(guess)
                rows.append(score_guess(secret, guess))
                used = compute_used(rows)
                print_board(rows, used)

                if guess == secret:
                    wins += 1
                    played += 1
                    print(f"cracked '{secret}' in {attempt}/6 tries!")
                    if os.path.exists(SP_SAVE_FILE):
                        os.remove(SP_SAVE_FILE)
                    solved = True
                    break

            if not solved:
                played += 1
                print(f"out of guesses! the word was '{secret}'.")
                if os.path.exists(SP_SAVE_FILE):
                    os.remove(SP_SAVE_FILE)

            print(f"Stats -> Solved: {wins}/{played}")
            if input("\nplay another word? (y/n): ").strip().lower() != 'y':
                break

            secret = random.choice(words)
            guesses, rows, used = [], [], set()
    except KeyboardInterrupt:
        print("\ngame exited.")