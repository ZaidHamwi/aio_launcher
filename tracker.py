import psutil
import time
import json
from datetime import datetime

# Load games from library.json
with open("library.json", "r") as f:
    games = json.load(f)

# Map exe names to game names
exe_to_game = {game["exe"].lower(): game["name"] for game in games}

running_games = set()

def log_event(event, game):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {event.upper()} - {game}")

while True:
    current_procs = {p.info["name"].lower() for p in psutil.process_iter(["name"]) if p.info["name"]}

    # Check for newly started games
    for exe, game in exe_to_game.items():
        if exe in current_procs and game not in running_games:
            running_games.add(game)
            log_event("launch", game)

    # Check for closed games
    for game in list(running_games):
        exe = [k for k, v in exe_to_game.items() if v == game][0]
        if exe not in current_procs:
            running_games.remove(game)
            log_event("exit", game)

    time.sleep(2)  # check every 2 seconds
