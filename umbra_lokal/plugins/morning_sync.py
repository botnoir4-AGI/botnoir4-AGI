import re
import os

def run():
    # Read log file
    with open('LOG_PROFIT_2026.txt', 'r') as f:
        log = f.read()

    # Extract RAM usage information
    ram_usage = re.findall(r'RAM: (\d+%)', log)

    # Find the most critical time based on RAM usage
    max_ram_usage = max(map(int, ram_usage))
    critical_time = [t for t, u in zip(log.splitlines(), ram_usage) if int(u[:-1]) == max_ram_usage][0]

    # Send prompt to UMBRA GHOST-SHELL (Ollama)
    prompt = f'Berdasarkan log semalam, jam berapa RAM paling kritis? Berikan satu perintah CMD untuk mitigasi otomatis agar mining tetap stabil pagi ini.\n{critical_time}'

    # Save the strategy to 'STRATEGY_0101.txt'
    with open('STRATEGY_0101.txt', 'w') as f:
        f.write(prompt)

if __name__ == '__main__':
    run()