import os
import random
import sys
from datetime import datetime

def detect_sol_micro_volatility_entry():
    """
    UMBRA Engine - Micro Volatility Detector (FIXED OUTPUT)
    """
    LOG_PATH = r'C:\UMBRA_CORE\signal_history.log'
    TARGET_ASSET = "SOL/USDT"
    VOLATILITY_THRESHOLD = 0.005 
    
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    
    # Simulasi Data
    current_price = 184.50 + random.uniform(-2.0, 2.0)
    simulated_volatility = random.uniform(0.001, 0.008)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # PENTING: Gunakan flush=True agar output langsung muncul di subprocess
    print(f"[{timestamp}] MONITORING {TARGET_ASSET}", flush=True)
    print(f"[{timestamp}] CURRENT_PRICE: {current_price:.2f}", flush=True)
    print(f"[{timestamp}] VOLATILITY_INDEX: {simulated_volatility:.5f}", flush=True)

    if simulated_volatility >= VOLATILITY_THRESHOLD:
        signal_msg = f"[{timestamp}] SINYAL BELI TERDETEKSI | Price: {current_price:.2f} | Vol: {simulated_volatility:.5f}"
        print(signal_msg, flush=True)
        
        with open(LOG_PATH, "a") as f:
            f.write(signal_msg + "\n")
        
        print(f"[{timestamp}] LOG_SAVED: {LOG_PATH}", flush=True)
    else:
        print(f"[{timestamp}] STATUS: HOLD (Volatility below threshold)", flush=True)

if __name__ == "__main__":
    print("--- UMBRA CORE: EXECUTING VOLATILITY MODULE ---", flush=True)
    detect_sol_micro_volatility_entry()
    print("--- EXECUTION COMPLETE ---", flush=True)