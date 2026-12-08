import os
import json
import random
from consent import ask_pledge

SAVE_FILE = "blackjack_save.json"
SP_SAVE_FILE = "blackjack_sp_save.json"

DISCLAIMER = (
    "\n======================================================================\n"
    "DISCLAIMER: NO GAMBLING IS ENDORSED. THIS IS PURELY FICTIONAL.\n"
    "THE CREATOR (NoSignal) IS NOT RESPONSIBLE FOR ANYONE WHO PARTAKES IN\n"
    "GAMBLING USING THIS. Don't gamble guys, it's not cool.\n"
    "======================================================================\n"
)

SUITS = ['H', 'D', 'C', 'S']
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']


def check_consent():
    print(DISCLAIMER)

    body = (
        "\nBefore you play Blackjack, you need to agree to this:\n"
        "  - This is a fictional game played with fake chips, nothing more.\n"
        "  - You will NOT use it to gamble in any way: no real money, no bets with\n"
        "    friends, no using it to decide anything of value.\n"
        "  - You will not hold NoSignal responsible if anyone else does."
    )
    declined = (
        "\nUnderstood. Blackjack will not run without that agreement.\n"
        "Delete consent.json if you change your mind."
    )
    return ask_pledge("blackjack", body, declined)


def build_shoe(num_decks=4):
    shoe = [f"{r}{s}" for _ in range(num_decks) for s in SUITS for r in RANKS]
    random.shuffle(shoe)
    return shoe


def hand_value(cards):
    total = 0
    aces = 0
    for c in cards:
        r = c[:-1]
        if r in ('J', 'Q', 'K'):
            total += 10
        elif r == 'A':
            total += 11
            aces += 1
        else:
            total += int(r)
    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total


def format_hand(cards, hide_second=False):
    if hide_second and len(cards) >= 2:
        return f"[{cards[0]}] [??]"
    return " ".join(f"[{c}]" for c in cards)


def save_state(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def clear_save(path):
    if os.path.exists(path):
        os.remove(path)


def render_table(round_num, names, chips, hands, dealer_hand, hide_dealer=True):
    status = " | ".join(f"{names[i]}: ${chips[i]}" for i in range(len(names)))
    print(f"\n=== ROUND {round_num} | {status} ===")
    if hide_dealer:
        print(f"Dealer shows: {format_hand(dealer_hand, hide_second=True)}")
    else:
        print(f"Dealer hand:  {format_hand(dealer_hand)}  (total: {hand_value(dealer_hand)})")
    for i, name in enumerate(names):
        if hands[i]:
            val = hand_value(hands[i])
            tag = " (BUST)" if val > 21 else (" (BLACKJACK!)" if len(hands[i]) == 2 and val == 21 else "")
            print(f"  {name:<12}: {format_hand(hands[i])}  (total: {val}){tag}")


def play_blackjack_sp(username="Player", resume_data=None):
    if not check_consent():
        return
    names = [username, "Dealer"]
    if resume_data:
        chips = resume_data.get("chips", [500])
        round_num = resume_data.get("round_num", 1)
        shoe = resume_data.get("shoe") or build_shoe()
    else:
        chips = [500]
        round_num = 1
        shoe = build_shoe()

    while True:
        if chips[0] <= 0:
            print("You ran out of chips! The house spots you a $50 rebuy credit.")
            chips[0] = 50

        if len(shoe) < 30:
            shoe = build_shoe()

        print(f"\n--- Round {round_num} | Your Bankroll: ${chips[0]} ---")
        while True:
            raw = input(f"Place your bet (1-{chips[0]}, or 'pause'/'resign'): ").strip().lower()
            if raw in ('clear', 'cls'):
                os.system('cls' if os.name == 'nt' else 'clear')
                continue
            if raw in ('pause', 'save'):
                save_state(SP_SAVE_FILE, {"names": [username], "chips": chips, "round_num": round_num, "shoe": shoe})
                print(f"Saved Blackjack progress to {SP_SAVE_FILE}.")
                return
            if raw == 'resign':
                if input("Quit table and clear save? (y/n): ").strip().lower() == 'y':
                    clear_save(SP_SAVE_FILE)
                    return
                continue
            try:
                bet = int(raw)
                if 1 <= bet <= chips[0]:
                    break
            except ValueError:
                pass
            print(f"Enter a valid bet between 1 and {chips[0]}.")

        chips[0] -= bet
        p_hand = [shoe.pop(), shoe.pop()]
        d_hand = [shoe.pop(), shoe.pop()]

        p_val = hand_value(p_hand)
        d_val = hand_value(d_hand)

        if p_val == 21:
            render_table(round_num, [username], chips, [p_hand], d_hand, hide_dealer=False)
            if d_val == 21:
                print("Both have Blackjack! Push — bet returned.")
                chips[0] += bet
            else:
                win = int(bet * 2.5)
                chips[0] += win
                print(f"NATURAL BLACKJACK! You win ${win - bet}!")
        else:
            doubled = False
            while hand_value(p_hand) < 21:
                render_table(round_num, [username], chips, [p_hand], d_hand, hide_dealer=True)
                can_double = (len(p_hand) == 2 and chips[0] >= bet)
                opts = "[h] Hit  [s] Stand" + ("  [d] Double" if can_double else "")
                act = input(f"Action ({opts}): ").strip().lower()
                if act in ('clear', 'cls'):
                    os.system('cls' if os.name == 'nt' else 'clear')
                    continue
                if act in ('pause', 'save'):
                    chips[0] += bet
                    save_state(SP_SAVE_FILE, {"names": [username], "chips": chips, "round_num": round_num, "shoe": shoe})
                    print(f"Saved Blackjack progress to {SP_SAVE_FILE}.")
                    return
                if act == 'resign':
                    if input("Forfeit hand and quit? (y/n): ").strip().lower() == 'y':
                        clear_save(SP_SAVE_FILE)
                        return
                    continue
                if act == 'h':
                    p_hand.append(shoe.pop())
                elif act == 'd' and can_double:
                    chips[0] -= bet
                    bet *= 2
                    p_hand.append(shoe.pop())
                    doubled = True
                    break
                elif act == 's':
                    break
                else:
                    print("Invalid choice.")

            p_val = hand_value(p_hand)
            if p_val > 21:
                render_table(round_num, [username], chips, [p_hand], d_hand, hide_dealer=False)
                print(f"BUST ({p_val})! You lose ${bet}.")
            else:
                while hand_value(d_hand) < 17:
                    d_hand.append(shoe.pop())
                d_val = hand_value(d_hand)
                render_table(round_num, [username], chips, [p_hand], d_hand, hide_dealer=False)
                if d_val > 21 or p_val > d_val:
                    chips[0] += bet * 2
                    print(f"You win ${bet}!")
                elif p_val == d_val:
                    chips[0] += bet
                    print("Push! Bet returned.")
                else:
                    print(f"Dealer wins ({d_val} vs {p_val}). You lose ${bet}.")

        round_num += 1
        again = input("\nPlay another hand? (y/n, or 'save'): ").strip().lower()
        if again in ('save', 'pause'):
            save_state(SP_SAVE_FILE, {"names": [username], "chips": chips, "round_num": round_num, "shoe": shoe})
            print(f"Saved Blackjack progress to {SP_SAVE_FILE}.")
            return
        if again != 'y':
            save_state(SP_SAVE_FILE, {"names": [username], "chips": chips, "round_num": round_num, "shoe": shoe})
            print("Chips saved for next session. Later!")
            return


def play_blackjack(net, my_id, names, resume_data=None):
    if not check_consent():
        return
    num_players = len(names)
    if net.is_host:
        if resume_data:
            chips = resume_data.get("chips", [500] * num_players)
            round_num = resume_data.get("round_num", 1)
            shoe = resume_data.get("shoe") or build_shoe()
        else:
            chips = [500] * num_players
            round_num = 1
            shoe = build_shoe()

        while True:
            for i in range(num_players):
                if chips[i] <= 0:
                    chips[i] = 50
            if len(shoe) < 40:
                shoe = build_shoe()

            bets = [0] * num_players
            for i in range(num_players):
                net.broadcast(f"STATE:{json.dumps({'round': round_num, 'chips': chips, 'bets': bets, 'turn': i})}")
                if i == my_id:
                    while True:
                        raw = input(f"[Your chips: ${chips[i]}] Bet (1-{chips[i]}, or 'pause'/'resign'): ").strip().lower()
                        if raw == 'pause':
                            net.broadcast("PAUSED")
                            save_state(SAVE_FILE, {"names": names, "chips": chips, "round_num": round_num, "shoe": shoe})
                            return
                        if raw == 'resign':
                            net.broadcast(f"QUIT:{names[i]}")
                            clear_save(SAVE_FILE)
                            return
                        try:
                            b = int(raw)
                            if 1 <= b <= chips[i]:
                                bets[i] = b
                                break
                        except ValueError:
                            pass
                        print("Invalid bet.")
                else:
                    print(f"Waiting for {names[i]} to place a bet...")
                    msg = net.recv_from(i)
                    if not msg or msg == "PAUSE":
                        net.broadcast("PAUSED")
                        save_state(SAVE_FILE, {"names": names, "chips": chips, "round_num": round_num, "shoe": shoe})
                        return
                    if msg == "RESIGN":
                        net.broadcast(f"QUIT:{names[i]}")
                        clear_save(SAVE_FILE)
                        return
                    if msg.startswith("say "):
                        net.broadcast(f"CHAT:{names[i]}: {msg[4:]}")
                    bets[i] = max(1, min(chips[i], int(msg)))
                chips[i] -= bets[i]

            hands = [[shoe.pop(), shoe.pop()] for _ in range(num_players)]
            dealer_hand = [shoe.pop(), shoe.pop()]

            for i in range(num_players):
                while hand_value(hands[i]) < 21:
                    payload = {
                        "round": round_num,
                        "chips": chips,
                        "hands": hands,
                        "dealer": dealer_hand,
                        "hide_dealer": True,
                        "turn": i
                    }
                    net.broadcast(f"TABLE:{json.dumps(payload)}")
                    render_table(round_num, names, chips, hands, dealer_hand, hide_dealer=True)
                    can_double = (len(hands[i]) == 2 and chips[i] >= bets[i])
                    if i == my_id:
                        opts = "[h] Hit  [s] Stand" + ("  [d] Double" if can_double else "")
                        act = input(f"Your action ({opts}): ").strip().lower()
                    else:
                        print(f"Waiting for {names[i]}...")
                        act = net.recv_from(i)
                        if not act:
                            net.broadcast("PAUSED")
                            save_state(SAVE_FILE, {"names": names, "chips": chips, "round_num": round_num, "shoe": shoe})
                            return
                        act = act.strip().lower()

                    if act == 'pause':
                        for k in range(num_players):
                            chips[k] += bets[k]
                        net.broadcast("PAUSED")
                        save_state(SAVE_FILE, {"names": names, "chips": chips, "round_num": round_num, "shoe": shoe})
                        return
                    if act == 'resign':
                        net.broadcast(f"QUIT:{names[i]}")
                        clear_save(SAVE_FILE)
                        return
                    if act == 'h':
                        hands[i].append(shoe.pop())
                    elif act == 'd' and can_double:
                        chips[i] -= bets[i]
                        bets[i] *= 2
                        hands[i].append(shoe.pop())
                        break
                    elif act == 's':
                        break

            while hand_value(dealer_hand) < 17:
                dealer_hand.append(shoe.pop())

            d_val = hand_value(dealer_hand)
            results = []
            for i in range(num_players):
                p_val = hand_value(hands[i])
                nat_bj = (len(hands[i]) == 2 and p_val == 21)
                if p_val > 21:
                    results.append(f"{names[i]} BUSTED (-${bets[i]})")
                elif nat_bj and not (len(dealer_hand) == 2 and d_val == 21):
                    payout = int(bets[i] * 2.5)
                    chips[i] += payout
                    results.append(f"{names[i]} BLACKJACK! (+${payout - bets[i]})")
                elif d_val > 21 or p_val > d_val:
                    chips[i] += bets[i] * 2
                    results.append(f"{names[i]} WON (+${bets[i]})")
                elif p_val == d_val:
                    chips[i] += bets[i]
                    results.append(f"{names[i]} PUSHED ($0)")
                else:
                    results.append(f"{names[i]} LOST (-${bets[i]})")

            final_payload = {
                "round": round_num,
                "chips": chips,
                "hands": hands,
                "dealer": dealer_hand,
                "hide_dealer": False,
                "results": results
            }
            net.broadcast(f"RESULT:{json.dumps(final_payload)}")
            render_table(round_num, names, chips, hands, dealer_hand, hide_dealer=False)
            for line in results:
                print(f"  * {line}")

            round_num += 1
            again = input("\nPlay another round? (y/n): ").strip().lower()
            if again != 'y':
                net.broadcast("PAUSED")
                save_state(SAVE_FILE, {"names": names, "chips": chips, "round_num": round_num, "shoe": shoe})
                return
    else:
        while True:
            msg = net.recv()
            if not msg:
                print("Disconnected from host.")
                return
            if msg == "PAUSED":
                print("Table paused and saved by host.")
                return
            if msg.startswith("QUIT:"):
                print(f"{msg[5:]} left the table. Match ended.")
                return
            if msg.startswith("CHAT:"):
                print(f"[CHAT] {msg[5:]}")
                continue
            if msg.startswith("STATE:"):
                st = json.loads(msg[6:])
                if st["turn"] == my_id:
                    my_chips = st["chips"][my_id]
                    while True:
                        raw = input(f"[Your chips: ${my_chips}] Bet (1-{my_chips}, or 'pause'/'resign'): ").strip().lower()
                        if raw == 'pause':
                            net.send("PAUSE")
                            return
                        if raw == 'resign':
                            net.send("RESIGN")
                            return
                        try:
                            b = int(raw)
                            if 1 <= b <= my_chips:
                                net.send(str(b))
                                break
                        except ValueError:
                            pass
                        print("Invalid bet.")
                else:
                    print(f"Waiting for {names[st['turn']]} to bet...")
            elif msg.startswith("TABLE:"):
                tb = json.loads(msg[6:])
                render_table(tb["round"], names, tb["chips"], tb["hands"], tb["dealer"], hide_dealer=True)
                if tb["turn"] == my_id:
                    can_double = (len(tb["hands"][my_id]) == 2 and tb["chips"][my_id] > 0)
                    opts = "[h] Hit  [s] Stand" + ("  [d] Double" if can_double else "")
                    act = input(f"Your action ({opts}): ").strip().lower()
                    net.send(act)
                else:
                    print(f"Waiting for {names[tb['turn']]}...")
            elif msg.startswith("RESULT:"):
                res = json.loads(msg[7:])
                render_table(res["round"], names, res["chips"], res["hands"], res["dealer"], hide_dealer=False)
                for line in res["results"]:
                    print(f"  * {line}")