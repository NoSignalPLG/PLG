import os
import json
import random
from collections import Counter

SAVE_FILE = "chess_save.json"
SP_SAVE_FILE = "chess_sp_save.json"

START = [
    ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'],
    ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],
    ['.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', '.', '.'],
    ['.', '.', '.', '.', '.', '.', '.', '.'],
    ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'],
    ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']
]

FILES = "abcdefgh"
PIECE_VALS = {'p': 1, 'n': 3, 'b': 3, 'r': 5, 'q': 9, 'k': 0}
CAP_ORDER = {'q': 0, 'r': 1, 'b': 2, 'n': 3, 'p': 4}

PST_P = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5,  5, 10, 25, 25, 10,  5,  5],
    [0,  0,  0, 20, 20,  0,  0,  0],
    [5, -5,-10,  0,  0,-10, -5,  5],
    [5, 10, 10,-20,-20, 10, 10,  5],
    [0,  0,  0,  0,  0,  0,  0,  0]
]

PST_N = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50]
]

PST_B = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10, 10, 10, 10, 10, 10, 10,-10],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20]
]

PST_R = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [0,  0,  0,  5,  5,  0,  0,  0]
]

PST_Q = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,   0,  5,  5,  5,  5,  0, -5],
    [0,    0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20]
]

PST_K = [
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-20,-30,-30,-40,-40,-30,-30,-20],
    [-10,-20,-20,-20,-20,-20,-20,-10],
    [20,  20,  0,  0,  0,  0, 20, 20],
    [20,  30, 10,  0,  0, 10, 30, 20]
]

PSTS = {'p': PST_P, 'n': PST_N, 'b': PST_B, 'r': PST_R, 'q': PST_Q, 'k': PST_K}
BOT_VALS = {'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000}


def iswhite(pc):
    return pc.isupper()


def sq_name(r, c):
    return f"{FILES[c]}{8 - r}"


def parse_sq(s):
    if len(s) != 2 or s[0] not in FILES or not s[1].isdigit():
        return None
    rank = int(s[1])
    if not (1 <= rank <= 8):
        return None
    return 8 - rank, FILES.index(s[0])


def get_captures(b, st):
    w_lost = sorted(st['captured']['w'], key=lambda p: CAP_ORDER[p.lower()])
    b_lost = sorted(st['captured']['b'], key=lambda p: CAP_ORDER[p.lower()])
    w_mat = sum(PIECE_VALS[pc.lower()] for row in b for pc in row if pc != '.' and iswhite(pc))
    b_mat = sum(PIECE_VALS[pc] for row in b for pc in row if pc != '.' and not iswhite(pc))
    return w_lost, b_lost, w_mat - b_mat


def pboard(b, st, flip=False, last_mv=None, hints=None, in_check_wt=None):
    rows = range(7, -1, -1) if flip else range(8)
    cols = range(7, -1, -1) if flip else range(8)
    hint_set = set(hints) if hints else set()
    dest = (last_mv[2], last_mv[3]) if last_mv else None
    src = (last_mv[0], last_mv[1]) if last_mv else None

    w_lost, b_lost, diff = get_captures(b, st)
    top_caps = w_lost if flip else b_lost
    bot_caps = b_lost if flip else w_lost

    top_adv = f"+{abs(diff)}" if ((flip and diff > 0) or (not flip and diff < 0)) else ""
    bot_adv = f"+{abs(diff)}" if ((flip and diff < 0) or (not flip and diff > 0)) else ""

    print()
    if top_caps or top_adv:
        lbl = f"captured: {' '.join(top_caps)}" if top_caps else "material:"
        print(f"   {lbl} {top_adv}".rstrip())

    for r in rows:
        rank_lbl = f"{8 - r} |"
        cells = []
        for c in cols:
            pc = b[r][c]
            ch = '·' if pc == '.' else pc
            if (r, c) in hint_set:
                cell = f"({ch})" if pc != '.' else " * "
            elif (r, c) == dest:
                cell = f"[{ch}]"
            elif (r, c) == src:
                cell = " ∘ "
            elif in_check_wt is not None and ((pc == 'K' and in_check_wt) or (pc == 'k' and not in_check_wt)):
                cell = f"!{ch}!"
            else:
                cell = f" {ch} "
            cells.append(cell)
        print(f"{rank_lbl}{''.join(cells)}")

    print("  +" + "---" * 8)
    file_hdr = "   " + "".join(f" {FILES[c]} " for c in cols)
    print(file_hdr)
    if bot_caps or bot_adv:
        lbl = f"captured: {' '.join(bot_caps)}" if bot_caps else "material:"
        print(f"   {lbl} {bot_adv}".rstrip())
    print()


def atk(b, r, c, by_white):
    pdir = 1 if by_white else -1
    pch = 'P' if by_white else 'p'
    for dc in [-1, 1]:
        pr, pcx = r + pdir, c + dc
        if 0 <= pr < 8 and 0 <= pcx < 8 and b[pr][pcx] == pch:
            return True

    nch = 'N' if by_white else 'n'
    for dr, dc in [(2,1), (2,-1), (-2,1), (-2,-1), (1,2), (1,-2), (-1,2), (-1,-2)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 8 and 0 <= nc < 8 and b[nr][nc] == nch:
            return True

    kch = 'K' if by_white else 'k'
    for dr, dc in [(1,1), (1,-1), (-1,1), (-1,-1), (1,0), (-1,0), (0,1), (0,-1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 8 and 0 <= nc < 8 and b[nr][nc] == kch:
            return True

    def slide(dirs, pcs):
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                t = b[nr][nc]
                if t != '.':
                    if t in pcs:
                        return True
                    break
                nr += dr
                nc += dc
        return False

    rq = ['R', 'Q'] if by_white else ['r', 'q']
    bq = ['B', 'Q'] if by_white else ['b', 'q']
    if slide([(1,0), (-1,0), (0,1), (0,-1)], rq): return True
    if slide([(1,1), (1,-1), (-1,1), (-1,-1)], bq): return True
    return False


def chk(b, wt):
    kch = 'K' if wt else 'k'
    for r in range(8):
        for c in range(8):
            if b[r][c] == kch:
                return atk(b, r, c, not wt)
    return False


def pseudo(b, st, r, c):
    pc = b[r][c]
    out = []
    if pc == '.': return out
    wt = iswhite(pc)

    def sliding(dirs):
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            while 0 <= nr < 8 and 0 <= nc < 8:
                t = b[nr][nc]
                if t == '.':
                    out.append((r, c, nr, nc, None))
                elif iswhite(t) != wt:
                    out.append((r, c, nr, nc, None))
                    break
                else:
                    break
                nr += dr
                nc += dc

    if pc.lower() == 'p':
        dr0, startr, promor = (-1, 6, 0) if wt else (1, 1, 7)
        if 0 <= r + dr0 < 8 and b[r + dr0][c] == '.':
            if r + dr0 == promor:
                for p in ['q', 'r', 'b', 'n']:
                    out.append((r, c, r + dr0, c, f'promo_{p}'))
            else:
                out.append((r, c, r + dr0, c, None))
                if r == startr and b[r + 2*dr0][c] == '.':
                    out.append((r, c, r + 2*dr0, c, None))
        for dc in [-1, 1]:
            if 0 <= r + dr0 < 8 and 0 <= c + dc < 8:
                t = b[r + dr0][c + dc]
                if t != '.' and iswhite(t) != wt:
                    if r + dr0 == promor:
                        for p in ['q', 'r', 'b', 'n']:
                            out.append((r, c, r + dr0, c + dc, f'promo_{p}'))
                    else:
                        out.append((r, c, r + dr0, c + dc, None))
                elif st['ep_target'] == (r + dr0, c + dc):
                    out.append((r, c, r + dr0, c + dc, 'ep'))

    elif pc.lower() == 'n':
        for dr, dc in [(2,1), (2,-1), (-2,1), (-2,-1), (1,2), (1,-2), (-1,2), (-1,-2)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                t = b[nr][nc]
                if t == '.' or iswhite(t) != wt:
                    out.append((r, c, nr, nc, None))

    elif pc.lower() == 'b': sliding([(1,1), (1,-1), (-1,1), (-1,-1)])
    elif pc.lower() == 'r': sliding([(1,0), (-1,0), (0,1), (0,-1)])
    elif pc.lower() == 'q': sliding([(1,1), (1,-1), (-1,1), (-1,-1), (1,0), (-1,0), (0,1), (0,-1)])
    elif pc.lower() == 'k':
        for dr, dc in [(1,1), (1,-1), (-1,1), (-1,-1), (1,0), (-1,0), (0,1), (0,-1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                t = b[nr][nc]
                if t == '.' or iswhite(t) != wt:
                    out.append((r, c, nr, nc, None))

        if pc == 'K' and r == 7 and c == 4:
            if st['castling']['K'] and b[7][5] == '.' and b[7][6] == '.':
                out.append((7, 4, 7, 6, 'castle_K'))
            if st['castling']['Q'] and b[7][3] == '.' and b[7][2] == '.' and b[7][1] == '.':
                out.append((7, 4, 7, 2, 'castle_Q'))
        elif pc == 'k' and r == 0 and c == 4:
            if st['castling']['k'] and b[0][5] == '.' and b[0][6] == '.':
                out.append((0, 4, 0, 6, 'castle_k'))
            if st['castling']['q'] and b[0][3] == '.' and b[0][2] == '.' and b[0][1] == '.':
                out.append((0, 4, 0, 2, 'castle_q'))
    return out


def domove(b, st, move):
    nb = [row[:] for row in b]
    sr, sc, er, ec, flag = move
    pc = nb[sr][sc]
    taken = nb[er][ec]
    is_capture = (taken != '.') or (flag == 'ep')
    is_pawn = (pc.lower() == 'p')

    new_caps = {
        'w': list(st['captured']['w']),
        'b': list(st['captured']['b'])
    }
    if flag == 'ep':
        new_caps['b' if iswhite(pc) else 'w'].append('p' if iswhite(pc) else 'P')
    elif taken != '.':
        new_caps['w' if iswhite(taken) else 'b'].append(taken)

    ns = {
        'castling': st['castling'].copy(),
        'ep_target': None,
        'white_turn': not st['white_turn'],
        'halfmove': 0 if (is_capture or is_pawn) else st.get('halfmove', 0) + 1,
        'captured': new_caps
    }

    nb[er][ec] = pc
    nb[sr][sc] = '.'

    if flag == 'ep':
        nb[sr][ec] = '.'
    if is_pawn and abs(er - sr) == 2:
        ns['ep_target'] = ((sr + er) // 2, sc)

    if flag == 'castle_K':
        nb[7][5] = 'R'; nb[7][7] = '.'
    elif flag == 'castle_Q':
        nb[7][3] = 'R'; nb[7][0] = '.'
    elif flag == 'castle_k':
        nb[0][5] = 'r'; nb[0][7] = '.'
    elif flag == 'castle_q':
        nb[0][3] = 'r'; nb[0][0] = '.'

    if flag and flag.startswith('promo_'):
        pp = flag.split('_')[1]
        nb[er][ec] = pp.upper() if iswhite(pc) else pp.lower()

    if pc == 'K':
        ns['castling']['K'] = ns['castling']['Q'] = False
    elif pc == 'k':
        ns['castling']['k'] = ns['castling']['q'] = False
    elif pc == 'R':
        if sr == 7 and sc == 0: ns['castling']['Q'] = False
        if sr == 7 and sc == 7: ns['castling']['K'] = False
    elif pc == 'r':
        if sr == 0 and sc == 0: ns['castling']['q'] = False
        if sr == 0 and sc == 7: ns['castling']['k'] = False

    if er == 7 and ec == 0: ns['castling']['Q'] = False
    if er == 7 and ec == 7: ns['castling']['K'] = False
    if er == 0 and ec == 0: ns['castling']['q'] = False
    if er == 0 and ec == 7: ns['castling']['k'] = False
    return nb, ns


def get_legal(b, st):
    out = []
    wt = st['white_turn']
    for r in range(8):
        for c in range(8):
            if b[r][c] != '.' and iswhite(b[r][c]) == wt:
                for move in pseudo(b, st, r, c):
                    nb, _ = domove(b, st, move)
                    if not chk(nb, wt):
                        flag = move[4]
                        enemy = not wt
                        ok = True
                        if flag == 'castle_K' and (atk(b, 7, 4, enemy) or atk(b, 7, 5, enemy)):
                            ok = False
                        elif flag == 'castle_Q' and (atk(b, 7, 4, enemy) or atk(b, 7, 3, enemy)):
                            ok = False
                        elif flag == 'castle_k' and (atk(b, 0, 4, enemy) or atk(b, 0, 5, enemy)):
                            ok = False
                        elif flag == 'castle_q' and (atk(b, 0, 4, enemy) or atk(b, 0, 3, enemy)):
                            ok = False
                        if ok:
                            out.append(move)
    return out


def move_to_san(b, st, move, legal):
    sr, sc, er, ec, flag = move
    pc = b[sr][sc]
    is_cap = (b[er][ec] != '.') or (flag == 'ep')

    if flag in ('castle_K', 'castle_k'):
        san = "O-O"
    elif flag in ('castle_Q', 'castle_q'):
        san = "O-O-O"
    elif pc.lower() == 'p':
        prefix = f"{FILES[sc]}x" if is_cap else ""
        promo = f"={flag.split('_')[1].upper()}" if (flag and flag.startswith('promo_')) else ""
        san = f"{prefix}{sq_name(er, ec)}{promo}"
    else:
        p_letter = pc.upper()
        same_dest = [
            m for m in legal
            if m != move and m[2] == er and m[3] == ec and b[m[0]][m[1]] == pc
        ]
        disambig = ""
        if same_dest:
            same_file = any(m[1] == sc for m in same_dest)
            same_rank = any(m[0] == sr for m in same_dest)
            if not same_file:
                disambig = FILES[sc]
            elif not same_rank:
                disambig = str(8 - sr)
            else:
                disambig = sq_name(sr, sc)
        cap_ch = "x" if is_cap else ""
        san = f"{p_letter}{disambig}{cap_ch}{sq_name(er, ec)}"

    nb, ns = domove(b, st, move)
    if chk(nb, ns['white_turn']):
        opp_legal = get_legal(nb, ns)
        san += "#" if not opp_legal else "+"
    return san


def parse_coord_mv(raw, st, legal):
    s = raw.strip().lower().replace(' ', '').replace('-', '').replace('=', '')
    wt = st['white_turn']
    if s in ('oo', '00'):
        s = 'e1g1' if wt else 'e8g8'
    elif s in ('ooo', '000'):
        s = 'e1c1' if wt else 'e8c8'
    cols = {'a':0, 'b':1, 'c':2, 'd':3, 'e':4, 'f':5, 'g':6, 'h':7}
    try:
        sc, sr = cols[s[0]], 8 - int(s[1])
        ec, er = cols[s[2]], 8 - int(s[3])
        promo = s[4].lower() if len(s) == 5 else None
        for m in legal:
            if m[0] == sr and m[1] == sc and m[2] == er and m[3] == ec:
                flag = m[4]
                if promo:
                    if flag == f'promo_{promo}': return m
                else:
                    if flag == 'promo_q': return m
                    elif not flag or not flag.startswith('promo_'): return m
        return None
    except (KeyError, ValueError, IndexError):
        return None


def parse_user_mv(raw, b, st, legal):
    token = raw.strip().replace(' ', '')
    if not token:
        return None, None

    low_castle = token.lower().rstrip('+#')
    if low_castle in ('o-o', '0-0', 'oo', '00'):
        for m in legal:
            if m[4] in ('castle_K', 'castle_k'):
                return m, move_to_san(b, st, m, legal)
        return None, None
    if low_castle in ('o-o-o', '0-0-0', 'ooo', '000'):
        for m in legal:
            if m[4] in ('castle_Q', 'castle_q'):
                return m, move_to_san(b, st, m, legal)
        return None, None

    san_map = {move_to_san(b, st, m, legal): m for m in legal}

    if token in san_map:
        return san_map[token], token

    def norm_san(s):
        s = s.rstrip('+#').replace('x', '').replace('X', '').replace('=', '')
        if len(s) >= 3 and s[0] in 'nbrqkNBRQK':
            s = s[0].upper() + s[1:].lower()
        else:
            s = s.lower()

        if len(s) >= 3 and s[-1] in 'qrbnQRBN' and s[-2] in '18':
            s = s[:-1] + s[-1].upper()
        return s

    target = norm_san(token)
    matches = [(san, m) for san, m in san_map.items() if norm_san(san) == target]
    if len(matches) == 1:
        return matches[0][1], matches[0][0]

    m = parse_coord_mv(token, st, legal)
    if m:
        return m, move_to_san(b, st, m, legal)

    return None, None


def pos_key(b, st):
    board_str = ''.join(''.join(row) for row in b)
    castle_str = ''.join(k for k, v in sorted(st['castling'].items()) if v)
    return (board_str, st['white_turn'], castle_str, st['ep_target'])


def print_history(history):
    if not history:
        print("no moves played yet.")
        return
    print("\n--- MOVE HISTORY ---")
    for i in range(0, len(history), 2):
        w_mv = history[i]
        b_mv = history[i + 1] if i + 1 < len(history) else ""
        print(f"{i // 2 + 1}. {w_mv:<7} {b_mv}")
    print()


def send_msg(net, msg):
    if net.is_host:
        net.broadcast(msg)
    else:
        net.send_to_host(msg)


def save_game(p1, p2, history):
    data = {"white": p1, "black": p2, "moves": history}
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)


def fresh_state():
    return {
        'castling': {'K': True, 'Q': True, 'k': True, 'q': True},
        'ep_target': None,
        'white_turn': True,
        'halfmove': 0,
        'captured': {'w': [], 'b': []}
    }


def replay_moves(moves):
    b = [row[:] for row in START]
    st = fresh_state()
    last_mv = None
    seen = Counter([pos_key(b, st)])
    san_history = []
    for s in moves:
        legal = get_legal(b, st)
        m, san = parse_user_mv(s, b, st, legal)
        if not m:
            raise ValueError(f"corrupt save move: {s}")
        b, st = domove(b, st, m)
        last_mv = m
        san_history.append(san)
        seen[pos_key(b, st)] += 1
    return b, st, last_mv, san_history, seen


def play_chess(net, player_id, resume_data=None):
    p1, p2 = net.names[1], net.names[2]
    me = net.names[player_id]
    opp = p2 if player_id == 1 else p1
    mycol = (player_id == 1)
    flip = not mycol

    if resume_data:
        b, st, last_mv, history, seen = replay_moves(resume_data["moves"])
        print(f"resumed game ({resume_data['white']} vs {resume_data['black']}, {len(history)} moves loaded).")
        net.log(f"Game Resumed: Chess | {p1} (White) vs {p2} (Black) | {len(history)} moves")
    else:
        b = [row[:] for row in START]
        st = fresh_state()
        last_mv = None
        history = []
        seen = Counter([pos_key(b, st)])
        net.log(f"Game Started: Chess | {p1} (White) vs {p2} (Black)")

    print("commands: move (Nf3, exd5, O-O, e8=Q, or e2e4), 'moves e2', 'history', 'say <msg>', 'clear'/'cls', 'pause', 'draw', 'resign'")

    try:
        while True:
            in_chk = chk(b, st['white_turn'])
            pboard(b, st, flip=flip, last_mv=last_mv, in_check_wt=(st['white_turn'] if in_chk else None))
            legal = get_legal(b, st)

            if not legal:
                if in_chk:
                    wname = p2 if st['white_turn'] else p1
                    print(f"checkmate! {wname} wins.")
                    net.log(f"Game Over: Checkmate. Winner - {wname}")
                else:
                    print("stalemate! draw.")
                    net.log("Game Over: Stalemate.")
                if net.is_host:
                    clear_save()
                break

            if st['halfmove'] >= 100:
                print("draw by 50-move rule.")
                net.log("Game Over: 50-move rule draw.")
                if net.is_host:
                    clear_save()
                break

            if seen[pos_key(b, st)] >= 3:
                print("draw by threefold repetition.")
                net.log("Game Over: Threefold repetition draw.")
                if net.is_host:
                    clear_save()
                break

            if in_chk:
                print("CHECK!")

            if st['white_turn'] == mycol:
                while True:
                    raw = input(f"your move, {me} (e.g. Nf3, e4, O-O) [say/clear/pause/draw/resign]: ").strip()
                    low = raw.lower()

                    if low.startswith("say "):
                        chat_msg = f"{me}: {raw[4:]}"
                        print(chat_msg)
                        if net.is_host:
                            net.broadcast(f"PRINT:{chat_msg}")
                        else:
                            net.send_to_host(f"CHAT:{chat_msg}")
                        continue

                    if low in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        pboard(b, st, flip=flip, last_mv=last_mv, in_check_wt=(st['white_turn'] if in_chk else None))
                        continue

                    if low in ('pause', 'save'):
                        if net.is_host:
                            save_game(p1, p2, history)
                            send_msg(net, "SAVED")
                            print(f"game paused and saved to {SAVE_FILE}.")
                            net.log(f"Game Paused: Saved {len(history)} moves.")
                            return
                        else:
                            send_msg(net, "SAVE_REQ")
                            print(f"asked {opp} to pause and save...")
                            while True:
                                ans = net.receive()
                                if not ans:
                                    print(f"{opp} disconnected.")
                                    return
                                if ans.startswith("CHAT:"):
                                    print(ans[5:])
                                    continue
                                if ans.startswith("PRINT:"):
                                    print(ans[6:])
                                    continue
                                if ans == "SAVED":
                                    print("game paused and saved by host.")
                                    return

                    if low == 'history':
                        print_history(history)
                        continue
                    if low == 'board':
                        pboard(b, st, flip=flip, last_mv=last_mv, in_check_wt=(st['white_turn'] if in_chk else None))
                        continue
                    if low.startswith('moves'):
                        parts = low.split()
                        sq = parse_sq(parts[1]) if len(parts) == 2 else None
                        if not sq:
                            print("usage: moves e2")
                            continue
                        sq_mvs = [m for m in legal if (m[0], m[1]) == sq]
                        if not sq_mvs:
                            print(f"no legal moves from {parts[1]}")
                        else:
                            dests = [(m[2], m[3]) for m in sq_mvs]
                            san_list = sorted(set(move_to_san(b, st, m, legal) for m in sq_mvs))
                            pboard(b, st, flip=flip, last_mv=last_mv, hints=dests)
                            print(f"{parts[1]} -> {', '.join(san_list)}")
                        continue
                    if low == 'resign':
                        confirm = input("confirm resign? (y/n): ").strip().lower()
                        if confirm == 'y':
                            send_msg(net, "RESIGN")
                            print(f"you resigned. {opp} wins.")
                            net.log(f"Game Over: {me} resigned. Winner - {opp}")
                            if net.is_host:
                                clear_save()
                            return
                        continue
                    if low == 'draw':
                        send_msg(net, "DRAW_OFFER")
                        print(f"draw offered to {opp}, waiting...")
                        ans = net.receive()
                        if not ans:
                            print(f"{opp} disconnected.")
                            if net.is_host and history:
                                save_game(p1, p2, history)
                                print(f"progress auto-saved to {SAVE_FILE}.")
                            return
                        if ans == "DRAW_ACCEPT":
                            print("draw accepted! game over.")
                            net.log("Game Over: Draw agreed.")
                            if net.is_host:
                                clear_save()
                            return
                        else:
                            print(f"{opp} declined the draw.")
                            continue

                    m, san = parse_user_mv(raw, b, st, legal)
                    if m:
                        b, st = domove(b, st, m)
                        last_mv = m
                        history.append(san)
                        seen[pos_key(b, st)] += 1
                        net.log(f"Action: {me} played {san}")
                        send_msg(net, san)
                        break
                    else:
                        print("bad/ambiguous move, try again (e.g. Nf3, exd5, Nbd7, or 'moves <sq>')")
            else:
                print(f"waiting on {opp}...")
                while True:
                    s = net.receive()
                    if not s:
                        print(f"{opp} disconnected.")
                        net.log(f"Disconnect: {opp} left the game.")
                        if net.is_host and history:
                            save_game(p1, p2, history)
                            print(f"progress auto-saved to {SAVE_FILE}.")
                        return
                    if s.startswith("CHAT:"):
                        print(s[5:])
                        continue
                    if s.startswith("PRINT:"):
                        print(s[6:])
                        continue

                    if s == "SAVED":
                        print(f"{opp} paused and saved the game.")
                        return
                    if s == "SAVE_REQ":
                        save_game(p1, p2, history)
                        send_msg(net, "SAVED")
                        print(f"{opp} paused the game. saved to {SAVE_FILE}.")
                        net.log(f"Game Paused: Saved {len(history)} moves.")
                        return
                    if s == "RESIGN":
                        print(f"{opp} resigned! {me} wins.")
                        net.log(f"Game Over: {opp} resigned. Winner - {me}")
                        if net.is_host:
                            clear_save()
                        return
                    if s == "DRAW_OFFER":
                        ans = input(f"{opp} offers a draw. accept? (y/n): ").strip().lower()
                        if ans == 'y':
                            send_msg(net, "DRAW_ACCEPT")
                            print("draw accepted! game over.")
                            net.log("Game Over: Draw agreed.")
                            if net.is_host:
                                clear_save()
                            return
                        else:
                            send_msg(net, "DRAW_DECLINE")
                            print(f"declined. still waiting on {opp}'s move...")
                            continue

                    m, san = parse_user_mv(s, b, st, legal)
                    if m:
                        print(f"{opp} played: {san}")
                        b, st = domove(b, st, m)
                        last_mv = m
                        history.append(san)
                        seen[pos_key(b, st)] += 1
                        break
                    else:
                        print("sync error, bad move from peer")
                        return

        if history:
            net.log("Moves: " + " ".join(history))
    except KeyboardInterrupt:
        print("\ngame disconnected.")
        if net.is_host and history:
            save_game(p1, p2, history)
            print(f"progress auto-saved to {SAVE_FILE}.")
    except Exception as e:
        print(f"game error: {e}")
        net.log(f"Error: {e}")


def eval_board(b, bot_is_white):
    score = 0
    for r in range(8):
        for c in range(8):
            pc = b[r][c]
            if pc == '.':
                continue
            low = pc.lower()
            wt = iswhite(pc)
            pr = r if wt else 7 - r
            val = BOT_VALS[low] + PSTS[low][pr][c]
            if wt == bot_is_white:
                score += val
            else:
                score -= val
    return score


def order_moves(b, moves):
    def score_mv(m):
        sr, sc, er, ec, flag = m
        s = 0
        victim = b[er][ec]
        if victim != '.':
            s += 10 * BOT_VALS[victim.lower()] - BOT_VALS[b[sr][sc].lower()]
        elif flag == 'ep':
            s += 100
        if flag and flag.startswith('promo_'):
            s += BOT_VALS[flag.split('_')[1]]
        return s
    return sorted(moves, key=score_mv, reverse=True)


def alphabeta(b, st, depth, alpha, beta, maximizing, bot_is_white):
    legal = get_legal(b, st)
    if not legal:
        if chk(b, st['white_turn']):
            return (-99999 - depth) if maximizing else (99999 + depth)
        return 0
    if depth == 0:
        return eval_board(b, bot_is_white)

    ordered = order_moves(b, legal)
    if maximizing:
        best = -1000000
        for m in ordered:
            nb, ns = domove(b, st, m)
            val = alphabeta(nb, ns, depth - 1, alpha, beta, False, bot_is_white)
            if val > best:
                best = val
            if best > alpha:
                alpha = best
            if alpha >= beta:
                break
        return best
    else:
        best = 1000000
        for m in ordered:
            nb, ns = domove(b, st, m)
            val = alphabeta(nb, ns, depth - 1, alpha, beta, True, bot_is_white)
            if val < best:
                best = val
            if best < beta:
                beta = best
            if alpha >= beta:
                break
        return best


def choose_bot_move(b, st, legal, difficulty, bot_is_white):
    if difficulty == "easy":
        if random.random() < 0.35:
            return random.choice(legal)
        scored = []
        for m in legal:
            nb, _ = domove(b, st, m)
            scored.append((eval_board(nb, bot_is_white) + random.randint(-60, 60), m))
        scored.sort(key=lambda x: x[0], reverse=True)
        pool = [m for _, m in scored[:min(4, len(scored))]]
        return random.choice(pool)

    depth = 2 if difficulty == "medium" else 3
    scored = []
    alpha = -1000000
    beta = 1000000
    for m in order_moves(b, legal):
        nb, ns = domove(b, st, m)
        val = alphabeta(nb, ns, depth - 1, alpha, beta, False, bot_is_white)
        scored.append((val, m))
        if difficulty == "hard" and val > alpha:
            alpha = val

    scored.sort(key=lambda x: x[0], reverse=True)
    if difficulty == "medium":
        best_val = scored[0][0]
        close = [m for v, m in scored if best_val - v <= 35]
        return random.choice(close[:min(3, len(close))])
    return scored[0][1]


def save_sp_game(white_name, black_name, history, difficulty, user_is_white):
    data = {
        "white": white_name,
        "black": black_name,
        "moves": history,
        "difficulty": difficulty,
        "user_is_white": user_is_white
    }
    with open(SP_SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_sp_save():
    if os.path.exists(SP_SAVE_FILE):
        os.remove(SP_SAVE_FILE)


def play_chess_sp(username, resume_data=None):
    if resume_data:
        difficulty = resume_data.get("difficulty", "medium")
        mycol = resume_data.get("user_is_white", True)
        b, st, last_mv, history, seen = replay_moves(resume_data["moves"])
        print(f"resumed singleplayer chess ({difficulty.upper()}, {len(history)} moves loaded).")
    else:
        print("\n--- CHESS DIFFICULTY ---")
        print("1. Easy")
        print("2. Medium")
        print("3. Hard")
        while True:
            d = input("select difficulty (1-3, blank=2): ").strip()
            if d in ('', '2'):
                difficulty = "medium"
                break
            elif d == '1':
                difficulty = "easy"
                break
            elif d == '3':
                difficulty = "hard"
                break
            print("pick 1, 2, or 3")

        while True:
            side = input("play as [1. White  2. Black  3. Random] (blank=1): ").strip()
            if side in ('', '1'):
                mycol = True
                break
            elif side == '2':
                mycol = False
                break
            elif side == '3':
                mycol = random.choice([True, False])
                break
            print("pick 1, 2, or 3")

        b = [row[:] for row in START]
        st = fresh_state()
        last_mv = None
        history = []
        seen = Counter([pos_key(b, st)])

    bot_name = f"Bot ({difficulty.capitalize()})"
    w_name = username if mycol else bot_name
    b_name = bot_name if mycol else username
    flip = not mycol

    print(f"\n{w_name} (White) vs {b_name} (Black)")
    print("commands: move (Nf3, exd5, O-O, e8=Q, or e2e4), 'moves e2', 'history', 'clear'/'cls', 'pause', 'resign'")

    try:
        while True:
            in_chk = chk(b, st['white_turn'])
            pboard(b, st, flip=flip, last_mv=last_mv, in_check_wt=(st['white_turn'] if in_chk else None))
            legal = get_legal(b, st)

            if not legal:
                if in_chk:
                    winner = b_name if st['white_turn'] else w_name
                    print(f"checkmate! {winner} wins.")
                else:
                    print("stalemate! draw.")
                clear_sp_save()
                break

            if st['halfmove'] >= 100:
                print("draw by 50-move rule.")
                clear_sp_save()
                break

            if seen[pos_key(b, st)] >= 3:
                print("draw by threefold repetition.")
                clear_sp_save()
                break

            if in_chk:
                print("CHECK!")

            if st['white_turn'] == mycol:
                while True:
                    raw = input(f"your move, {username} (e.g. Nf3, e4, O-O) [clear/pause/resign]: ").strip()
                    low = raw.lower()

                    if low in ('clear', 'cls'):
                        os.system('cls' if os.name == 'nt' else 'clear')
                        pboard(b, st, flip=flip, last_mv=last_mv, in_check_wt=(st['white_turn'] if in_chk else None))
                        continue

                    if low in ('pause', 'save'):
                        save_sp_game(w_name, b_name, history, difficulty, mycol)
                        print(f"game paused and saved to {SP_SAVE_FILE}.")
                        return

                    if low == 'history':
                        print_history(history)
                        continue

                    if low == 'board':
                        pboard(b, st, flip=flip, last_mv=last_mv, in_check_wt=(st['white_turn'] if in_chk else None))
                        continue

                    if low.startswith('moves'):
                        parts = low.split()
                        sq = parse_sq(parts[1]) if len(parts) == 2 else None
                        if not sq:
                            print("usage: moves e2")
                            continue
                        sq_mvs = [m for m in legal if (m[0], m[1]) == sq]
                        if not sq_mvs:
                            print(f"no legal moves from {parts[1]}")
                        else:
                            dests = [(m[2], m[3]) for m in sq_mvs]
                            san_list = sorted(set(move_to_san(b, st, m, legal) for m in sq_mvs))
                            pboard(b, st, flip=flip, last_mv=last_mv, hints=dests)
                            print(f"{parts[1]} -> {', '.join(san_list)}")
                        continue

                    if low == 'resign':
                        if input("confirm resign? (y/n): ").strip().lower() == 'y':
                            print(f"you resigned. {bot_name} wins.")
                            clear_sp_save()
                            return
                        continue

                    m, san = parse_user_mv(raw, b, st, legal)
                    if m:
                        b, st = domove(b, st, m)
                        last_mv = m
                        history.append(san)
                        seen[pos_key(b, st)] += 1
                        break
                    else:
                        print("bad/ambiguous move, try again (e.g. Nf3, exd5, Nbd7, or 'moves <sq>')")
            else:
                print(f"{bot_name} is thinking...")
                m = choose_bot_move(b, st, legal, difficulty, not mycol)
                san = move_to_san(b, st, m, legal)
                b, st = domove(b, st, m)
                last_mv = m
                history.append(san)
                seen[pos_key(b, st)] += 1
                print(f"{bot_name} played: {san}")
    except KeyboardInterrupt:
        print("\ngame exited.")