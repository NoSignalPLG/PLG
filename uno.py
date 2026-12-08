import os
import json
import random

SAVE_FILE = "uno_save.json"
SP_SAVE_FILE = "uno_sp_save.json"
PENALTY_CARDS = 5

COLORS = ['R', 'Y', 'G', 'B']
COLOR_NAMES = {'R': 'Red', 'Y': 'Yellow', 'G': 'Green', 'B': 'Blue'}


def save_game(data, path=SAVE_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_save(path=SAVE_FILE):
    if os.path.exists(path):
        os.remove(path)


def build_deck():
    deck = []
    for c in COLORS:
        deck.append(f"{c}0")
        for val in ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'SKIP', 'REV', '+2']:
            deck.append(f"{c}{val}")
            deck.append(f"{c}{val}")
    for _ in range(4):
        deck.append("WILD")
        deck.append("W+4")
    random.shuffle(deck)
    return deck


def draw_cards(deck, discard, count):
    drawn = []
    for _ in range(count):
        if not deck:
            if len(discard) > 1:
                top = discard.pop()
                deck.extend(discard)
                discard.clear()
                discard.append(top)
                random.shuffle(deck)
            else:
                deck.extend(build_deck())
        drawn.append(deck.pop())
    return drawn


def card_parts(card):
    if card in ("WILD", "W+4"):
        return "W", card
    return card[0], card[1:]


def can_play(card, top_card, active_color):
    c_col, c_val = card_parts(card)
    if c_col == "W":
        return True
    _, top_val = card_parts(top_card)
    return c_col == active_color or c_val == top_val


def sort_hand(hand):
    order = {'R': 0, 'Y': 1, 'G': 2, 'B': 3, 'W': 4}
    return sorted(hand, key=lambda c: (order[card_parts(c)[0]], c))


def fmt_hand(hand):
    return " ".join(f"{i + 1}:[{c}]" for i, c in enumerate(hand))


def parse_play(raw, hand):
    tokens = raw.strip().split()
    if not tokens:
        return None, None, False
    uno_called = False
    clean = []
    for t in tokens:
        if t.lower().rstrip('!') == "uno":
            uno_called = True
        else:
            clean.append(t)
    if not clean:
        return None, None, False

    card_tok = clean[0].upper()
    wild_col = clean[1].upper() if len(clean) >= 2 else None
    if wild_col and wild_col[0] in COLORS:
        wild_col = wild_col[0]
    else:
        wild_col = None

    idx = None
    if card_tok.isdigit():
        num = int(card_tok)
        if 1 <= num <= len(hand):
            idx = num - 1
    else:
        for i, c in enumerate(hand):
            if c.upper() == card_tok:
                idx = i
                break

    if idx is None:
        return None, None, False
    return idx, wild_col, uno_called


def parse_drawn_reply(raw):
    tokens = [t.lower().rstrip('!') for t in raw.strip().split()]
    if not tokens:
        return False, None, False
    play_it = tokens[0] in ('y', 'yes', 'play')
    uno_called = "uno" in tokens
    wild_col = None
    for t in tokens[1:]:
        if t != "uno" and t.upper()[0] in COLORS:
            wild_col = t.upper()[0]
            break
    return play_it, wild_col, uno_called


def bot_choose_card(hand, top_card, active_color, next_hand_len):
    playable = [i for i, c in enumerate(hand) if can_play(c, top_card, active_color)]
    if not playable:
        return None, None

    def score_idx(i):
        c = hand[i]
        col, val = card_parts(c)
        s = 0
        if next_hand_len <= 2 and val in ('+2', 'W+4', 'SKIP', 'REV'):
            s += 50
        elif val in ('+2', 'SKIP', 'REV'):
            s += 20
        elif col != 'W':
            s += 10
        return s

    playable.sort(key=score_idx, reverse=True)
    chosen = playable[0]
    if card_parts(hand[chosen])[0] == 'W':
        counts = {c: sum(1 for h in hand if card_parts(h)[0] == c) for c in COLORS}
        best_col = max(COLORS, key=lambda c: (counts[c], random.random()))
        return chosen, best_col
    return chosen, None


def play_uno_sp(username, resume_data=None):
    if resume_data:
        num_players = resume_data["num_players"]
        names = {int(k): v for k, v in resume_data["names"].items()}
        hands = {int(k): v for k, v in resume_data["hands"].items()}
        deck = resume_data["deck"]
        discard = resume_data["discard"]
        active_color = resume_data["active_color"]
        turn = resume_data["turn"]
        direction = resume_data["direction"]
        print(f"\n--- UNO SINGLEPLAYER RESUMED ({num_players}p) ---")
    else:
        print("\n--- UNO SINGLEPLAYER ---")
        while True:
            raw_b = input("how many AI bots (1-5, blank=3)? ").strip()
            if raw_b == '':
                bots = 3
                break
            if raw_b.isdigit() and 1 <= int(raw_b) <= 5:
                bots = int(raw_b)
                break
            print("enter a number between 1 and 5")

        while True:
            raw_c = input("starting cards per player (3-15, blank=7)? ").strip()
            if raw_c == '':
                start_cards = 7
                break
            if raw_c.isdigit() and 3 <= int(raw_c) <= 15:
                start_cards = int(raw_c)
                break
            print("enter a number between 3 and 15")

        num_players = bots + 1
        names = {1: username}
        for i in range(2, num_players + 1):
            names[i] = f"Bot {i - 1}"

        deck = build_deck()
        hands = {p: sort_hand(draw_cards(deck, [], start_cards)) for p in range(1, num_players + 1)}
        discard = []
        while True:
            starter = deck.pop()
            if card_parts(starter)[0] != 'W':
                discard.append(starter)
                active_color = card_parts(starter)[0]
                break
            deck.insert(0, starter)
            random.shuffle(deck)
        turn = 1
        direction = 1

    print("commands: <card# or name> [R/Y/G/B], 'draw', 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            top_card = discard[-1]
            dir_lbl = "Clockwise" if direction == 1 else "Reverse"
            counts = " | ".join(
                f"{names[p]}: {len(hands[p])}{' (UNO!)' if len(hands[p]) == 1 else ''}"
                for p in range(1, num_players + 1)
            )
            print("\n========================================")
            print(f"Top Card: [{top_card}]  |  Active Color: {COLOR_NAMES[active_color]} ({active_color})  |  Order: {dir_lbl}")
            print(f"Hands -> {counts}")

            for p in range(1, num_players + 1):
                if len(hands[p]) == 0:
                    clear_save(SP_SAVE_FILE)
                    print(f"\nUNO OUT! {names[p]} emptied their hand and wins the game!")
                    return

            if turn == 1:
                hands[1] = sort_hand(hands[1])
                print(f"Your hand: {fmt_hand(hands[1])}")
                has_move = any(can_play(c, top_card, active_color) for c in hands[1])
                if not has_move:
                    print("no playable cards — type 'draw' to draw a card.")

                while True:
                    raw = input(f"{username}, play card (e.g. 1, R7, W+4 B, or 'draw'): ").strip()
                    low = raw.lower()
                    if low in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        print(f"Top Card: [{top_card}] | Active Color: {COLOR_NAMES[active_color]} ({active_color})")
                        print(f"Your hand: {fmt_hand(hands[1])}")
                        continue
                    if low in ('pause', 'save'):
                        save_game({
                            "num_players": num_players,
                            "names": {str(k): v for k, v in names.items()},
                            "hands": {str(k): v for k, v in hands.items()},
                            "deck": deck, "discard": discard,
                            "active_color": active_color, "turn": turn, "direction": direction
                        }, SP_SAVE_FILE)
                        print(f"game paused and saved to {SP_SAVE_FILE}.")
                        return
                    if low == 'resign':
                        if input("confirm resign? (y/n): ").strip().lower() == 'y':
                            clear_save(SP_SAVE_FILE)
                            print("you resigned.")
                            return
                        continue
                    if low in ('d', 'draw'):
                        drawn = draw_cards(deck, discard, 1)[0]
                        hands[1].append(drawn)
                        print(f"you drew [{drawn}].")
                        if can_play(drawn, top_card, active_color):
                            ans = input(f"[{drawn}] is playable! play it now? (y/n): ").strip()
                            play_it, wild_col, uno_called = parse_drawn_reply(ans)
                            if play_it:
                                idx = len(hands[1]) - 1
                                if card_parts(drawn)[0] == 'W' and not wild_col:
                                    while wild_col not in COLORS:
                                        wild_col = input("pick color (R/Y/G/B): ").strip().upper()
                                card = hands[1].pop(idx)
                                discard.append(card)
                                col, val = card_parts(card)
                                active_color = wild_col if col == 'W' else col
                                if len(hands[1]) == 1:
                                    if uno_called:
                                        print(f"{username} yells UNO!")
                                    else:
                                        hands[1].extend(draw_cards(deck, discard, PENALTY_CARDS))
                                        print(f"forgot to say UNO! drew {PENALTY_CARDS} penalty cards.")
                                step = 1
                                if val == 'REV':
                                    if num_players == 2:
                                        step = 2
                                    else:
                                        direction *= -1
                                elif val == 'SKIP':
                                    step = 2
                                elif val == '+2':
                                    victim = ((turn - 1 + direction) % num_players) + 1
                                    hands[victim].extend(draw_cards(deck, discard, 2))
                                    print(f"{names[victim]} draws 2 cards and loses their turn!")
                                    step = 2
                                elif val == 'W+4':
                                    victim = ((turn - 1 + direction) % num_players) + 1
                                    hands[victim].extend(draw_cards(deck, discard, 4))
                                    print(f"{names[victim]} draws 4 cards and loses their turn!")
                                    step = 2
                                turn = ((turn - 1 + direction * step) % num_players) + 1
                                break
                        turn = ((turn - 1 + direction) % num_players) + 1
                        break

                    idx, wild_col, uno_called = parse_play(raw, hands[1])
                    if idx is None:
                        print("invalid card. enter card number (1-N) or card name (e.g. R7, WILD G)")
                        continue
                    card = hands[1][idx]
                    if not can_play(card, top_card, active_color):
                        print(f"[{card}] cannot be played on [{top_card}] ({COLOR_NAMES[active_color]}).")
                        continue
                    col, val = card_parts(card)
                    if col == 'W' and not wild_col:
                        while wild_col not in COLORS:
                            wild_col = input("choose active color (R/Y/G/B): ").strip().upper()

                    hands[1].pop(idx)
                    discard.append(card)
                    active_color = wild_col if col == 'W' else col
                    print(f"you played [{card}]" + (f" -> color set to {COLOR_NAMES[active_color]}" if col == 'W' else "") + ".")

                    if len(hands[1]) == 1:
                        if uno_called:
                            print(f"{username} yells UNO!")
                        else:
                            hands[1].extend(draw_cards(deck, discard, PENALTY_CARDS))
                            print(f"forgot to say UNO! drew {PENALTY_CARDS} penalty cards.")

                    step = 1
                    if val == 'REV':
                        if num_players == 2:
                            step = 2
                        else:
                            direction *= -1
                    elif val == 'SKIP':
                        step = 2
                    elif val == '+2':
                        victim = ((turn - 1 + direction) % num_players) + 1
                        hands[victim].extend(draw_cards(deck, discard, 2))
                        print(f"{names[victim]} draws 2 cards and is skipped!")
                        step = 2
                    elif val == 'W+4':
                        victim = ((turn - 1 + direction) % num_players) + 1
                        hands[victim].extend(draw_cards(deck, discard, 4))
                        print(f"{names[victim]} draws 4 cards and is skipped!")
                        step = 2
                    turn = ((turn - 1 + direction * step) % num_players) + 1
                    break
            else:
                next_p = ((turn - 1 + direction) % num_players) + 1
                idx, wild_col = bot_choose_card(hands[turn], top_card, active_color, len(hands[next_p]))
                if idx is None:
                    drawn = draw_cards(deck, discard, 1)[0]
                    hands[turn].append(drawn)
                    if can_play(drawn, top_card, active_color):
                        idx = len(hands[turn]) - 1
                        if card_parts(drawn)[0] == 'W':
                            wild_col = random.choice(COLORS)
                    else:
                        print(f"{names[turn]} drew a card and passed.")
                        turn = ((turn - 1 + direction) % num_players) + 1
                        continue

                card = hands[turn].pop(idx)
                discard.append(card)
                col, val = card_parts(card)
                active_color = wild_col if col == 'W' else col
                msg = f"{names[turn]} played [{card}]"
                if col == 'W':
                    msg += f" -> {COLOR_NAMES[active_color]}"
                if len(hands[turn]) == 1:
                    msg += " -- UNO!"
                print(msg)

                step = 1
                if val == 'REV':
                    if num_players == 2:
                        step = 2
                    else:
                        direction *= -1
                elif val == 'SKIP':
                    step = 2
                elif val == '+2':
                    victim = ((turn - 1 + direction) % num_players) + 1
                    hands[victim].extend(draw_cards(deck, discard, 2))
                    print(f"{names[victim]} draws 2 cards and is skipped!")
                    step = 2
                elif val == 'W+4':
                    victim = ((turn - 1 + direction) % num_players) + 1
                    hands[victim].extend(draw_cards(deck, discard, 4))
                    print(f"{names[victim]} draws 4 cards and is skipped!")
                    step = 2
                turn = ((turn - 1 + direction * step) % num_players) + 1
    except KeyboardInterrupt:
        print("\ngame exited.")


def play_uno(net, player_id, max_players, resume_data=None):
    if net.is_host:
        if resume_data:
            hands = {int(k): v for k, v in resume_data["hands"].items()}
            deck = resume_data["deck"]
            discard = resume_data["discard"]
            active_color = resume_data["active_color"]
            turn = resume_data["turn"]
            direction = resume_data["direction"]
            print(f"\n--- UNO RESUMED ({max_players}p) ---")
            net.log(f"Game Resumed: UNO ({max_players}p)")
        else:
            print(f"\n--- UNO ({max_players}p) ---")
            while True:
                raw_c = input("starting cards per player (3-15, blank=7)? ").strip()
                if raw_c == '':
                    start_cards = 7
                    break
                if raw_c.isdigit() and 3 <= int(raw_c) <= 15:
                    start_cards = int(raw_c)
                    break
                print("enter a number between 3 and 15")

            deck = build_deck()
            hands = {p: sort_hand(draw_cards(deck, [], start_cards)) for p in range(1, max_players + 1)}
            discard = []
            while True:
                starter = deck.pop()
                if card_parts(starter)[0] != 'W':
                    discard.append(starter)
                    active_color = card_parts(starter)[0]
                    break
                deck.insert(0, starter)
                random.shuffle(deck)
            turn = 1
            direction = 1
            net.log(f"Game Started: UNO ({max_players}p, {start_cards} cards each)")

        print("commands: <card# or name> [R/Y/G/B], 'draw', 'say <msg>', 'clear'/'cls', 'pause', 'resign'")

        def apply_card_effect(actor_p, card, wild_col, uno_called):
            nonlocal active_color, turn, direction
            discard.append(card)
            col, val = card_parts(card)
            active_color = wild_col if col == 'W' else col
            aname = net.names[actor_p]
            play_msg = f"{aname} played [{card}]" + (f" -> Color: {COLOR_NAMES[active_color]}" if col == 'W' else "")
            net.broadcast(f"PRINT:{play_msg}")
            print(play_msg)
            net.log(f"Action: {play_msg}")

            if len(hands[actor_p]) == 1:
                if uno_called:
                    umsg = f"{aname} called UNO!"
                    net.broadcast(f"PRINT:{umsg}")
                    print(umsg)
                else:
                    hands[actor_p].extend(draw_cards(deck, discard, PENALTY_CARDS))
                    pmsg = f"{aname} forgot to say UNO and drew {PENALTY_CARDS} penalty cards!"
                    net.broadcast(f"PRINT:{pmsg}")
                    print(pmsg)

            step = 1
            if val == 'REV':
                if max_players == 2:
                    step = 2
                else:
                    direction *= -1
                    net.broadcast("PRINT:Direction reversed!")
                    print("Direction reversed!")
            elif val == 'SKIP':
                step = 2
            elif val == '+2':
                victim = ((actor_p - 1 + direction) % max_players) + 1
                hands[victim].extend(draw_cards(deck, discard, 2))
                vmsg = f"{net.names[victim]} draws 2 cards and loses their turn!"
                net.broadcast(f"PRINT:{vmsg}")
                print(vmsg)
                step = 2
            elif val == 'W+4':
                victim = ((actor_p - 1 + direction) % max_players) + 1
                hands[victim].extend(draw_cards(deck, discard, 4))
                vmsg = f"{net.names[victim]} draws 4 cards and loses their turn!"
                net.broadcast(f"PRINT:{vmsg}")
                print(vmsg)
                step = 2
            turn = ((actor_p - 1 + direction * step) % max_players) + 1

        try:
            while True:
                top_card = discard[-1]
                dir_lbl = "Clockwise" if direction == 1 else "Reverse"
                counts = " | ".join(
                    f"{net.names[p]}: {len(hands[p])}{' (UNO!)' if len(hands[p]) == 1 else ''}"
                    for p in range(1, max_players + 1)
                )
                banner = (
                    f"\n========================================\n"
                    f"Top Card: [{top_card}]  |  Active Color: {COLOR_NAMES[active_color]} ({active_color})  |  Order: {dir_lbl}\n"
                    f"Hands -> {counts}"
                )
                for line in banner.split('\n'):
                    net.broadcast(f"PRINT:{line}")
                print(banner)

                for p in range(1, max_players + 1):
                    if len(hands[p]) == 0:
                        clear_save()
                        win_msg = f"UNO OUT! {net.names[p]} emptied their hand and wins!"
                        net.broadcast(f"PRINT:{win_msg}\nQUIT:")
                        print(win_msg)
                        net.log(f"Game Over: {win_msg}")
                        return

                snapshot = {
                    "max_players": max_players,
                    "hands": {str(k): v for k, v in hands.items()},
                    "deck": deck, "discard": discard,
                    "active_color": active_color, "turn": turn, "direction": direction
                }

                for p in range(2, max_players + 1):
                    hands[p] = sort_hand(hands[p])
                    net.send_to_client(p - 2, f"HAND:{json.dumps(hands[p])}")

                curr_name = net.names[turn]
                net.broadcast(f"PRINT:Turn: {curr_name}")
                print(f"Turn: {curr_name}")

                if turn == 1:
                    hands[1] = sort_hand(hands[1])
                    print(f"Your hand: {fmt_hand(hands[1])}")
                    while True:
                        raw = input(f"{curr_name} (Host), play card or 'draw' [say/clear/pause/resign]: ").strip()
                        low = raw.lower()
                        if low.startswith("say "):
                            msg = f"{curr_name}: {raw[4:]}"
                            net.broadcast(f"PRINT:{msg}")
                            print(msg)
                            continue
                        if low in ('clear', 'cls'):
                            os.system('cls' if os.name == 'nt' else 'clear')
                            print(f"Your hand: {fmt_hand(hands[1])}")
                            continue
                        if low in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast("PRINT:Host paused and saved the game.\nQUIT:")
                            print(f"game paused and saved to {SAVE_FILE}.")
                            net.log("Game Paused: UNO")
                            return
                        if low == 'resign':
                            if input("confirm resign? (y/n): ").strip().lower() == 'y':
                                net.broadcast(f"PRINT:{curr_name} (Host) resigned! Game over.\nQUIT:")
                                clear_save()
                                return
                            continue
                        if low in ('d', 'draw'):
                            drawn = draw_cards(deck, discard, 1)[0]
                            hands[1].append(drawn)
                            print(f"you drew [{drawn}].")
                            if can_play(drawn, top_card, active_color):
                                ans = input(f"[{drawn}] is playable! play it now? (y/n): ").strip()
                                play_it, wild_col, uno_called = parse_drawn_reply(ans)
                                if play_it:
                                    if card_parts(drawn)[0] == 'W' and not wild_col:
                                        while wild_col not in COLORS:
                                            wild_col = input("pick color (R/Y/G/B): ").strip().upper()
                                    card = hands[1].pop()
                                    apply_card_effect(1, card, wild_col, uno_called)
                                    break
                            dmsg = f"{curr_name} drew a card."
                            net.broadcast(f"PRINT:{dmsg}")
                            turn = ((turn - 1 + direction) % max_players) + 1
                            break

                        idx, wild_col, uno_called = parse_play(raw, hands[1])
                        if idx is None:
                            print("invalid card. enter card# or name (e.g. 1, R7, WILD B)")
                            continue
                        card = hands[1][idx]
                        if not can_play(card, top_card, active_color):
                            print(f"[{card}] cannot be played on [{top_card}] ({COLOR_NAMES[active_color]}).")
                            continue
                        if card_parts(card)[0] == 'W' and not wild_col:
                            while wild_col not in COLORS:
                                wild_col = input("pick color (R/Y/G/B): ").strip().upper()
                        hands[1].pop(idx)
                        apply_card_effect(1, card, wild_col, uno_called)
                        break
                else:
                    cidx = turn - 2
                    net.send_to_client(cidx, f"YOUR_TURN:{top_card}:{active_color}")
                    while True:
                        rep = net.receive_from_client(cidx)
                        if not rep:
                            save_game(snapshot)
                            net.broadcast(f"PRINT:{curr_name} disconnected. Progress saved.\nQUIT:")
                            print(f"{curr_name} disconnected. auto-saved to {SAVE_FILE}.")
                            return
                        if rep.startswith("CHAT:"):
                            net.broadcast(f"PRINT:{rep[5:]}")
                            print(rep[5:])
                            net.send_to_client(cidx, f"YOUR_TURN:{top_card}:{active_color}")
                            continue
                        if rep.lower() in ('pause', 'save'):
                            save_game(snapshot)
                            net.broadcast(f"PRINT:{curr_name} paused and saved the game.\nQUIT:")
                            print(f"{curr_name} paused the game. saved to {SAVE_FILE}.")
                            return
                        if rep.lower() == 'resign':
                            net.broadcast(f"PRINT:{curr_name} resigned! Game over.\nQUIT:")
                            clear_save()
                            return
                        if rep.lower() in ('d', 'draw'):
                            drawn = draw_cards(deck, discard, 1)[0]
                            hands[turn].append(drawn)
                            if can_play(drawn, top_card, active_color):
                                net.send_to_client(cidx, f"DRAWN_PLAY:{drawn}")
                                ans = net.receive_from_client(cidx)
                                if not ans:
                                    save_game(snapshot)
                                    return
                                parts = ans.split(":")
                                if parts[0] == "PLAY_DRAWN":
                                    wcol = parts[1] if parts[1] in COLORS else None
                                    ucall = (parts[2] == "1")
                                    card = hands[turn].pop()
                                    apply_card_effect(turn, card, wcol, ucall)
                                    break
                            else:
                                net.send_to_client(cidx, f"PRINT:You drew [{drawn}] (not playable).")
                            dmsg = f"{curr_name} drew a card."
                            net.broadcast(f"PRINT:{dmsg}")
                            print(dmsg)
                            turn = ((turn - 1 + direction) % max_players) + 1
                            break

                        idx, wild_col, uno_called = parse_play(rep, hands[turn])
                        if idx is None:
                            net.send_to_client(cidx, f"PRINT:invalid card.\nYOUR_TURN:{top_card}:{active_color}")
                            continue
                        card = hands[turn][idx]
                        if not can_play(card, top_card, active_color):
                            net.send_to_client(cidx, f"PRINT:[{card}] cannot be played on [{top_card}] ({COLOR_NAMES[active_color]}).\nYOUR_TURN:{top_card}:{active_color}")
                            continue
                        if card_parts(card)[0] == 'W' and not wild_col:
                            net.send_to_client(cidx, f"PRINT:include color for Wild (e.g. WILD R).\nYOUR_TURN:{top_card}:{active_color}")
                            continue
                        hands[turn].pop(idx)
                        apply_card_effect(turn, card, wild_col, uno_called)
                        break
        except KeyboardInterrupt:
            print("\ngame aborted by host.")
            clear_save()

    else:
        my_hand = []
        try:
            while True:
                data = net.receive()
                if not data:
                    print("host disconnected.")
                    return
                for line in data.split('\n'):
                    if not line:
                        continue
                    if line.startswith("HAND:"):
                        my_hand = json.loads(line[5:])
                    elif line.startswith("PRINT:"):
                        print(line[6:])
                    elif line.startswith("YOUR_TURN:"):
                        _, top_c, act_col = line.split(":")
                        print(f"Your hand: {fmt_hand(my_hand)}")
                        while True:
                            raw = input(f"your turn on [{top_c}] ({COLOR_NAMES[act_col]}) -> card# / name / 'draw' [say/clear/pause/resign]: ").strip()
                            if not raw:
                                continue
                            if raw.lower().startswith("say "):
                                net.send_to_host(f"CHAT:{net.names[player_id]}: {raw[4:]}")
                                continue
                            if raw.lower() in ('clear', 'cls'):
                                os.system('cls' if os.name == 'nt' else 'clear')
                                print(f"Your hand: {fmt_hand(my_hand)}")
                                continue
                            if raw.lower() == 'resign':
                                if input("confirm resign? (y/n): ").strip().lower() != 'y':
                                    continue
                                net.send_to_host("resign")
                                break
                            if raw.lower() in ('pause', 'save', 'd', 'draw'):
                                net.send_to_host(raw)
                                break
                            idx, wild_col, uno_called = parse_play(raw, my_hand)
                            if idx is None:
                                print("invalid card. enter card number or name (e.g. 1, R7, WILD G)")
                                continue
                            card = my_hand[idx]
                            if card_parts(card)[0] == 'W' and not wild_col:
                                while wild_col not in COLORS:
                                    wild_col = input("pick color (R/Y/G/B): ").strip().upper()
                            out_cmd = f"{card} {wild_col}" if wild_col else card
                            if uno_called:
                                out_cmd += " uno"
                            net.send_to_host(out_cmd)
                            break
                    elif line.startswith("DRAWN_PLAY:"):
                        d_card = line.split(":")[1]
                        ans = input(f"You drew [{d_card}] -- it's playable! play it now? (y/n): ").strip()
                        play_it, wcol, uno_called = parse_drawn_reply(ans)
                        if play_it:
                            if card_parts(d_card)[0] == 'W' and not wcol:
                                while wcol not in COLORS:
                                    wcol = input("pick color (R/Y/G/B): ").strip().upper()
                            ucall = "1" if uno_called else "0"
                            net.send_to_host(f"PLAY_DRAWN:{wcol}:{ucall}")
                        else:
                            net.send_to_host("KEEP_DRAWN")
                    elif line.startswith("QUIT:"):
                        return
        except KeyboardInterrupt:
            print("\ndisconnected.")