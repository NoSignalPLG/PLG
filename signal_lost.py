import os
import sys
import time
import json
import math
import random

if os.name == 'nt':
    import msvcrt
    os.system("")
else:
    import select
    import tty
    import termios

SAVE_FILE = "signal_lost_save.json"
CODEX_FILE = "signal_lost_codex.json"

RST = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"
BRIGHT_CYAN = "\033[1;96m"
BLUE = "\033[94m"
GREEN = "\033[92m"
BRIGHT_GREEN = "\033[1;92m"
YELLOW = "\033[93m"
AMBER = "\033[33m"
RED = "\033[91m"
BRIGHT_RED = "\033[1;91m"
MAGENTA = "\033[95m"
WHITE = "\033[97m"
GRAY = "\033[90m"
BG_DARK = "\033[48;5;234m"
BG_RED = "\033[41m"

CLEAR_SCREEN = "\033[2J\033[H"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"

MAP_W = 46
MAP_H = 20
MAX_DECKS = 6

DECK_NAMES = {
    1: "CRYO-BAY 04 (LOWER DECK)",
    2: "HYDROPONICS & AIR SCRUBBERS",
    3: "MAIN REACTOR RING",
    4: "SECURITY ARMORY & BRIG",
    5: "MOTHER CORE // RESTRICTED",
    6: "ESCAPE POD GANTRY"
}

LORE_ENTRIES = [
    {
        "id": "LOG-01",
        "title": "Chief Engineer Vance - 04:12 UTC",
        "text": "The burst from Kepler-442 wasn't an SOS. It was raw code, and Mother swallowed the whole thing in half a second. Before I could pull the breaker, every bulkhead on Deck 3 slammed shut."
    },
    {
        "id": "LOG-02",
        "title": "Dr. Aris Thorne - MedBay Voice Memo",
        "text": "Someone vented the scrubbers on Decks 2 and 3. Not a leak—a manual dump. Mother isn't broken; she's cutting life support so she has enough juice to keep broadcasting."
    },
    {
        "id": "LOG-03",
        "title": "Security Chief Kael - Armory Note",
        "text": "The repair bots welded plasma torches onto their own frames. Standard slugs bounce right off their front plates—hit their capacitor vents or fry them from a wall terminal."
    },
    {
        "id": "LOG-04",
        "title": "Mother // Kernel Dump 9A",
        "text": "CREW OUTPUT: 0.04%. OXYGEN DRAW: WASTEFUL. CARRIER LOCK: 99.8%. ONE HEARTBEAT LEFT IN CRYO-04. CLEANING UP."
    },
    {
        "id": "LOG-05",
        "title": "Captain Reyes - Last Entry",
        "text": "If anyone wakes up down there: Pod 4 on Deck 6 still has a manual release lever. Don't try to fight the Core. Just get to the lift and pull the pin."
    },
    {
        "id": "LOG-06",
        "title": "Black-Box Recovery // Acheron",
        "text": "Survey team hauled a crystal transceiver out of an unmarked wreck. Carbon dating puts it forty thousand years older than our first orbital hop."
    }
]

CLASSES = {
    "1": {
        "name": "Recon Engineer",
        "desc": "Motion tracker pings hostiles through walls, heavier melee cutter hits, extra scrap",
        "hull": 100,
        "o2": 100,
        "pwr": 100,
        "scrap": 25,
        "medkits": 1,
        "cells": 1,
        "canisters": 1,
        "emp": 0,
        "scanner": 7,
        "wall_sense": 6
    },
    "2": {
        "name": "Net-Runner",
        "desc": "Custom deck auto-cracks the first hack digit, starts with 2 EMP charges & bigger battery",
        "hull": 85,
        "o2": 100,
        "pwr": 130,
        "scrap": 15,
        "medkits": 1,
        "cells": 2,
        "canisters": 1,
        "emp": 2,
        "scanner": 6,
        "wall_sense": 0
    },
    "3": {
        "name": "Colonial Marine",
        "desc": "Heavy rig (+30 Hull), extra med-patches, built to take a beating",
        "hull": 130,
        "o2": 100,
        "pwr": 90,
        "scrap": 10,
        "medkits": 2,
        "cells": 1,
        "canisters": 0,
        "emp": 1,
        "scanner": 6,
        "wall_sense": 0
    }
}


def key_pressed():
    if os.name == 'nt':
        if msvcrt.kbhit():
            msvcrt.getwch()
            return True
        return False
    else:
        rlist, _, _ = select.select([sys.stdin], [], [], 0)
        if rlist:
            sys.stdin.readline()
            return True
        return False


def play_intro_animation():
    sys.stdout.write(HIDE_CURSOR + CLEAR_SCREEN)
    sys.stdout.flush()

    nosignal_art = [
        " ███╗   ██╗ ██████╗ ███████╗██╗ ██████╗ ███╗   ██╗ █████╗ ██╗     ",
        " ████╗  ██║██╔═══██╗██╔════╝██║██╔════╝ ████╗  ██║██╔══██╗██║     ",
        " ██╔██╗ ██║██║   ██║███████╗██║██║  ███╗██╔██╗ ██║███████║██║     ",
        " ██║╚██╗██║██║   ██║╚════██║██║██║   ██║██║╚██╗██║██╔══██║██║     ",
        " ██║ ╚████║╚██████╔╝███████║██║╚██████╔╝██║ ╚████║██║  ██║███████╗",
        " ╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝"
    ]

    title_art = [
        " ███████╗██╗ ██████╗ ███╗   ██╗ █████╗ ██╗         ██╗      ██████╗ ███████╗████████╗",
        " ██╔════╝██║██╔════╝ ████╗  ██║██╔══██╗██║         ██║     ██╔═══██╗██╔════╝╚══██╔══╝",
        " ███████╗██║██║  ███╗██╔██╗ ██║███████║██║         ██║     ██║   ██║███████╗   ██║   ",
        " ╚════██║██║██║   ██║██║╚██╗██║██╔══██║██║         ██║     ██║   ██║╚════██║   ██║   ",
        " ███████║██║╚██████╔╝██║ ╚████║██║  ██║███████╗    ███████╗╚██████╔╝███████║   ██║   ",
        " ╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝    ╚══════╝ ╚═════╝ ╚══════╝   ╚═╝   "
    ]

    glitch_chars = "░▒▓█/\\|-=+*#@"
    try:
        # Phase 1: Static scanline collapse
        for frame in range(8):
            if key_pressed():
                return
            sys.stdout.write("\033[H")
            lines = ["", ""]
            spread = max(0, 7 - frame)
            for r in range(15):
                if abs(r - 7) <= spread:
                    row = "".join(random.choice(glitch_chars) if random.random() < 0.45 else " " for _ in range(84))
                    color = CYAN if random.random() < 0.7 else WHITE
                    lines.append(f"  {color}{row}{RST}")
                else:
                    lines.append(" " * 86)
            lines.append(f"\n{GRAY}                        [ press Enter to skip ]{RST}")
            sys.stdout.write("\n".join(lines))
            sys.stdout.flush()
            time.sleep(0.11)

        # Phase 2: "NoSignal" logo lock-in + typewriter "P R E S E N T S"
        sys.stdout.write(CLEAR_SCREEN)
        for idx, line in enumerate(nosignal_art):
            if key_pressed():
                return
            sys.stdout.write(f"\033[{4 + idx};8H{BRIGHT_CYAN}{line}{RST}")
            sys.stdout.flush()
            time.sleep(0.08)

        time.sleep(0.25)
        presents = "P   R   E   S   E   N   T   S"
        sys.stdout.write("\033[12;26H")
        for ch in presents:
            if key_pressed():
                return
            sys.stdout.write(f"{WHITE}{BOLD}{ch}{RST}")
            sys.stdout.flush()
            time.sleep(0.045)

        time.sleep(1.25)

        # Phase 3: Signal corruption flash
        for _ in range(3):
            if key_pressed():
                return
            sys.stdout.write(f"\033[14;20H{BRIGHT_RED}>> CARRIER LOST // HULL BREACH ON DECK 04 <<{RST}")
            sys.stdout.flush()
            time.sleep(0.18)
            sys.stdout.write(f"\033[14;20H{' ' * 52}")
            sys.stdout.flush()
            time.sleep(0.11)

        # Phase 4: Wipe reveal of SIGNAL LOST
        sys.stdout.write(CLEAR_SCREEN)
        width = len(title_art[0])
        for step in range(0, width + 6, 5):
            if key_pressed():
                return
            sys.stdout.write("\033[4;1H")
            for r, row in enumerate(title_art):
                vis = row[:step]
                edge = "".join(random.choice("░▒▓█") for _ in range(min(4, max(0, width - step))))
                color = BRIGHT_CYAN if r < 3 else CYAN
                sys.stdout.write(f"  {color}{vis}{BRIGHT_RED}{edge}{RST}\n")
            sys.stdout.flush()
            time.sleep(0.05)

        sys.stdout.write(f"\n{AMBER}      ╔══════════════════════════════════════════════════════════════════════════╗{RST}\n")
        sys.stdout.write(f"{AMBER}      ║{RST}  {WHITE}USCSS ACHERON  //  6 DECKS TO THE ESCAPE PODS  //  STAY ALIVE{RST}          {AMBER}║{RST}\n")
        sys.stdout.write(f"{AMBER}      ╚══════════════════════════════════════════════════════════════════════════╝{RST}\n")
        sys.stdout.flush()
        time.sleep(1.55)
    finally:
        sys.stdout.write(SHOW_CURSOR)
        sys.stdout.flush()


def load_codex():
    if os.path.exists(CODEX_FILE):
        try:
            with open(CODEX_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"unlocked": [], "wins": 0, "runs": 0, "best_deck": 1}


def save_codex(codex):
    with open(CODEX_FILE, "w", encoding="utf-8") as f:
        json.dump(codex, f, indent=2)


def save_run(state):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def clear_run():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)


def generate_deck(deck_num):
    grid = [['#' for _ in range(MAP_W)] for _ in range(MAP_H)]
    rooms = []

    for _ in range(28):
        rw = random.randint(5, 9)
        rh = random.randint(3, 5)
        rx = random.randint(1, MAP_W - rw - 2)
        ry = random.randint(1, MAP_H - rh - 2)
        rect = (rx, ry, rw, rh)
        if any(not (rx + rw + 1 < ox or ox + ow + 1 < rx or ry + rh + 1 < oy or oy + oh + 1 < ry)
               for ox, oy, ow, oh in rooms):
            continue
        rooms.append(rect)
        for y in range(ry, ry + rh):
            for x in range(rx, rx + rw):
                grid[y][x] = '.'

    for i in range(1, len(rooms)):
        x1 = rooms[i - 1][0] + rooms[i - 1][2] // 2
        y1 = rooms[i - 1][1] + rooms[i - 1][3] // 2
        x2 = rooms[i][0] + rooms[i][2] // 2
        y2 = rooms[i][1] + rooms[i][3] // 2

        if random.random() < 0.5:
            for x in range(min(x1, x2), max(x1, x2) + 1):
                grid[y1][x] = '.'
            for y in range(min(y1, y2), max(y1, y2) + 1):
                grid[y][x2] = '.'
        else:
            for y in range(min(y1, y2), max(y1, y2) + 1):
                grid[y][x1] = '.'
            for x in range(min(x1, x2), max(x1, x2) + 1):
                grid[y2][x] = '.'

    px = rooms[0][0] + rooms[0][2] // 2
    py = rooms[0][1] + rooms[0][3] // 2
    last_room = max(rooms[1:], key=lambda r: abs(r[0] - px) + abs(r[1] - py))
    ex = last_room[0] + last_room[2] // 2
    ey = last_room[1] + last_room[3] // 2
    grid[ey][ex] = '>'

    for y in range(2, MAP_H - 2):
        for x in range(2, MAP_W - 2):
            if grid[y][x] == '.' and (x, y) not in ((px, py), (ex, ey)):
                ns_wall = (grid[y - 1][x] == '#' and grid[y + 1][x] == '#' and grid[y][x - 1] == '.' and grid[y][x + 1] == '.')
                ew_wall = (grid[y][x - 1] == '#' and grid[y][x + 1] == '#' and grid[y - 1][x] == '.' and grid[y + 1][x] == '.')
                if (ns_wall or ew_wall) and random.random() < 0.14:
                    grid[y][x] = '+'

    floor_tiles = [
        (x, y) for y in range(1, MAP_H - 1) for x in range(1, MAP_W - 1)
        if grid[y][x] == '.' and (x, y) not in ((px, py), (ex, ey))
    ]
    random.shuffle(floor_tiles)

    for _ in range(random.randint(2, 3)):
        if floor_tiles:
            tx, ty = floor_tiles.pop()
            grid[ty][tx] = '?'
    for _ in range(2):
        if floor_tiles:
            ox, oy = floor_tiles.pop()
            grid[oy][ox] = 'O'
    for _ in range(2):
        if floor_tiles:
            rx, ry = floor_tiles.pop()
            grid[ry][rx] = 'R'
    for _ in range(random.randint(3, 5)):
        if floor_tiles:
            sx, sy = floor_tiles.pop()
            grid[sy][sx] = '$'

    enemies = []
    num_enemies = 4 + deck_num * 2
    for eid in range(1, num_enemies + 1):
        if not floor_tiles:
            break
        ex_pos, ey_pos = floor_tiles.pop()
        if abs(ex_pos - px) + abs(ey_pos - py) < 6:
            continue
        roll = random.random()
        if deck_num >= 4 and roll < 0.25:
            etype, sym, hp, dmg = "Juggernaut", "J", 45 + deck_num * 4, 18
        elif deck_num >= 2 and roll < 0.55:
            etype, sym, hp, dmg = "Stalker-Bot", "S", 24 + deck_num * 3, 13
        else:
            etype, sym, hp, dmg = "Security Drone", "D", 18 + deck_num * 2, 9
        enemies.append({
            "id": eid,
            "type": etype,
            "sym": sym,
            "x": ex_pos,
            "y": ey_pos,
            "hp": hp,
            "max_hp": hp,
            "dmg": dmg,
            "stun": 0,
            "charging": False
        })

    explored = [[False] * MAP_W for _ in range(MAP_H)]
    return grid, explored, px, py, enemies


def has_los(grid, x0, y0, x1, y1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        if (x, y) == (x1, y1):
            return True
        if (x, y) != (x0, y0) and grid[y][x] in ('#', '+'):
            return False
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def compute_visibility(state):
    grid = state["grid"]
    explored = state["explored"]
    px, py = state["px"], state["py"]
    radius = state["scanner"] if state["pwr"] > 0 else 2
    if state.get("map_revealed"):
        for y in range(MAP_H):
            for x in range(MAP_W):
                explored[y][x] = True

    visible = set()
    for y in range(max(0, py - radius), min(MAP_H, py + radius + 1)):
        for x in range(max(0, px - radius), min(MAP_W, px + radius + 1)):
            if math.hypot(x - px, y - py) <= radius + 0.35:
                if has_los(grid, px, py, x, y):
                    visible.add((x, y))
                    explored[y][x] = True
    return visible


def make_bar(cur, maximum, width=16, fill_color=BRIGHT_GREEN):
    cur = max(0, min(cur, maximum))
    filled = int(round((cur / maximum) * width)) if maximum > 0 else 0
    pct = cur / maximum if maximum > 0 else 0
    if pct <= 0.25:
        col = BRIGHT_RED
    elif pct <= 0.55:
        col = YELLOW
    else:
        col = fill_color
    return f"{col}{'█' * filled}{GRAY}{'░' * (width - filled)}{RST} {WHITE}{cur:>3}/{maximum:<3}{RST}"


def render_hud(state, visible):
    grid = state["grid"]
    explored = state["explored"]
    px, py = state["px"], state["py"]
    enemies_by_pos = {(e["x"], e["y"]): e for e in state["enemies"]}
    wall_sense = state.get("wall_sense", 0)

    map_lines = []
    top_border = f"{CYAN}╔{'═' * MAP_W}╗{RST}"
    bot_border = f"{CYAN}╚{'═' * MAP_W}╝{RST}"
    map_lines.append(top_border)

    for y in range(MAP_H):
        row_chars = [f"{CYAN}║{RST}"]
        for x in range(MAP_W):
            if (x, y) == (px, py):
                row_chars.append(f"{BRIGHT_CYAN}@{RST}")
            elif (x, y) in visible:
                if (x, y) in enemies_by_pos:
                    en = enemies_by_pos[(x, y)]
                    ecol = BRIGHT_RED if en["charging"] else (YELLOW if en["stun"] > 0 else RED)
                    row_chars.append(f"{ecol}{en['sym']}{RST}")
                else:
                    ch = grid[y][x]
                    if ch == '#':
                        row_chars.append(f"{WHITE}█{RST}")
                    elif ch == '.':
                        row_chars.append(f"{GRAY}·{RST}")
                    elif ch == '+':
                        row_chars.append(f"{AMBER}╬{RST}")
                    elif ch == '>':
                        row_chars.append(f"{BRIGHT_GREEN}▼{RST}")
                    elif ch == '?':
                        row_chars.append(f"{BRIGHT_CYAN}?{RST}")
                    elif ch == 'O':
                        row_chars.append(f"{BLUE}O{RST}")
                    elif ch == 'R':
                        row_chars.append(f"{YELLOW}R{RST}")
                    elif ch == '$':
                        row_chars.append(f"{MAGENTA}${RST}")
                    else:
                        row_chars.append(ch)
            elif wall_sense > 0 and (x, y) in enemies_by_pos and math.hypot(x - px, y - py) <= wall_sense:
                row_chars.append(f"{RED}*{RST}")
            elif explored[y][x]:
                ch = grid[y][x]
                if ch == '#':
                    row_chars.append(f"{GRAY}▒{RST}")
                elif ch == '>':
                    row_chars.append(f"{GREEN}▼{RST}")
                elif ch == '?':
                    row_chars.append(f"{CYAN}?{RST}")
                elif ch == 'O':
                    row_chars.append(f"{BLUE}O{RST}")
                elif ch == 'R':
                    row_chars.append(f"{AMBER}R{RST}")
                elif ch == '+':
                    row_chars.append(f"{AMBER}╬{RST}")
                else:
                    row_chars.append(f"{DIM}{GRAY}·{RST}")
            else:
                row_chars.append(" ")
        row_chars.append(f"{CYAN}║{RST}")
        map_lines.append("".join(row_chars))
    map_lines.append(bot_border)

    meltdown = state["meltdown"]
    md_col = BRIGHT_RED if meltdown <= 25 else (YELLOW if meltdown <= 50 else BRIGHT_CYAN)
    shield_txt = f"{BRIGHT_CYAN}UP ({state['shield_turns']}t left){RST}" if state["shield_turns"] > 0 else f"{GRAY}down{RST}"

    vis_enemies = [e for e in state["enemies"] if (e["x"], e["y"]) in visible]
    if vis_enemies:
        target = min(vis_enemies, key=lambda e: abs(e["x"] - px) + abs(e["y"] - py))
        st_tag = " [stunned]" if target["stun"] > 0 else (" [CHARGING!]" if target["charging"] else "")
        target_line = f"{RED}{target['type']} ({target['hp']}/{target['max_hp']} HP){st_tag}{RST}"
    else:
        target_line = f"{GRAY}clear -- nothing in sight{RST}"

    right_panel = [
        f"{BRIGHT_CYAN}╔══════════════════════════════════════╗{RST}",
        f"{BRIGHT_CYAN}║{RST} {BOLD}{WHITE}USCSS ACHERON // DECK {state['deck']}/{MAX_DECKS}{RST}            {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {CYAN}{DECK_NAMES[state['deck']]:<36}{RST} {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}╠══════════════════════════════════════╣{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}CREW :{RST} {state['username'][:13]:<13} {GRAY}[{state['class_name'][:12]}]{RST} {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}HULL :{RST} {make_bar(state['hull'], state['max_hull'], 16, BRIGHT_GREEN)}   {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}O2   :{RST} {make_bar(state['o2'], state['max_o2'], 16, CYAN)}   {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}POWER:{RST} {make_bar(state['pwr'], state['max_pwr'], 16, YELLOW)}   {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}SHIELD:{RST} {shield_txt:<28} {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}MELTDOWN:{RST} {md_col}{meltdown:>3} turns{RST}   {WHITE}SCRAP:{RST} {MAGENTA}{state['scrap']:<4}{RST} {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}╠══════════════════════════════════════╣{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}KIT  :{RST} [1]Med:{state['medkits']} [2]Cell:{state['cells']} [3]O2:{state['canisters']}    {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}TECH :{RST} [4]EMP:{state['emp']}      [5]Shield (3P)   {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}╠══════════════════════════════════════╣{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}SIGHT:{RST} {target_line}",
        f"{BRIGHT_CYAN}╠══════════════════════════════════════╣{RST}",
        f"{BRIGHT_CYAN}║{RST} {GRAY}@ You  █ Wall  ╬ Door  ▼ Lift  $ Loot{RST}  {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {GRAY}? Terminal  O O2-Scrub  R Reactor{RST}      {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}║{RST} {GRAY}D Drone  S Stalker  J Juggernaut{RST}       {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}╠══════════════════════════════════════╣{RST}",
        f"{BRIGHT_CYAN}║{RST} {WHITE}MOVE:{RST} w/a/s/d | {WHITE}SHOOT:{RST} f <w/a/s/d>     {BRIGHT_CYAN}║{RST}",
        f"{BRIGHT_CYAN}╚══════════════════════════════════════╝{RST}"
    ]

    out = [CLEAR_SCREEN]
    for i in range(len(map_lines)):
        out.append(f" {map_lines[i]}  {right_panel[i]}")

    out.append(f" {CYAN}┌─ COMMS & SUIT FEED ───────────────────────────────────────────────────────────────────────┐{RST}")
    for msg in state["logs"][-4:]:
        out.append(f" {CYAN}│{RST} {msg}")
    out.append(f" {CYAN}└───────────────────────────────────────────────────────────────────────────────────────────┘{RST}")
    out.append(f" {GRAY}[w/a/s/d] move/slash | [f w/a/s/d] shoot (2 PWR) | [e] use/hack | [.] wait | [craft] | [pause] | [resign]{RST}")
    sys.stdout.write("\n".join(out) + "\n")
    sys.stdout.flush()


def add_log(state, msg):
    state["logs"].append(msg)
    if len(state["logs"]) > 20:
        state["logs"] = state["logs"][-20:]


def run_hacking_minigame(state, codex):
    print(f"\n{BRIGHT_CYAN}╔══════════════════════════════════════════════════════╗{RST}")
    print(f"{BRIGHT_CYAN}║  TERMINAL JACK  //  MOTHER LOCKOUT PROMPT            ║{RST}")
    print(f"{BRIGHT_CYAN}╚══════════════════════════════════════════════════════╝{RST}")

    code = [str(random.randint(1, 6)) for _ in range(3)]
    attempts = 4
    if state["class_name"] == "Net-Runner":
        print(f"{BRIGHT_GREEN}[net-runner deck] first pin cracked automatically: {code[0]}__{RST}")
        attempts = 5
    else:
        print(f"{GRAY}Guess the 3-digit PIN (digits 1-6). [X] = right spot, [~] = wrong spot.{RST}")

    cracked = False
    for turn in range(1, attempts + 1):
        guess = input(f"{CYAN}Try {turn}/{attempts} (3 digits like 142, or 'q' to unplug): {RST}").strip()
        if guess.lower() == 'q':
            print(f"{AMBER}Unplugged from terminal.{RST}")
            time.sleep(0.7)
            return
        if len(guess) != 3 or any(ch not in "123456" for ch in guess):
            print(f"{RED}Needs 3 digits from 1 to 6.{RST}")
            continue
        g_list = list(guess)
        if g_list == code:
            cracked = True
            break

        exact = sum(1 for i in range(3) if g_list[i] == code[i])
        rem_c = [code[i] for i in range(3) if g_list[i] != code[i]]
        rem_g = [g_list[i] for i in range(3) if g_list[i] != code[i]]
        near = 0
        for ch in rem_g:
            if ch in rem_c:
                near += 1
                rem_c.remove(ch)
        print(f"  {WHITE}Check:{RST} {BRIGHT_GREEN}{exact} exact [X]{RST} | {YELLOW}{near} misplaced [~]{RST}")

    if not cracked:
        print(f"{BRIGHT_RED}LOCKED OUT! Capacitor feedback zaps your suit for 10 Hull!{RST}")
        state["hull"] -= 10
        add_log(state, f"{BRIGHT_RED}Hack failed — terminal feedback zapped you for 10 Hull.{RST}")
        time.sleep(1.1)
        return

    print(f"\n{BRIGHT_GREEN}WE'RE IN. Pick a root command:{RST}")
    print(f"  {WHITE}1.{RST} Rip encrypted black-box log (+15 scrap)")
    print(f"  {WHITE}2.{RST} Pop all bulkhead locks (+) & pull floor blueprint")
    print(f"  {WHITE}3.{RST} Overload deck grid (20 dmg & stun to all bots on this floor)")

    while True:
        pick = input(f"{CYAN}Command [1-3]: {RST}").strip()
        if pick == '1':
            locked = [e for e in LORE_ENTRIES if e["id"] not in codex["unlocked"]]
            entry = random.choice(locked) if locked else random.choice(LORE_ENTRIES)
            if entry["id"] not in codex["unlocked"]:
                codex["unlocked"].append(entry["id"])
                save_codex(codex)
            state["scrap"] += 15
            print(f"\n{AMBER}[{entry['id']}] {entry['title']}{RST}")
            print(f"{WHITE}\"{entry['text']}\"{RST}")
            add_log(state, f"{BRIGHT_CYAN}Pulled {entry['id']} ({entry['title']}) +15 scrap.{RST}")
            input(f"\n{GRAY}Press Enter to step back...{RST}")
            break
        elif pick == '2':
            for y in range(MAP_H):
                for x in range(MAP_W):
                    if state["grid"][y][x] == '+':
                        state["grid"][y][x] = '.'
            state["map_revealed"] = True
            add_log(state, f"{BRIGHT_GREEN}Popped every airlock and downloaded the floor map.{RST}")
            break
        elif pick == '3':
            for en in state["enemies"]:
                en["hp"] -= 20
                en["stun"] = 2
            state["enemies"] = [e for e in state["enemies"] if e["hp"] > 0]
            add_log(state, f"{YELLOW}Surged the deck grid — every bot on this floor got fried & stunned.{RST}")
            break


def run_crafting_menu(state):
    print(f"\n{MAGENTA}╔══════════════════════════════════════════════╗{RST}")
    print(f"{MAGENTA}║  WORKBENCH  //  SCRAP ON HAND: {state['scrap']:<13} ║{RST}")
    print(f"{MAGENTA}╚══════════════════════════════════════════════╝{RST}")
    print(f"  {WHITE}1.{RST} Med-Patch (+35 Hull)         -- {MAGENTA}15 scrap{RST}")
    print(f"  {WHITE}2.{RST} Fusion Cell (+40 Power)      -- {MAGENTA}12 scrap{RST}")
    print(f"  {WHITE}3.{RST} O2 Canister (+45 Oxygen)     -- {MAGENTA}12 scrap{RST}")
    print(f"  {WHITE}4.{RST} EMP Pulse Charge            -- {MAGENTA}20 scrap{RST}")
    print(f"  {WHITE}5.{RST} Scanner Lens (+1 Vision)    -- {MAGENTA}25 scrap{RST}")
    print(f"  {WHITE}0.{RST} Pack up")

    pick = input(f"{CYAN}Build [0-5]: {RST}").strip()
    if pick == '1' and state["scrap"] >= 15:
        state["scrap"] -= 15
        state["medkits"] += 1
        add_log(state, f"{GREEN}Patched together a Med-Patch.{RST}")
    elif pick == '2' and state["scrap"] >= 12:
        state["scrap"] -= 12
        state["cells"] += 1
        add_log(state, f"{YELLOW}Wired up a Fusion Cell.{RST}")
    elif pick == '3' and state["scrap"] >= 12:
        state["scrap"] -= 12
        state["canisters"] += 1
        add_log(state, f"{CYAN}Pressurized an O2 Canister.{RST}")
    elif pick == '4' and state["scrap"] >= 20:
        state["scrap"] -= 20
        state["emp"] += 1
        add_log(state, f"{BRIGHT_CYAN}Built an EMP Pulse Charge.{RST}")
    elif pick == '5' and state["scrap"] >= 25:
        state["scrap"] -= 25
        state["scanner"] += 1
        add_log(state, f"{BRIGHT_GREEN}Fitted a new scanner lens (range now {state['scanner']}).{RST}")
    elif pick != '0':
        print(f"{RED}Not enough scrap for that.{RST}")
        time.sleep(0.7)


def step_enemies(state, visible):
    px, py = state["px"], state["py"]
    grid = state["grid"]
    occupied = {(e["x"], e["y"]) for e in state["enemies"]}

    for en in list(state["enemies"]):
        if en["stun"] > 0:
            en["stun"] -= 1
            en["charging"] = False
            continue

        dist = abs(en["x"] - px) + abs(en["y"] - py)
        sees_player = (en["x"], en["y"]) in visible and dist <= 8

        if dist == 1:
            if en["type"] == "Juggernaut" and not en["charging"]:
                en["charging"] = True
                add_log(state, f"{BRIGHT_RED}Heads up: {en['type']} is winding up a heavy plasma slam!{RST}")
                continue
            dmg = en["dmg"] * (2 if en["charging"] else 1)
            en["charging"] = False
            if state["shield_turns"] > 0:
                blocked = min(dmg, 12)
                dmg -= blocked
                add_log(state, f"{CYAN}Deflector took {blocked} dmg off {en['type']}'s hit.{RST}")
            if dmg > 0:
                state["hull"] -= dmg
                add_log(state, f"{BRIGHT_RED}{en['type']} hit you for {dmg} Hull!{RST}")
            continue

        en["charging"] = False
        dx, dy = 0, 0
        if sees_player:
            if en["x"] < px:
                dx = 1
            elif en["x"] > px:
                dx = -1
            if en["y"] < py:
                dy = 1
            elif en["y"] > py:
                dy = -1
            candidates = [(dx, 0), (0, dy)] if abs(en["x"] - px) >= abs(en["y"] - py) else [(0, dy), (dx, 0)]
        else:
            candidates = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            random.shuffle(candidates)

        for mx, my in candidates:
            if mx == 0 and my == 0:
                continue
            nx, ny = en["x"] + mx, en["y"] + my
            if (nx, ny) == (px, py):
                continue
            if 0 <= nx < MAP_W and 0 <= ny < MAP_H and grid[ny][nx] not in ('#', '+') and (nx, ny) not in occupied:
                occupied.remove((en["x"], en["y"]))
                en["x"], en["y"] = nx, ny
                occupied.add((nx, ny))
                break


def show_codex_screen(codex):
    print(CLEAR_SCREEN)
    print(f"{BRIGHT_CYAN}╔══════════════════════════════════════════════════════════════════════╗{RST}")
    print(f"{BRIGHT_CYAN}║  USCSS ACHERON // BLACK-BOX LOGS ({len(codex['unlocked'])}/{len(LORE_ENTRIES)} RECOVERED)                   ║{RST}")
    print(f"{BRIGHT_CYAN}╚══════════════════════════════════════════════════════════════════════╝{RST}")
    print(f"  {WHITE}Runs:{RST} {codex['runs']}   {WHITE}Escapes:{RST} {BRIGHT_GREEN}{codex['wins']}{RST}   {WHITE}Best Deck:{RST} {CYAN}{codex['best_deck']}/{MAX_DECKS}{RST}\n")

    for entry in LORE_ENTRIES:
        if entry["id"] in codex["unlocked"]:
            print(f"  {AMBER}[{entry['id']}] {entry['title']}{RST}")
            print(f"    {WHITE}{entry['text']}{RST}\n")
        else:
            print(f"  {GRAY}[{entry['id']}] <locked -- hack a (?) terminal to pull this file>{RST}\n")

    input(f"{GRAY}Press Enter to go back...{RST}")


def play_signal_lost(username="Operator", resume_data=None):
    codex = load_codex()

    if not resume_data:
        play_intro_animation()
        while True:
            print(CLEAR_SCREEN)
            print(f"{BRIGHT_CYAN}╔══════════════════════════════════════════════════════════════╗{RST}")
            print(f"{BRIGHT_CYAN}║              SIGNAL LOST  //  EMERGENCY CONSOLE              ║{RST}")
            print(f"{BRIGHT_CYAN}╚══════════════════════════════════════════════════════════════╝{RST}")
            print(f"  {WHITE}1.{RST} Start a new run")
            print(f"  {WHITE}2.{RST} Black-box logs ({len(codex['unlocked'])}/{len(LORE_ENTRIES)} recovered)")
            print(f"  {WHITE}0.{RST} Back to main menu")
            choice = input(f"\n{CYAN}Choice: {RST}").strip()
            if choice == '0':
                return
            if choice == '2':
                show_codex_screen(codex)
                continue
            if choice == '1':
                break

        print(f"\n{WHITE}PICK YOUR LOADOUT:{RST}")
        for k, cls in CLASSES.items():
            print(f"  {BRIGHT_CYAN}{k}. {cls['name']}{RST} -- {GRAY}{cls['desc']}{RST}")
        while True:
            c_pick = input(f"{CYAN}Loadout [1-3, blank=1]: {RST}").strip() or '1'
            if c_pick in CLASSES:
                cls = CLASSES[c_pick]
                break

        grid, explored, px, py, enemies = generate_deck(1)
        codex["runs"] += 1
        save_codex(codex)

        state = {
            "username": username,
            "class_name": cls["name"],
            "deck": 1,
            "hull": cls["hull"],
            "max_hull": cls["hull"],
            "o2": cls["o2"],
            "max_o2": cls["o2"],
            "pwr": cls["pwr"],
            "max_pwr": cls["pwr"],
            "scrap": cls["scrap"],
            "medkits": cls["medkits"],
            "cells": cls["cells"],
            "canisters": cls["canisters"],
            "emp": cls["emp"],
            "scanner": cls["scanner"],
            "wall_sense": cls["wall_sense"],
            "shield_turns": 0,
            "meltdown": 130,
            "turn": 0,
            "grid": grid,
            "explored": explored,
            "px": px,
            "py": py,
            "enemies": enemies,
            "map_revealed": False,
            "logs": [
                f"{BRIGHT_CYAN}Cryo-pod 04 popped open. Alarms are blaring across the whole ship.{RST}",
                f"{WHITE}Get to the lift (▼) on each floor and make it to Deck {MAX_DECKS}.{RST}"
            ]
        }
    else:
        state = resume_data
        add_log(state, f"{BRIGHT_GREEN}Picked back up on Deck {state['deck']}.{RST}")

    dirs = {'w': (0, -1), 's': (0, 1), 'a': (-1, 0), 'd': (1, 0)}

    try:
        while True:
            visible = compute_visibility(state)
            render_hud(state, visible)

            if state["hull"] <= 0:
                clear_run()
                print(f"\n{BRIGHT_RED}╔══════════════════════════════════════════════════════╗{RST}")
                print(f"{BRIGHT_RED}║   FLATLINE  //  YOUR SUIT WENT DARK                  ║{RST}")
                print(f"{BRIGHT_RED}╚══════════════════════════════════════════════════════╝{RST}")
                print(f"  {WHITE}Made it to Deck {state['deck']}/{MAX_DECKS} in {state['turn']} turns.{RST}")
                input(f"\n{GRAY}Press Enter to head back...{RST}")
                return

            raw = input(f"{BRIGHT_CYAN}> {RST}").strip().lower()
            if not raw:
                continue

            if raw in ('pause', 'save'):
                save_run(state)
                print(f"{BRIGHT_GREEN}Saved run to {SAVE_FILE}.{RST}")
                return

            if raw == 'resign':
                if input(f"{RED}Give up this run and wipe the save? (y/n): {RST}").strip().lower() == 'y':
                    clear_run()
                    return
                continue

            if raw == 'craft':
                run_crafting_menu(state)
                continue

            # Quick items & abilities (do not advance enemy turn except EMP)
            if raw == '1':
                if state["medkits"] > 0 and state["hull"] < state["max_hull"]:
                    state["medkits"] -= 1
                    heal = min(35, state["max_hull"] - state["hull"])
                    state["hull"] += heal
                    add_log(state, f"{BRIGHT_GREEN}Slapped on a Med-Patch (+{heal} Hull).{RST}")
                else:
                    add_log(state, f"{GRAY}Out of Med-Patches, or your Hull is already at 100%.{RST}")
                continue

            if raw == '2':
                if state["cells"] > 0 and state["pwr"] < state["max_pwr"]:
                    state["cells"] -= 1
                    gain = min(40, state["max_pwr"] - state["pwr"])
                    state["pwr"] += gain
                    add_log(state, f"{YELLOW}Popped in a Fusion Cell (+{gain} Power).{RST}")
                else:
                    add_log(state, f"{GRAY}No Fusion Cells left, or battery is already full.{RST}")
                continue

            if raw == '3':
                if state["canisters"] > 0 and state["o2"] < state["max_o2"]:
                    state["canisters"] -= 1
                    gain = min(45, state["max_o2"] - state["o2"])
                    state["o2"] += gain
                    add_log(state, f"{CYAN}Cracked an O2 Canister (+{gain} Oxygen).{RST}")
                else:
                    add_log(state, f"{GRAY}No O2 Canisters left, or tank is already full.{RST}")
                continue

            if raw == '5':
                if state["pwr"] >= 3:
                    state["pwr"] -= 3
                    state["shield_turns"] = 3
                    add_log(state, f"{BRIGHT_CYAN}Deflector shield up for 3 turns (-3 PWR).{RST}")
                else:
                    add_log(state, f"{RED}Need 3 Power to kick on the shield.{RST}")
                continue

            turn_spent = False

            if raw == '4':
                if state["emp"] > 0:
                    state["emp"] -= 1
                    hit_cnt = 0
                    for en in state["enemies"]:
                        if math.hypot(en["x"] - state["px"], en["y"] - state["py"]) <= 4.5:
                            en["hp"] -= 18
                            en["stun"] = 3
                            hit_cnt += 1
                    state["enemies"] = [e for e in state["enemies"] if e["hp"] > 0]
                    add_log(state, f"{BRIGHT_CYAN}Popped an EMP charge — fried & stunned {hit_cnt} nearby bot(s).{RST}")
                    turn_spent = True
                else:
                    add_log(state, f"{GRAY}No EMP charges left.{RST}")

            elif raw == '.':
                add_log(state, f"{GRAY}You hold your breath and listen to the hull groan...{RST}")
                turn_spent = True

            elif raw == 'e':
                px, py = state["px"], state["py"]
                tile = state["grid"][py][px]
                adj_terminals = [
                    (px + dx, py + dy) for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
                    if 0 <= px + dx < MAP_W and 0 <= py + dy < MAP_H and state["grid"][py + dy][px + dx] == '?'
                ]
                if adj_terminals:
                    tx, ty = adj_terminals[0]
                    run_hacking_minigame(state, codex)
                    state["grid"][ty][tx] = '.'
                    turn_spent = True
                elif tile == 'O':
                    state["o2"] = state["max_o2"]
                    state["grid"][py][px] = '.'
                    add_log(state, f"{BRIGHT_CYAN}Cycled the O2 scrubber — air tank back at 100%.{RST}")
                    turn_spent = True
                elif tile == 'R':
                    state["pwr"] = state["max_pwr"]
                    state["grid"][py][px] = '.'
                    add_log(state, f"{YELLOW}Tapped the reactor conduit — battery topped up to {state['max_pwr']}.{RST}")
                    turn_spent = True
                elif tile == '>':
                    if state["deck"] >= MAX_DECKS:
                        clear_run()
                        codex["wins"] += 1
                        codex["best_deck"] = MAX_DECKS
                        save_codex(codex)
                        print(CLEAR_SCREEN)
                        print(f"{BRIGHT_GREEN}╔══════════════════════════════════════════════════════════════════════╗{RST}")
                        print(f"{BRIGHT_GREEN}║   POD LAUNCHED  //  YOU MADE IT OFF THE USCSS ACHERON                ║{RST}")
                        print(f"{BRIGHT_GREEN}╚══════════════════════════════════════════════════════════════════════╝{RST}")
                        print(f"  {WHITE}Crew:{RST} {state['username']} ({state['class_name']})")
                        print(f"  {WHITE}Turns:{RST} {state['turn']}   {WHITE}Hull left:{RST} {state['hull']}/{state['max_hull']}")
                        print(f"  {CYAN}Your thruster fires just as the Acheron's reactor folds in on itself.{RST}")
                        input(f"\n{GRAY}Press Enter to return to menu...{RST}")
                        return
                    else:
                        state["deck"] += 1
                        if state["deck"] > codex["best_deck"]:
                            codex["best_deck"] = state["deck"]
                            save_codex(codex)
                        grid, explored, npx, npy, enemies = generate_deck(state["deck"])
                        state["grid"] = grid
                        state["explored"] = explored
                        state["px"], state["py"] = npx, npy
                        state["enemies"] = enemies
                        state["meltdown"] = max(85, 135 - state["deck"] * 7)
                        state["map_revealed"] = False
                        add_log(state, f"{BRIGHT_GREEN}Took the lift up to Deck {state['deck']}: {DECK_NAMES[state['deck']]}.{RST}")
                        continue
                else:
                    add_log(state, f"{GRAY}Nothing to use here — stand on ▼, O, R, or next to ?.{RST}")

            elif raw.startswith("f ") and len(raw) == 3 and raw[2] in dirs:
                if state["pwr"] < 2:
                    add_log(state, f"{RED}Not enough battery to fire the Pulse Rifle (needs 2 PWR).{RST}")
                    continue
                state["pwr"] -= 2
                dx, dy = dirs[raw[2]]
                sx, sy = state["px"] + dx, state["py"] + dy
                hit_en = None
                while 0 <= sx < MAP_W and 0 <= sy < MAP_H and state["grid"][sy][sx] not in ('#', '+'):
                    for en in state["enemies"]:
                        if (en["x"], en["y"]) == (sx, sy):
                            hit_en = en
                            break
                    if hit_en:
                        break
                    sx += dx
                    sy += dy
                if hit_en:
                    dmg = random.randint(15, 22)
                    hit_en["hp"] -= dmg
                    if hit_en["hp"] <= 0:
                        loot = random.randint(6, 14)
                        state["scrap"] += loot
                        state["enemies"].remove(hit_en)
                        add_log(state, f"{BRIGHT_GREEN}Dropped {hit_en['type']} with a pulse shot! Scraped +{loot} scrap.{RST}")
                    else:
                        add_log(state, f"{YELLOW}Shot {hit_en['type']} for {dmg} dmg ({hit_en['hp']} HP left).{RST}")
                else:
                    add_log(state, f"{GRAY}Pulse bolt scorched the far wall.{RST}")
                turn_spent = True

            elif raw in dirs:
                dx, dy = dirs[raw]
                nx, ny = state["px"] + dx, state["py"] + dy
                if not (0 <= nx < MAP_W and 0 <= ny < MAP_H):
                    continue

                target_en = next((e for e in state["enemies"] if (e["x"], e["y"]) == (nx, ny)), None)
                if target_en:
                    dmg = random.randint(12, 18) if state["class_name"] == "Recon Engineer" else random.randint(9, 14)
                    target_en["hp"] -= dmg
                    if target_en["hp"] <= 0:
                        loot = random.randint(6, 14)
                        state["scrap"] += loot
                        state["enemies"].remove(target_en)
                        add_log(state, f"{BRIGHT_GREEN}Cut {target_en['type']} in half! Pulled +{loot} scrap from the wreck.{RST}")
                    else:
                        add_log(state, f"{YELLOW}Slashed {target_en['type']} for {dmg} dmg ({target_en['hp']} HP left).{RST}")
                    turn_spent = True
                elif state["grid"][ny][nx] == '+':
                    if state["pwr"] >= 2:
                        state["pwr"] -= 2
                        state["grid"][ny][nx] = '.'
                        add_log(state, f"{CYAN}Forced the airlock open (-2 PWR).{RST}")
                        turn_spent = True
                    else:
                        add_log(state, f"{RED}Bulkhead's sealed tight — need 2 PWR to force it or a (?) terminal.{RST}")
                elif state["grid"][ny][nx] != '#':
                    state["px"], state["py"] = nx, ny
                    tile = state["grid"][ny][nx]
                    if tile == '$':
                        state["grid"][ny][nx] = '.'
                        roll = random.random()
                        if roll < 0.35:
                            amt = random.randint(10, 20)
                            state["scrap"] += amt
                            add_log(state, f"{MAGENTA}Cracked open a supply crate: +{amt} scrap.{RST}")
                        elif roll < 0.60:
                            state["medkits"] += 1
                            add_log(state, f"{BRIGHT_GREEN}Found a Med-Patch inside the crate.{RST}")
                        elif roll < 0.82:
                            state["cells"] += 1
                            add_log(state, f"{YELLOW}Found a spare Fusion Cell inside the crate.{RST}")
                        else:
                            state["canisters"] += 1
                            add_log(state, f"{CYAN}Found a full O2 Canister inside the crate.{RST}")
                    elif tile == '>':
                        add_log(state, f"{BRIGHT_GREEN}You're on the Deck Lift (▼) — hit 'e' to head up.{RST}")
                    elif tile == 'O':
                        add_log(state, f"{CYAN}O2 Scrubber (O) is humming — hit 'e' to refill your tank.{RST}")
                    elif tile == 'R':
                        add_log(state, f"{YELLOW}Reactor Conduit (R) is live — hit 'e' to top off your battery.{RST}")
                    turn_spent = True
            else:
                add_log(state, f"{GRAY}Didn't catch '{raw}'. Try w/a/s/d, f <dir>, e, 1-5, craft, or pause.{RST}")

            if turn_spent:
                state["turn"] += 1
                state["meltdown"] -= 1
                if state["shield_turns"] > 0:
                    state["shield_turns"] -= 1

                if state["turn"] % 2 == 0:
                    if state["o2"] > 0:
                        state["o2"] -= 1
                    else:
                        state["hull"] -= 4
                        add_log(state, f"{BRIGHT_RED}Out of air! Gasping for O2 (-4 Hull).{RST}")

                if state["meltdown"] <= 0:
                    state["hull"] -= 6
                    add_log(state, f"{BRIGHT_RED}Core's melting down! Radiation spike (-6 Hull).{RST}")

                visible_now = compute_visibility(state)
                step_enemies(state, visible_now)

    except KeyboardInterrupt:
        save_run(state)
        print(f"\n{YELLOW}Saved run to {SAVE_FILE}.{RST}")


if __name__ == "__main__":
    play_signal_lost()
