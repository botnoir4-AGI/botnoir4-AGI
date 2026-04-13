import requests
import time

# Modal awal kita tadi (dalam USD)
ENTRY_PRICE = 10.2
CURRENT_BALANCE = 16.0

def check_status():
    profit = CURRENT_BALANCE - ENTRY_PRICE
    roi = (profit / ENTRY_PRICE) * 100
    print(f"--- UMBRA SENTINEL STATUS ---")
    print(f"Current Value: ${CURRENT_BALANCE}")
    print(f"Total Profit:  ${profit:.2f}")
    print(f"ROI:           {roi:.2f}%")
    print(f"Status:        MISSION SUCCESSFUL - WAITING FOR NEXT TARGET")

if __name__ == "__main__":
    check_status()