import psutil
import time
import json
import os
from datetime import datetime
import threading
import pystray
from PIL import Image, ImageDraw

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


# Temp icon
def create_icon():
    # Simple tray icon (a small circle)
    img = Image.new("RGB", (64, 64), color=(0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((16, 16, 48, 48), fill=(0, 200, 0))
    return img

def tracker_loop(stop_event):
    games = load_library()
    exe_to_game = {info["exe"].lower(): name for name, info in games.items() if "exe" in info}
    playtime_log = load_playtime()
    running_games = {}

    while not stop_event.is_set():
        current_procs = {p.info["name"].lower() for p in psutil.process_iter(["name"]) if p.info["name"]}

        # New launches
        for exe, game in exe_to_game.items():
            if exe in current_procs and game not in running_games:
                running_games[game] = datetime.now()
                log_event("launch", game)

        # Closed games
        for game in list(running_games.keys()):
            exe = [k for k, v in exe_to_game.items() if v == game][0]
            if exe not in current_procs:
                start_time = running_games.pop(game)
                end_time = datetime.now()
                log_event("exit", game)

                if game not in playtime_log:
                    playtime_log[game] = []
                playtime_log[game].append({
                    "start": start_time.strftime("%Y-%m-%d %H:%M:%S"),
                    "end": end_time.strftime("%Y-%m-%d %H:%M:%S")
                })
                save_playtime(playtime_log)

        time.sleep(2)

def run_tray():
    stop_event = threading.Event()

    def on_quit(icon, item):
        stop_event.set()
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Quit Tracker", on_quit)
    )

    icon = pystray.Icon("tracker", create_icon(), "Game Tracker", menu) # Temp icon in create icon, should change

    # Run tracker in background thread
    threading.Thread(target=tracker_loop, args=(stop_event,), daemon=True).start()
    icon.run()

if __name__ == "__main__":
    run_tray()
