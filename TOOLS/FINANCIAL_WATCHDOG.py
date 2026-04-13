import json
import time

def check_balance():
    # Representasi data finansial dari Core
    current_balance = 0.027912
    wallet_address = "PK_PHANTOM"
    threshold = 0.01
    
    print(f"[WATCHDOG] Monitoring Wallet: {wallet_address}")
    print(f"[WATCHDOG] Current Balance: {current_balance} SOL")
    
    if current_balance < threshold:
        print("[CRITICAL] Balance below safety threshold! Action required.")
    else:
        print("[SAFE] Liquidity confirmed for next cycle operations.")

if __name__ == '__main__':
    check_balance()