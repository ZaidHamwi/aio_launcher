import json
import os
import subprocess

def load_library(filename="library.json"):
    with open(filename, "r") as f:
        return json.load(f)

def launch_game(command):
    if command.endswith(".exe"):
        subprocess.Popen(command)  # launch exe directly
    else:
        os.startfile(command)  # steam:// or epic:// gets handled by OS

def main():
    library = load_library()

    # for demo only (for without ui)
    print("Game Launcher\n")
    for i, game in enumerate(library.keys(), start=1):
        print(f"{i}. {game}")

    choice = input("\nPick a game number: ")
    try:
        choice = int(choice) - 1
        game_name = list(library.keys())[choice]
        command = library[game_name]["launch"]
        print(f"\nLaunching {game_name}...")
        launch_game(command)
    except (ValueError, IndexError) as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
