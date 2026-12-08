# PLG (Python LAN Games)
**by NoSignal**

> **No internet. No accounts. No servers. No admin rights.**

## What Is PLG?

PLG (Python LAN Games) is a self-contained hub of terminal games written entirely in plain Python 3, with zero third-party dependencies.

It started out as a simple way to play local multiplayer games over a shared network without installing heavy launchers, creating accounts, or needing administrator privileges on locked-down machines. Over time, it grew into a full peer-to-peer game suite and solo roguelike launcher that lives inside a single folder.

There is no installer and nothing gets written to your system registry. You drop the folder onto a Windows PC, launch `manager.py`, and everything runs straight inside the terminal.

---

## How to Pass It Around

PLG is designed to spread peer-to-peer without relying on cloud drives or external websites.

> **Important:** Do **not** just right-click the project folder and compress it into a ZIP file. That creates a nested folder structure that breaks module imports for whoever receives it.

Instead, use the built-in packager:
1. Open the game and go to the main menu.
2. Select **`6. Package for Sharing`**.
3. PLG will generate a clean archive named `PLG_Shareable.zip`.

Send `PLG_Shareable.zip` directly to another PC using **Windows Nearby Sharing** (or a USB drive). If the receiving PC doesn't show up in Nearby Sharing, set their discovery mode to **Everyone nearby** under **Windows Settings > System > Nearby sharing**.

---

## How to Launch

First, try double-clicking `manager.py` directly. On many setups, that will open the terminal window immediately.

If nothing happens, or if the window flashes and closes, launch it from a terminal or any Python IDE:
* **Terminal / Command Prompt:** Open the PLG folder in your terminal and run `python manager.py`
* **VS Code:** Open the PLG folder, open `manager.py`, and click **Run**
* **Spyder / IDLE / PyCharm / Thonny:** Open `manager.py` and press **Run** (`F5` in Spyder)

Keep all files together in the same root directory so the hub can locate its game modules and utilities.

---

## What's Inside

### Signal Lost (`signal_lost.py`)
A solo sci-fi survival roguelike set aboard a dying deep-space vessel, the *USCSS Acheron*. Pick a character class, hack locked terminals, manage your oxygen supply and suit battery, craft gear out of salvaged scrap, and fight your way up 6 decks to the escape pods before the reactor melts down.

### 10 Multiplayer & Bot Games
1. **Tic Tac Toe:** 2-player local or remote, or solo against a bot.
2. **Connect Four:** 2-player or vs. a bot that actively blocks traps.
3. **Chess:** Full rules (castling, en passant, pawn promotion) plus 3 bot difficulty levels.
4. **Russian Roulette:** 2 or more players or bots with customizable cylinder sizes.
   > **Heads Up:** Getting eliminated shuts down the PC you are playing on. This is intentional. Enable `SAFE_MODE` inside `roulette.py` before starting if you want to disable the shutdown trigger. No self-harm or real-world danger is endorsed, and NoSignal is not responsible for unsaved work.
5. **Wordle:** Solo 6-guess mode, or pass-and-play where players take turns setting secret 5-letter words for everyone else to guess.
6. **Dots and Boxes:** 2 or more players or vs. a bot on `3x3` to `6x6` grids.
7. **Battleship:** Classic `8x8` grids. Each player's ship layout is saved locally on their own machine so nobody can peek at the save file.
8. **Blackjack:** Multi-seat table with virtual chip stacks that persist between sessions.
   > **Disclaimer:** You will be asked to confirm that you will not use this game to gamble with real money or anything of value. No gambling is endorsed here.
9. **UNO:** 2 to 6 players or bots. Remember to type `uno` when playing your second-to-last card or you automatically draw 5.
10. **Mafia:** 4 to 12 players or bots featuring live day chat, secret night roles (*Mafia*, *Doctor*, *Detective*, *Jester*), and town voting.

---

## Playing with Friends (LAN & Bluetooth)

### LAN (Primary)
As long as everyone is on the same Wi-Fi network or local Ethernet, LAN is the fastest way to connect.

1. **Host a room:** Select **`1. Host a Game`** and pick **`LAN`**. Your local IP address and port will appear on screen.
2. **Join a room:** On the other PCs, select **`2. Join a Game`** and pick **`LAN`**, then type in the host's IP address and port to connect.

### Bluetooth (Backup)
If you are on a public or restricted network that blocks peer-to-peer local connections or throws firewall popups, switch to Bluetooth instead.

1. **Pair once:** On both PCs, open **Windows Settings > Bluetooth & devices**, turn Bluetooth on, and pair the two machines.
2. **Host a room:** Select **`1. Host a Game`** and pick **`Bluetooth`**, press `Enter` to accept the default channel (`4`), and share the displayed **Bluetooth MAC address** and **Channel** with your friend.
3. **Join a room:** Select **`2. Join a Game`** and pick **`Bluetooth`**, enter the host's MAC address and Channel, and connect.

---

## In-Game Commands

| Command | Description |
| :--- | :--- |
| `say <message>` | Send a chat message to the lobby mid-game. |
| `clear` / `cls` | Wipes the terminal screen and redraws only the current board. |
| `pause` / `save` | Saves your exact match state to a local `.json` file and exits cleanly so you can resume later. |
| `resign` | Forfeit the current match and return to the main menu. |

---

## Security & File Recovery

PLG includes a built-in integrity check. Every time you launch the hub, it verifies that all core files match NoSignal's original release. If a file is tampered with (for example, someone editing a script to give themselves infinite chips), the game refuses to boot and flags the modified file.

If you accidentally corrupt or edit a file and want to restore a clean copy:
1. When the integrity check fails, it will prompt you to revert.
2. Type `y` to view the backup archives stored in `utils/versions`.
3. Select a clean backup ZIP from the list. PLG will automatically extract it, restore the signatures, and relaunch.

---

## Peer-to-Peer Updates

PLG can pull updates directly from another machine running `utils/repo_host.py` (main menu option **`4`**), and `utils/install.py` can bootstrap a fresh copy the same way over an IP address.

* **Only update from people you personally trust.** An update executes code transferred from another PC. Because the integrity check re-signs newly installed files, a malicious update will pass verification.
* If you aren't sure who is hosting an update, skip it. PLG works completely offline without ever needing updates.
* NoSignal is not responsible for third-party modifications. Your acceptance of this disclaimer is stored in `consent.json` (delete that file if you want to reset your choice).

---

## Troubleshooting

* **LAN won't connect:** Make sure both PCs are on the exact same network and that Windows Firewall isn't blocking Python. If the network blocks local traffic entirely, use **Bluetooth** mode instead.
* **Bluetooth won't connect:** Confirm both PCs show as *Paired* in Windows Bluetooth settings first, and make sure the host is already sitting on the `"waiting for player(s) to join..."` screen before the client hits Join.
* **Weird colors in Signal Lost:** Older IDE consoles (like IDLE or basic Spyder consoles) sometimes struggle with ANSI escape codes. Run `manager.py` inside **Windows Terminal** or **VS Code's integrated terminal** for the full color HUD.
* **`INTEGRITY CHECK FAILED` on startup:** A file was modified or corrupted. Follow the steps under **Security & File Recovery** above to roll back to a clean backup.
* **Progress isn't saving:** If you are running PLG from a read-only directory without write permissions, local save files cannot be created. You can still play normally, though matches will need to be finished in one session.
