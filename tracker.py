import psutil
import time
import json
import os
from datetime import datetime

# Ensure archive folder exists
os.makedirs("archive", exist_ok=True)
log_file = "archive/playtime.json"

# Load library
def load_library(filename="library.json"):
    with open(filename, "r") as f:
        return json.load(f)

# Load existing playtime log or create new
def load_playtime(filename=log_file):
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            return json.load(f)
    else:
        return {}  # format: { "Game Name": [ { "start": "...", "end": "..." }, ... ] }

def get_total_playtime(playtime_log):
    totals = {}
    for game, sessions in playtime_log.items():
        total_seconds = 0
        for s in sessions:
            start = datetime.strptime(s["start"], "%Y-%m-%d %H:%M:%S")
            end = datetime.strptime(s["end"], "%Y-%m-%d %H:%M:%S")
            total_seconds += (end - start).total_seconds()
        totals[game] = total_seconds / 60  # minutes
    return totals

def log_event(event, game):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {event.upper()} - {game}")

def save_playtime(playtime_log):
    with open(log_file, "w") as f:
        json.dump(playtime_log, f, indent=4)

def run_tracker():
    games = load_library()
    # Map exe → game name

    exe_to_game = {info["exe"].lower(): name for name, info in games.items() if "exe" in info}

    playtime_log = load_playtime()

    running_games = {}  # game_name -> start_time

    # Show playtime now
    totals = get_total_playtime(playtime_log)
    for game, mins in totals.items():
        print(f"{game}: {mins:.1f} minutes total")

    try:
        while True:
            current_procs = {p.info["name"].lower() for p in psutil.process_iter(["name"]) if p.info["name"]}

            # Check new launches
            for exe, game in exe_to_game.items():
                if exe in current_procs and game not in running_games:
                    running_games[game] = datetime.now()
                    log_event("launch", game)

            # Check for closed games
            for game in list(running_games.keys()):
                exe = [k for k, v in exe_to_game.items() if v == game][0]
                if exe not in current_procs:
                    start_time = running_games.pop(game)
                    end_time = datetime.now()
                    log_event("exit", game)

                    # Record in playtime log
                    if game not in playtime_log:
                        playtime_log[game] = []
                    playtime_log[game].append({
                        "start": start_time.strftime("%Y-%m-%d %H:%M:%S"),
                        "end": end_time.strftime("%Y-%m-%d %H:%M:%S")
                    })
                    save_playtime(playtime_log)

            time.sleep(5)

    except KeyboardInterrupt:
        print("\nTracker stopped by user")
        save_playtime(playtime_log)

run_tracker()
