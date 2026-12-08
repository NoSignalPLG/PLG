PLG (PYTHON LAN GAMES)
by NoSignal
========================================================================

No internet. No accounts. No servers. No admin rights.

(Yes, it is still called Python LAN Games even though almost everyone
plays over Bluetooth or solo now. LAN play was the original idea and the
name just stuck.)

Made by NoSignal, PLG is a folder of terminal games built on plain
Python 3. You do not install anything and you do not need admin access.
Just drop the folder on a PC and run it.

GROUND RULE: Only play this after you finish your CS lab work. Do not run
this during actual classes.

Before you can play, the game asks you to agree to a short pledge:
  - I will finish my tasks before I play.
  - I will not play during evaluations (practicals, vivas, tests).
  - I won't use this to skip work or mess with someone else's PC.
  - I will not modify the code.
If you agree, you play. If not, the game closes.


THE MISSION
------------------------------------------------------------------------
School lab PCs block everything. Game sites are dead, launchers will not
install, and half the time the network is locked down anyway.

That said, do not overuse this at all. Playing too much will hurt your
own studies, and if people start abusing it, teachers will be forced to
ban the apps and wipe them off the systems, and honestly I would agree
with them. So the power and the responsibility are in your hands. Have
a little fun after you finish your work, just do not ruin it for
everyone and get it banned.

The goal is simple. Get PLG onto every PC in every school lab we can,
purely peer to peer. No cloud drives or websites that can get blocked,
just passing the folder straight from one desk to the next.

HOW TO PASS IT AROUND:
  Do NOT just right-click the folder and compress it to a ZIP. It will
  create a folder inside a folder and break the game for your friend.

  Instead, use the built-in packager:
  1. Open the game and go to the main menu.
  2. Select "6. Package for Sharing".
  3. The game will generate a clean file called "PLG_Shareable.zip".
  
  Send that zip file to your friend using Windows Nearby Sharing. 
  If their PC does not pop up in Nearby Sharing, have them switch it 
  to "Everyone nearby" in Windows Settings under System > Nearby sharing.


HOW TO LAUNCH IT
------------------------------------------------------------------------
First, try just double clicking manager.py. On some lab 
PCs that will pop it straight open.

If nothing happens (or the window flashes and closes), open an IDE and
run the file from there:
  * Spyder (usually the school default): Open Spyder, open manager.py,
    and hit Run (F5).
  * VS Code: Open the PLG folder, open manager.py, and hit Run.
  * IDLE, PyCharm, or Thonny: Open manager.py and hit Run.

Just make sure all the files stay together in the same folder so the
game can actually find the modules.


WHAT IS INSIDE
------------------------------------------------------------------------
Signal Lost (signal_lost.py)
  NoSignal's solo sci fi survival roguelike set on a dying deep space
  ship, the USCSS Acheron. Pick a class, hack locked terminals, manage
  your oxygen and suit battery, craft gear out of scrap, and fight your
  way up 6 decks to the escape pods before the reactor melts down.

10 Multiplayer and Bot Games
  1. Tic Tac Toe      : 2P or solo vs a bot.
  2. Connect Four     : 2P or vs a bot that blocks traps.
  3. Chess            : Full rules (castling, en passant, promotion)
                        plus 3 bot difficulties.
  4. Russian Roulette : 2 or more players or bots with custom cylinder
                        sizes.
                        HEADS UP: Getting eliminated will shut down the
                        PC you are playing on. This is the intended
                        behavior. Enable SAFE_MODE in roulette.py before
                        playing if you do not want that to happen.
                        No self harm or real world danger is endorsed.
                        NoSignal is not responsible for lost work.
  5. Wordle           : Solo 6 guess mode, or take turns setting secret
                        5 letter words for everyone else to guess.
  6. Dots and Boxes   : 2 or more players or a bot on 3x3 to 6x6 grids.
  7. Battleship       : Classic 8x8 grids. Saves each player's ship
                        layout on their own PC so nobody can peek at the
                        save file.
  8. Blackjack        : Multi seat table with fake chip stacks that save
                        between sessions.
                        HEADS UP: You will be asked to pledge that you
                        will not use this to gamble with real money or
                        anything of value. No gambling is endorsed here.
  9. UNO              : 2 to 6 players or bots. Remember to type "uno" on
                        your second to last card or you draw 5.
  10. Mafia           : 4 to 12 players or bots. Live day chat, secret
                        night roles (Mafia, Doctor, Detective, Jester),
                        and town voting.


SECURITY & REVERTS
------------------------------------------------------------------------
PLG has a built-in tamper check. When you launch the game, it verifies
that all the files are exactly as NoSignal wrote them. If someone edits
the code to cheat (like giving themselves infinite chips), the game will
refuse to start and tell you which file was changed.

If you accidentally break the game or modify a file and want to fix it,
do not panic. PLG has a built-in recovery system:
  1. When the tamper check fails, it will ask if you want to revert.
  2. Say "y", and it will list the backup zips inside the 
     "utils/versions" folder.
  3. Pick the clean backup zip from the list.

This will automatically restore the game to its original state, repair
the tamper check, and relaunch.


UPDATES (READ THIS FIRST)
------------------------------------------------------------------------
PLG can fetch an update from another PC running utils/repo_host.py
(main menu option 4), and utils/install.py can install a copy the same
way. Both connect to whichever IP address you type in.

  - Only update or install from someone you personally know and trust.
  - An update runs code that came from another PC. PLG cannot check
    whether it is safe: the tamper check re-signs whatever gets
    installed, so a bad update will look perfectly clean.
  - If you are unsure who is hosting it, do not use it. The game
    works fine without ever updating.
  - NoSignal is not responsible for what a downloaded update does.
    This disclaimer is shown at the top every time you update. You are
    only asked to agree once: PLG remembers your answer in consent.json
    (delete that file to be asked again).


PLAYING WITH FRIENDS (USE BLUETOOTH)
------------------------------------------------------------------------
Always use Bluetooth for multiplayer. School WiFi and Ethernet almost
always block local connections between PCs, and firewall popups ask for
admin passwords. Bluetooth skips all of that.

Pair once:
  On both PCs, open Windows Settings > Bluetooth and devices, turn
  Bluetooth on, and pair the two computers together.

Host a room:
  Pick "1. Host a Game" then "Bluetooth", hit Enter for the default
  channel (4), and read out the Bluetooth MAC address and Channel on
  your screen.

Join a room:
  Pick "2. Join a Game" then "Bluetooth", type the host's MAC address
  and Channel, and you are in.


HANDY IN GAME COMMANDS
------------------------------------------------------------------------
  say <message>   Send a chat message to the lobby mid game.
  clear / cls     Wipes the screen clean and redraws just the
                  current board.
  pause / save    Saves your exact match to a local .json file and quits
                  so you can close the window fast and pick it back up
                  later.
  resign          Forfeit the current match and head back to the menu.


QUICK FIXES
------------------------------------------------------------------------
* Bluetooth will not connect: Double check that both PCs say Paired in
  Windows Bluetooth settings first, and make sure the host is already on
  the "waiting for player(s) to join..." screen before you hit Join.
* Signal Lost colors look weird in Spyder or IDLE: Basic IDE consoles
  sometimes struggle with ANSI colors. If you want the full color HUD in
  Signal Lost, run it in VS Code's terminal or Windows Terminal.
* The game says "INTEGRITY CHECK FAILED": Someone has edited the code, or
  a file got corrupted. See the "SECURITY & REVERTS" section above to
  restore a clean copy.
* Saves are not sticking: If you are on a lab PC where you do not have
  write access, the game cannot create the save files. You can still
  play, but you will have to finish your match in one sitting.
* Need the full rules? Open the game and pick "5. Game Manual" (or read
  manual.py) for every rule, shortcut, and detail.


------------------------------------------------------------------------
Built by NoSignal. Finish your lab work first, then pass it on.