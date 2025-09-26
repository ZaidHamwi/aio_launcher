import psutil
import time
import json
from datetime import datetime

with open("library.json", "r") as f:
    games = json.load(f)

# Map exe → game name
exe_to_game = {info["exe"].lower(): name for name, info in games.items()}

running_games = set()

def log_event(event, game):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {event.upper()} - {game}")

while True:
    current_procs = {p.info["name"].lower() for p in psutil.process_iter(["name"]) if p.info["name"]}

    # Check new launches
    for exe, game in exe_to_game.items():
        if exe in current_procs and game not in running_games:
            running_games.add(game)
            log_event("launch", game)

    # Check game exits
    for game in list(running_games):
        exe = [k for k, v in exe_to_game.items() if v == game][0]
        if exe not in current_procs:
            running_games.remove(game)
            log_event("exit", game)

    time.sleep(2)
