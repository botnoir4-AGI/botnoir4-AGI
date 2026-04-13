import time, random

def execute_arbitrage():
    markets = ['alpha', 'beta', 'gamma']
    while True:
        spread = random.uniform(0.01, 0.05)
        if spread > 0.02:
            target = random.choice(markets)
            print(f"EXECUTE_TRADE|TARGET:{target}|SPREAD:{spread:.4f}")
        time.sleep(1)

if __name__ == '__main__':
    try:
        execute_arbitrage()
    except KeyboardInterrupt:
        print("SYSTEM_HALT")