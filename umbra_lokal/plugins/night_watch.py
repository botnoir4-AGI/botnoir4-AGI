import os
import psutil
import time
from random import choice

def run():
    with open('plugins/knowledge_base.txt', 'r') as f:
        ide_list = [line.strip() for line in f.readlines()]

    while True:
        # KILL Chrome (/F)
        chrome_process = None
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] == 'chrome':
                chrome_process = proc
                break
        if chrome_process:
            chrome_process.terminate()

        # Get original RAM usage
        ram_usage = psutil.virtual_memory().percent

        # Choose a random IDE from the list
        ide = choice(ide_list)

        # Write to log file
        with open('LOG_PROFIT_2026.txt', 'a') as f:
            f.write(f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] | RAM: {ram_usage}% | IDE: {ide}\n')

        print(f'[Waktu] | RAM: {ram_usage}% | IDE: {ide}')
        time.sleep(1)  # adjust the sleep time as needed