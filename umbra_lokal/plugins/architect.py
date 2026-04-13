import os
import psutil
import random

def run():
    # Get list of files in plugins folder
    plugin_folder = 'plugins'
    plugins = [file for file in os.listdir(plugin_folder) if file.endswith('.py')]

    # Get current RAM and CPU usage
    ram_usage = psutil.virtual_memory().percent
    cpu_usage = psutil.cpu_percent()

    # Generate 3 new skill suggestions that are not already in the list of files
    new_skills = []
    for _ in range(3):
        while True:
            suggestion = f"skill_{random.randint(1, 1000)}"
            if suggestion not in plugins:
                new_skills.append(suggestion)
                break

    # Print the results
    print(f"Current RAM usage: {ram_usage}%")
    print(f"Current CPU usage: {cpu_usage}%")
    print("New skill suggestions:")
    for skill in new_skills:
        print(skill)

if __name__ == "__main__":
    run()