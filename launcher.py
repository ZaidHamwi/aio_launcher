import json
import os
import subprocess

def load_library(filename="library.json"):
    with open(filename, "r") as f:
        return json.load(f)

def launch_game(command):
    # If it's a steam:// or epic:// URI → open with start
    if command.startswith(("steam://", "com.epicgames.launcher://")):
        os.system(f'start "" "{command}"')
    else:
        # Otherwise assume it's an .exe path
        subprocess.Popen(command, shell=True)

def main():
    library = load_library()

    print("Game Launcher\n")
    for i, game in enumerate(library.keys(), start=1):
        print(f"{i}. {game}")

    choice = input("\nPick a game number: ")
    try:
        choice = int(choice) - 1
        game_name = list(library.keys())[choice]
        command = library[game_name]
        print(f"\nLaunching {game_name}...")
        launch_game(command)
    except (ValueError, IndexError) as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
