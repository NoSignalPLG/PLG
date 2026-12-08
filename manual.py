SECTIONS = [
    (
        "1. QUICK START -- PLAYING WITH FRIENDS OR SOLO",
        """This entire game suite runs directly inside your terminal with zero internet access, zero accounts, and zero external servers. You can play solo against built-in bots or connect with friends over local Wi-Fi, a Windows Mobile Hotspot, or direct Bluetooth.

[A] PLAYING SOLO (3. Singleplayer)
  * Pick [3. Singleplayer] from the main menu to jump straight into any of the 10 games against a computer opponent -- no network setup, ports, or second devices needed.
  * Every singleplayer game supports saving and resuming, so you can close the terminal mid-match and pick back up whenever you want.

[B] PLAYING OVER WI-FI OR MOBILE HOTSPOT (1. LAN (TCP))
  Step 1 -- Get everyone on the same local network:
    * Connect all participating computers to the same Wi-Fi router or school LAN.
    * No Wi-Fi router? Use a Hotspot: On one laptop, open Windows Settings -> Network & internet -> Mobile hotspot, turn it ON, and connect the other laptops to that hotspot. Zero mobile data or internet is consumed.

  Step 2 -- Host creates the room:
    1. Launch manager.py, type your username, and select [1. Host a Game].
    2. Choose [1. LAN (TCP)] (if your Python doesn't support Bluetooth, it skips straight to LAN).
    3. Press Enter to accept the default port (5555), or type any number above 1024 (like 6000) if 5555 is busy.
    4. Type a lobby password if you want a private room, or press Enter to leave it open.
    5. Pick your game (and total player count for party games). A JOIN DETAILS (LAN) box will appear on screen showing your Host IP (e.g., 192.168.137.1) and Port. Read those out to your friends.

  Step 3 -- Friends join the room:
    1. Launch manager.py, type a username, and select [2. Join a Game] -> [1. LAN (TCP)].
    2. Type the exact Host IP address, the Port number (5555), and the password (if one was set).
    3. Duplicate Names Handled Automatically: If two friends pick the exact same username (like Alex), the lobby automatically renames the second player to Alex#2 so turns and scores never get mixed up.

  Windows Firewall Tip:
    * The first time you host over LAN, Windows Defender Firewall may pop up asking if Python can communicate on networks. Tick Private networks and click Allow access -- otherwise friends will get a connection timeout.

[C] PLAYING OVER BLUETOOTH (2. Bluetooth)
  When to use Bluetooth: Ideal when school Wi-Fi blocks local connections between laptops or when no router/hotspot is available.

  Step 1 -- One-Time Windows Pairing:
    1. On both the Host PC and the Client PC, open Windows Settings -> Bluetooth & devices and switch Bluetooth ON.
    2. Click Add device -> Bluetooth, pick the other computer from the list, and confirm that the 6-digit PIN matches on both screens. You only ever have to pair once.

  Step 2 -- Host creates the room:
    1. Pick [1. Host a Game] -> [2. Bluetooth].
    2. Press Enter to accept the default channel (4). If channel 4 is busy, the game automatically finds a free channel (4-10).
    3. Pick your game and share the Bluetooth MAC (e.g., AA:BB:CC:DD:EE:FF) and Channel printed inside the JOIN DETAILS (BLUETOOTH) box.

  Step 3 -- Friend joins the room:
    1. Pick [2. Join a Game] -> [2. Bluetooth].
    2. Type the Host's Bluetooth MAC address (dashes or colons both work) and the exact Channel number from the Host's screen."""
    ),
    (
        "2. IN-GAME COMMANDS, BOSS KEY, SAVING & RESUMING",
        """Every game in the suite shares the same universal shortcut commands at active input prompts:

[A] LIVE IN-GAME CHAT:  say <message>
  * Type "say <anything>" (for example: say nice move! or say hurry up) during your turn or input prompt.
  * Your message is sent across the lobby with your username attached so you don't need Discord, WhatsApp, or alt-tabbing.
  * Note: In turn-based 2-player games (Tic-Tac-Toe, Chess, Connect Four, Battleship), if the non-active player sends a message, it pops up on the active player's screen as soon as they enter their next move or command. (In Mafia Day Discussion, everyone chats directly in real time without typing "say"!)

[B] THE BOSS KEY:  clear  or  cls
  * Type "clear" or "cls" at any active prompt.
  * It immediately wipes the entire terminal scrollback clean and redraws only the current game board -- super handy if a teacher or someone else walks past your monitor mid-game.

[C] PAUSING & SAVING:  pause  or  save
  * Need to close your laptop before a match ends? Type "pause" or "save" during your turn (or during chamber picks, word guessing, betting, card plays, or Mafia night actions).
  * The game writes your exact board state, move history, hands, roles, scores, or chip bankrolls into a .json save file and cleanly closes the room back to the main menu.
  * In Multiplayer: Either the Host or a Client can type "pause" -- the Host saves the match state to its local folder and notifies everyone before exiting. (In Battleship, both players save their own secret ship layouts locally so nobody can peek at the save file!)

[D] RESUMING A SAVED MATCH
  * The next time you pick that same game in Host or Singleplayer mode, the launcher automatically spots the save file and shows a quick summary:
      found saved game (Alice vs Bob, 14 moves). resume? (y/n):
  * Type "y" to load straight back into the exact board, score, and turn order -- all connected friends are synced automatically.
  * Auto-Cleanup: Once a game finishes normally (by win, loss, draw, or resignation), its save file is deleted automatically so old games don't clutter your menu.
  * Crash / Disconnect Protection: In Chess, Wordle, Dots & Boxes, Blackjack, UNO, and Mafia, if a friend accidentally closes their terminal window mid-game, the Host catches the disconnect and auto-saves the match so you don't lose progress.

[E] FORFEITING:  resign
  * Type "resign" at any active prompt (and confirm with "y") to concede the match immediately and return to the menu."""
    ),
    (
        "3. HOW TO PLAY: TIC-TAC-TOE & CONNECT FOUR",
        """[PART 1: TIC-TAC-TOE (2 Players or vs Bot)]
  * Objective: Align three of your marks (X or O) horizontally, vertically, or diagonally on a 3x3 grid.
  * Sample Board (empty slots show numbers 1-9; taken slots show X or O):

       X | 2 | O
      ---+---+---
       4 | X | 6
      ---+---+---
       7 | 8 | 9

  * Controls: Type a single digit from 1 to 9 to place your mark in that open slot.
  * Series Play & Rematches: Round 1 starts with the Host (or you) as X. At the end of a game, typing "y" at "play again? (y/n)" keeps a running win counter and automatically swaps who moves first as X.
  * Singleplayer Bot: Plays a full-depth minimax strategy -- it never blunders, so you'll need sharp play just to hold a draw!

------------------------------------------------------------------------

[PART 2: CONNECT FOUR (2 Players or vs Bot)]
  * Objective: Drop discs (X or O) into a 6-row by 7-column vertical grid to connect four in a row horizontally, vertically, or diagonally.
  * Sample Board:

        1   2   3   4   5   6   7
      +---+---+---+---+---+---+---+
      | . | . | . | . | . | . | . |
      | . | . | . | . | . | . | . |
      | . | . | . | . | . | . | . |
      | . | . | . |[O]| . | . | . |
      | . | . | X | X | . | . | . |
      | . | O | X | O | X | . | . |
      +---+---+---+---+---+---+---+

  * Controls: Type a column number from 1 to 7. Gravity pulls your disc to the lowest open slot in that column, and the most recent drop is highlighted in brackets ([O]).
  * Singleplayer Bot: Scans for immediate winning drops, blocks your 4-in-a-row threats, avoids gifting you a winning square directly above its move, and fights for the middle columns."""
    ),
    (
        "4. HOW TO PLAY: CHESS (2 PLAYERS OR VS BOT)",
        """[A] SAMPLE BOARD & VISUAL MARKERS

       captured: p
    8 | r  n  b  q  k  b  ·  r
    7 | p  p  p  p  ·  p  p  p
    6 | ·  ·  ·  ·  ·  n  ·  ·
    5 | ·  ·  ·  ·  p  ·  ·  ·
    4 | ·  ·  B  ·  P  ·  ·  ·
    3 | ·  ·  ·  ·  · [N] ·  ·
    2 | P  P  P  P  ·  P  P  P
    1 | R  N  B  Q  K  ·  ∘  R
      +------------------------
        a  b  c  d  e  f  g  h
       captured: P

  * Pieces: White pieces are UPPERCASE (P R N B Q K); Black pieces are lowercase (p r n b q k). Empty squares show as ·.
  * Auto-Flipping: Whenever you play as Black (online or vs Bot), the board flips automatically so your pieces are always at the bottom of the screen.
  * Visual Highlights:
      [N]  -- Square where the last piece landed.
       ∘   -- Square where the last piece moved from.
      !K!  -- King is currently in CHECK.
       *   -- Legal empty square you can move to (shown when using moves <sq>).
      (p)  -- Enemy piece you can capture (shown when using moves <sq>).
  * Captured Pieces & Score Bar: Captured pieces appear above and below the board sorted by value, alongside a net material lead badge (like +3 if you're up a Knight or Bishop).

[B] TWO EASY WAYS TO ENTER MOVES
  1. Standard Chess Notation (SAN):
     * Pawn pushes & captures: e4, d5, exd5
     * Piece moves & captures: Nf3, Bc4, Qd2, Nxe5, Bxc6 (typing x is optional)
     * Castling: O-O or 0-0 (kingside) | O-O-O or 0-0-0 (queenside)
     * Pawn promotion: e8=Q, e8=R, e8=B, e8=N (defaults to Queen if you just type e7e8)
     * Disambiguation: If two Knights or Rooks can reach the same square, include the file or rank (e.g., Nbd7 or R1e2).

  2. Simple Start-to-End Coordinates:
     * Don't know algebraic notation? Just type the starting square followed by the destination square, like e2e4, g1f3, or e1g1 to castle.

[C] SPECIAL RULES & EXTRA CHESS COMMANDS
  * Full Rules Enforced: Illegal moves that leave your King in check are blocked; En Passant, castling rights, stalemate, the 50-move rule, and threefold repetition draws are all handled automatically.
  * Singleplayer Difficulties (3. Singleplayer -> 5. Chess): Pick White, Black, or Random, and choose Easy (~400-600 Elo, casual & makes random mistakes), Medium (~900-1150 Elo, spots 1-move traps), or Hard (~1250-1450 Elo, 3-ply tactical search).
  * Chess-Only Commands:
      moves e2  -- Highlights all legal moves for the piece standing on e2.
      history   -- Prints the numbered move list of the game so far.
      board     -- Redraws the chessboard.
      draw      -- Sends a draw offer to your opponent (multiplayer)."""
    ),
    (
        "5. HOW TO PLAY: RUSSIAN ROULETTE (2+ PLAYERS OR VS BOTS)",
        """  * Lobby & Cylinder Setup: Supports 2 or more players online, or solo play against Bot 1, Bot 2, etc. The Host (or solo player) chooses the total number of chambers in the cylinder (6 is classic, must be at least equal to the player count).

  * How Rounds Work:
      1. At the start of the round, ONE chamber is secretly loaded with a live bullet.
      2. Every surviving player picks an available chamber number in turn order.
      3. Triggers are pulled simultaneously once everyone locks in:
           * Everyone survives (*CLICK*): All picked chambers stay permanently locked out (avail shrinks), raising the odds on the next pull without re-spinning!
           * Someone hits the bullet (*BANG!*): That player is eliminated, and the cylinder reloads all chambers with a brand-new random bullet location for the remaining players.

  * WARNING -- Elimination Effect:
      On Windows, getting eliminated runs "shutdown /s /t 1" (immediately shutting down your PC) for Clients and Singleplayer users! In multiplayer, the Host PC is protected ([HOST PROTECTED]) so the lobby doesn't die mid-round.
      Want to play safely without PC shutdowns? Open roulette.py and change SAFE_MODE = False to SAFE_MODE = True at the top of the file."""
    ),
    (
        "6. HOW TO PLAY: WORDLE (2+ PLAYERS OR SOLO)",
        """  * Solo Mode (3. Singleplayer -> 4. Wordle): You get 6 guesses to uncover a secret 5-letter English word. Your lifetime Solved: wins/played record is tracked across rounds.

  * Sample Board:

      === WORDLE (Round 1 | 3/6 guesses) ===
      1:  C  (R) [A]  N   E
      2:  S   P  [A] (R)  K
      3: [S] [H] [A] [R] [P]
      Eliminated: C E K N P

  * Multiplayer Party Mode (2+ Players):
      * One player acts as the Word Setter (typing any 5-letter word A-Z, or typing "rand" to pull a random word from words.txt).
      * All other players team up as Guessers, taking turns sharing 6 total attempts to solve the word while everyone watches the guesses appear live.
      * After every round, the Word Setter role automatically rotates to the next player in the lobby.

  * Understanding Tile Clues:
      [A]  (Brackets)    = Right letter in the EXACT right spot.
      (A)  (Parentheses) = Letter is in the word, but in the WRONG spot.
       A   (Plain)       = Letter is NOT in the word (or all copies of that letter were already matched).

  * Eliminated Letters Tray: Below the board, "Eliminated:" lists every letter you've already ruled out so you don't waste guesses.
  * Multiplayer Points: Guessers earn +1 point if anyone solves the word; the Word Setter earns +1 point if all 6 guesses fail."""
    ),
    (
        "7. HOW TO PLAY: DOTS & BOXES (2+ PLAYERS OR VS BOT)",
        """  * Setup: Supports 2 or more players online, or solo play vs a tactical bot. Choose a box grid size from 3x3 to 6x6 (default 4x4). Every player gets stamped with their first initial (like A or B).

  * Sample Board (3x3 Boxes):

          1   2   3   4
       1  +---+===+---+
          | A |   |   |
       2  +---+   +   +
          |   !   |   |
       3  +   +---+   +
          |       |   |
       4  +-------+---+

  * Drawing Edges:
      * Type "h <row> <col>" to draw a horizontal line (e.g., h 1 2 draws the top line of row 1, col 2).
      * Type "v <row> <col>" to draw a vertical line (e.g., v 2 3 draws the vertical line at row 2, col 3).
      * The newest line drawn is highlighted (=== or !) so everyone can see the last move immediately.

  * Chain Bonus Turns: Whenever your line completes the 4th wall of a 1x1 box, your initial fills the box, you score +1 point, and you immediately get another turn.
  * Singleplayer Bot Strategy: The bot always snaps up any box with 3 sides already drawn, and avoids placing the 3rd edge on an open box until no safe moves remain."""
    ),
    (
        "8. HOW TO PLAY: BATTLESHIP (2 PLAYERS OR VS BOT)",
        """  * Your 4-Ship Fleet: Both players command a Carrier (4 squares), Battleship (3 squares), Submarine (3 squares), and Destroyer (2 squares) on an 8x8 ocean grid (A1-H8).

  * Sample Dual-Grid View:

             YOUR FLEET                     ENEMY RADAR
          1 2 3 4 5 6 7 8                1 2 3 4 5 6 7 8
        +-----------------+            +-----------------+
      A | ~ ~ ~ ~ ~ ~ ~ ~ |          A | ~ o ~ ~ ~ ~ ~ ~ |
      B | ~ C C X C ~ ~ ~ |          B | ~ ~ ~ X X ~ ~ ~ |
      C | ~ ~ ~ o ~ ~ ~ ~ |          C | ~ ~ ~ ~ ~ ~ ~ ~ |
      D | ~ ~ ~ ~ ~ B ~ ~ |          D | ~ ~ o ~ ~ ~ ~ ~ |
      E | ~ S S S ~ B ~ ~ |          E | ~ ~ ~ ~ ~ ~ ~ ~ |
      F | ~ ~ ~ ~ ~ B ~ ~ |          F | ~ ~ ~ ~ ~ ~ ~ ~ |
      G | ~ ~ ~ ~ ~ ~ D D |          G | ~ ~ ~ ~ ~ ~ ~ ~ |
      H | ~ o ~ ~ ~ ~ ~ ~ |          H | ~ ~ ~ ~ ~ ~ ~ ~ |
        +-----------------+            +-----------------+
        ~ water | C/B/S/D ship | X hit | o miss

  * Placing Your Ships:
      * Pick [1. Auto-Random] to generate an instant fleet layout (you can preview and reroll until you like it).
      * Pick [2. Manual] to place each ship yourself using "<coord> <h/v>" -- for example, "B2 h" places a ship horizontally starting at B2, and "D6 v" places it vertically.

  * Firing Shots: On your turn, type a coordinate like B4. The game tells you whether it was a HIT, MISS, or if you SANK a specific ship. First player to sink all 12 enemy hull squares wins."""
    ),
    (
        "9. HOW TO PLAY: BLACKJACK (2+ PLAYERS OR VS DEALER)",
        """  * Starting Stack: Everyone sits down with $500 in chips. If you ever go broke ($0), the house spots you an automatic $50 rebuy credit before the next hand.

  * Sample Table View:

      === ROUND 1 | Alice: $450 | Bob: $475 ===
      Dealer shows: [KH] [??]
        Alice: [AS] [10D]  (total: 21)
        Bob:   [7C] [9S]   (total: 16)

  * Goal: Beat the dealer's hand total without busting over 21. Number cards count at face value, J / Q / K count as 10, and Aces (A) count as 11 or 1 automatically so you don't bust unnecessarily.

  * How a Hand Plays Out:
      1. Place Your Bet: Enter any wager from 1 up to your current bankroll.
      2. Cards Are Dealt: Everyone gets two face-up cards, while the dealer hides one card ([??]).
      3. Your Action:
           h (Hit)    -- Draw another card.
           s (Stand)  -- Keep your current total and end your turn.
           d (Double) -- Available on your first two cards if you have enough chips to match your bet. Doubles your wager, draws ONE final card, and stands automatically.

  * Dealer Rules & Payouts: Dealer hits until reaching 17 or higher. Natural 2-card Blackjack (21) pays 3:2, standard wins pay 1:1, and ties return your bet. Leaving the table at the end of a round automatically saves your chip balance for next time."""
    ),
    (
        "10. HOW TO PLAY: UNO (2-6 PLAYERS OR VS BOTS)",
        """  * Setup: Supports 2 to 6 players online (or 1 to 5 AI bots in Singleplayer). The Host (or solo player) chooses how many starting cards each player is dealt (3 to 15 cards, default 7) from a 108-card UNO deck.

  * Sample Table View:

      ========================================
      Top Card: [R7]  |  Active Color: Red (R)  |  Order: Clockwise
      Hands -> Alice: 4 | Bob: 1 (UNO!) | Charlie: 6
      Your hand: 1:[R3] 2:[R+2] 3:[G7] 4:[B9] 5:[WILD]

  * Card Codes:
      * Colors: R = Red, Y = Yellow, G = Green, B = Blue
      * Number Cards: [R0] through [B9]
      * Action Cards: [RSKIP] (skips next player), [RREV] (reverses turn direction, or acts as Skip in 2p), [R+2] (next player draws 2 & loses turn)
      * Wild Cards: [WILD] (change active color), [W+4] (change active color + next player draws 4 & loses turn)

  * Playing & Calling UNO (+5 Penalty Rule):
      * Play a card by its slot number (e.g. "2") or card name (e.g. "R+2").
      * For Wild cards, include the chosen color right after the card: e.g. "5 B" or "WILD B" or "W+4 R".
      * Mandatory UNO Call (No Reminders!): Whenever you play your second-to-last card (leaving 1 card in your hand), you must remember to add "uno" to your command (e.g. "2 uno", "R+2 uno", or "y uno" when playing a drawn card). The game will NOT prompt you -- if you forget, you immediately draw +5 penalty cards!
      * No playable cards? Type "draw" to pull 1 card from the deck (if it matches, you can play it immediately). First player to empty their hand wins!"""
    ),
    (
        "11. HOW TO PLAY: MAFIA (4-12 PLAYERS OR VS BOTS)",
        """  * Setup & Secret Roles: Supports 4 to 12 players online (or 4 to 10 total players with bots in Singleplayer). At match start, everyone is secretly assigned a role:
      * Mafia (1-3 players): Know who their partners are. Each night they pick one Town player to eliminate. Wins when Mafia >= alive Town.
      * Doctor (1 player): Each night chooses one alive player to protect from Mafia attacks (cannot protect the same player twice in a row).
      * Detective (1 player): Each night investigates one alive player and immediately learns if they are MAFIA or INNOCENT.
      * Jester (9+ player lobbies): Wins the game immediately if they trick the Town into voting them out during the Day!
      * Villagers: Use logic, reads, and discussion to find and vote out the Mafia.

  * Sample Roster & Discussion View:

      ================ DAY 2 ================
      MORNING NEWS: Bob [2] was eliminated overnight! Their role was Doctor.
        [1] Alice (ALIVE)
        [2] Bob (DEAD)
        [3] Charlie (ALIVE)
        [4] Dana (ALIVE)
      LIVE DISCUSSION OPEN -- Everyone can type messages simultaneously!

  * Simultaneous Day Chat & Voting:
      * During the Day phase, everyone alive can type and send messages at the exact same time without waiting for turns.
      * Type "/vote" once you're ready to open the ballot (or the Host can type "/startvote" to move straight to voting).
      * On the ballot, enter a player's number to vote them out or type "skip". A strict majority (> 50% of alive players) eliminates the target and reveals their role."""
    ),
    (
        "12. FLAGSHIP SOLO: SIGNAL LOST (SCI-FI SURVIVAL ROGUELIKE)",
        """  * Overview: A singleplayer-only flagship sci-fi survival roguelike aboard the drifting deep-space vessel USCSS Acheron. Ascend through 6 procedurally generated ship decks to reach the Escape Pod Gantry before the reactor melts down.
  * Specialist Loadouts:
      1. Recon Engineer -- Starts with a Motion Tracker (senses enemies through walls within 6 tiles), extra Scrap, and bonus Plasma Cutter melee damage.
      2. Net-Runner     -- High Power capacity, starts with 2 EMP Charges, and automatically decrypts the first digit of every terminal hack.
      3. Colonial Marine -- +30 Max Hull armor, extra Med-Patches, and balanced combat reserves.
  * Controls & HUD:
      * w / a / s / d   -- Move or melee-slash adjacent hostiles with your Plasma Cutter (0 PWR).
      * f <w/a/s/d>     -- Fire Pulse Rifle down a corridor (costs 2 PWR).
      * e               -- Interact with adjacent ? Data Terminals (Mastermind override hack), O Oxygen Scrubbers, R Reactor Conduits, or ▼ Deck Lifts.
      * 1 / 2 / 3       -- Use Med-Patch (+35 Hull), Fusion Cell (+40 PWR), or O2 Canister (+45 O2).
      * 4 / 5           -- Detonate EMP Blast (stuns & damages nearby bots) or raise Deflector Shield (3 PWR, 3 turns).
      * craft           -- Open the Field Fabricator to turn Scrap into supplies or Scanner upgrades.
      * pause / save    -- Save progress to signal_lost_save.json (decrypted black-box logs persist permanently in signal_lost_codex.json)."""
    ),
    (
        "13. UPDATES & QUICK TROUBLESHOOTING",
        """[A] UPDATING OVER THE LOCAL NETWORK (4. Fetch Update)
  * If someone on your LAN/Hotspot is hosting updates with utils/repo_host.py, select [4. Fetch Update] from the main menu, enter their IP address and port (default 9999), pick a version number, and the updater will automatically download the .zip, replace the files, and restart manager.py.
  * DISCLAIMER: only fetch updates from someone you personally know and trust. An update is code from another PC, and the tamper check re-signs whatever gets installed, so PLG cannot tell a bad update from a good one. This disclaimer is shown every time you update, but you are only asked to agree once (your answer is remembered in consent.json; delete that file to be asked again), and NoSignal is not responsible for what a downloaded update does.

[B] COMMON FIXES
  * "this Python build does not support AF_BLUETOOTH":
      Your installed Python version wasn't compiled with Windows Bluetooth socket support. Switch to [1. LAN (TCP)] over a Windows Mobile Hotspot instead.

  * Bluetooth Connection Refused / Timed Out:
      - Make sure both computers show Paired in Windows Bluetooth settings first.
      - Ensure the Host has already selected a game and reached "waiting for player(s) to join..." before the Client clicks Join.
      - Check the Host's JOIN DETAILS banner in case auto-fallback bumped the channel from 4 to 5-10.

  * LAN Connection Timed Out:
      - Verify both laptops are connected to the exact same Wi-Fi/Hotspot.
      - If the Host's JOIN DETAILS lists multiple IP addresses (e.g., VirtualBox/VMware adapters), use the 192.168.x.x or 10.x.x.x address matching your Wi-Fi/Hotspot.
      - Allow Python through Windows Defender Firewall on Private networks.

  * "saved game file unreadable or outdated":
      Delete the old *_save.json file in the game folder or let the menu start a fresh match."""
    ),
    (
        "14. TECHNICAL ARCHITECTURE & INTERNALS (ADVANCED)",
        """This section documents the underlying networking protocol, AI search engines, and JSON persistence schemas for debugging or extending the codebase.

[A] WIRE FRAMING & NETWORK TOPOLOGY (net_manager.py)
  * 4-Byte Length-Prefixed Framing:
      Every message sent over TCP or RFCOMM is prefixed with struct.pack('>I', len(payload)) (big-endian unsigned 32-bit integer) followed by the UTF-8 payload. recv_exact(n) loops until all n bytes arrive, eliminating stream fragmentation and packet coalescing bugs.
  * Star-Topology Hub & Concurrent Phase Threads:
      Player 1 (net.is_host = True) acts as the authoritative state server and broadcast relay. In Mafia, the Host spawns concurrent daemon reader threads per client socket during Night actions, simultaneous Day discussion (DISCUSS_START / DISCUSS_END), and secret Voting ballots (VOTE_REQ).
  * Authentication & Lobby Handshake:
      1. Host sends AUTH_REQ (if password-protected) or AUTH_OK (if open). Wrong passwords receive AUTH_FAIL and are logged ("Rejected wrong password from ...").
      2. Host runs _unique_name() case-insensitively, appending #2, #3, etc. on collisions.
      3. Host broadcasts SYNC:{"names": ..., "your_id": ...} once all expected slots fill.
  * Interface & Bluetooth Discovery:
      - get_local_ips() opens a non-routed UDP probe (8.8.8.8:80) to find the primary default-route IPv4 interface without sending packets, supplemented by socket.getaddrinfo(hostname, None, socket.AF_INET).
      - Bluetooth hosting queries the local hardware MAC via "getmac /v /fo csv" and probes RFCOMM channels start_ch..start_ch+6 (up to 30) if a port is occupied.
  * Zero-Leak Private Hand / Role / Grid Protocols:
      In Battleship, peers exchange only SHOT:<r>:<c> and RESULT:<HIT/MISS>:<sunk_name>:<all_sunk>. In UNO, the Host sends HAND:<json_list> privately to each client index. In Mafia, ROLE: briefs and Detective investigation results are sent solely to the target client's socket.
  * Audit Log (last_game.log):
      Overwritten on every hosted session with connection events, rejected auth attempts, game starts/resumes, individual moves/shots/rounds, pauses, disconnects, and winners.

[B] SINGLEPLAYER BOT ALGORITHMS
  * Tic-Tac-Toe (tictactoe.py):
      Full-depth recursive minimax solver (+10 win, -10 loss, 0 draw) with randomized opening corners/center ([0, 2, 4, 6, 8]) and random tie-breaking among equal scores.
  * Connect Four (connect_four.py):
      1-ply immediate win/block scan, next-turn blunder filter (rejecting columns that hand the opponent a winning square directly above), and center-first column priority ([3, 2, 4, 1, 5, 0, 6]).
  * Chess (chess_game.py):
      Centipawn material evaluation (P=100, N=320, B=330, R=500, Q=900, K=20000) combined with 8x8 piece-square positional tables (PST_P..PST_K):
        - Easy: 35% random legal move; otherwise 1-ply evaluation with +/-60cp noise across the top 4 moves.
        - Medium: 2-ply alpha-beta pruning with 35cp candidate jitter.
        - Hard: 3-ply alpha-beta pruning with MVV-LVA (Most Valuable Victim - Least Valuable Attacker) capture/promotion move ordering (order_moves).
  * Dots & Boxes (dots_boxes.py):
      Prioritizes edges where an adjacent box has box_sides == 3, then filters for safe edges (2 not in counts) before yielding chains.
  * Battleship (battleship.py):
      Two-phase Hunt/Target bot -- probes orthogonal neighbors around unsunk X hits in Target mode, and uses checkerboard parity (r + c) % 2 == 0 in Hunt mode.
  * UNO (uno.py):
      Prioritizes +2, W+4, SKIP, and REV cards when the next player has <= 2 cards, prefers matching colored cards before burning Wilds, and selects the bot's most abundant suit color when playing a Wild.
  * Mafia (mafia.py):
      Bots maintain per-player suspicion weights (0-100); Detective bots investigate unconfirmed players and lock votes onto discovered Mafia, Doctor bots avoid repeat self/target saves, and Mafia bots coordinate kills and deflect votes onto high-suspicion Town targets.

[C] SAVE SCHEMAS & SELF-UPDATING BATCH PIPELINE
  * Save File Registry:
      ttt_save.json / ttt_sp_save.json               -- Board array, active turn, series starter, and scores.
      chess_save.json / chess_sp_save.json           -- Player names, SAN move list (reconstructed via replay_moves), plus bot difficulty/side in singleplayer.
      roulette_save.json / roulette_sp_save.json     -- Chamber count, hidden bullet index, remaining unlocked chambers, round number, and alive IDs.
      wordle_save.json / wordle_sp_save.json         -- Secret word, guess list, round number, setter ID, and scores/stats.
      c4_save.json / c4_sp_save.json                 -- 6x7 grid, last move coordinates, turn, starter, and series score.
      dots_save.json / dots_sp_save.json             -- Grid size, horizontal/vertical edge matrices, claimed boxes, last edge, turn, and scores.
      battleship_save.json / battleship_sp_save.json -- Local fleet coordinates, own grid, radar grid, and turn flag.
      blackjack_save.json / blackjack_sp_save.json   -- Chip bankrolls, round counter, and remaining shuffled 4-deck shoe.
      uno_save.json / uno_sp_save.json               -- Player hands, draw deck, discard pile, active color, turn index, and direction.
      mafia_save.json / mafia_sp_save.json           -- Role assignments, alive player IDs, day counter, previous Doctor protection target, and AI suspicion state.
  * Updater (updater.py):
      Connects to utils/repo_host.py over TCP, downloads the selected .zip release to _tmp_update.zip, extracts into _update_tmp, launches a detached apply_update.bat script (xcopy /E /Y /I) that overwrites files after a 1-second delay, cleans up temp artifacts, and restarts manager.py."""
    ),
]


def show_manual():
    while True:
        total = len(SECTIONS)
        show_all_opt = total + 1

        print("\n=== GAME MANUAL ===")
        for title, _ in SECTIONS:
            print(title)
        print(f"{show_all_opt}. Show All")
        print("0. Back to Main Menu")

        raw = input("read section: ").strip()
        if raw in ('0', ''):
            break

        try:
            pick = int(raw)
        except ValueError:
            print(f"enter a number between 0 and {show_all_opt}")
            continue

        if pick == show_all_opt:
            for title, body in SECTIONS:
                print(f"\n--- {title} ---")
                print(body)
            input("\npress Enter to return...")
        elif 1 <= pick <= total:
            title, body = SECTIONS[pick - 1]
            print(f"\n--- {title} ---")
            print(body)
            input("\npress Enter to continue...")
        else:
            print(f"enter a number between 0 and {show_all_opt}")