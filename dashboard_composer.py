import os
import time
import requests

# --- CONFIG ---
PATH = "C:/UMBRA_CORE"
OUTPUT_FILE = "C:/UMBRA_CORE/DASHBOARD_SUMMARY.txt"

def compose():
    summary = f"🌑 UMBRA EXECUTIVE SUMMARY\n"
    summary += f"Timestamp: {time.strftime('%H:%M | %d/%m/%Y')}\n"
    summary += "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

    # 1. Ambil Data Harga
    try:
        with open(os.path.join(PATH, "solana_price.txt"), 'r') as f:
            price_data = f.read().splitlines()
            # Ambil baris harga (biasanya baris ke-2)
            summary += f"📊 MARKET:\n{price_data[1] if len(price_data)>1 else 'Data Pending'}\n\n"
    except: summary += "📊 MARKET: Offline\n\n"

    # 2. Ambil Data Wallet (SOL)
    try:
        with open(os.path.join(PATH, "wallet_balance.txt"), 'r') as f:
            wallet_data = f.read().splitlines()
            summary += f"💳 NATIVE ASSET:\n{wallet_data[1] if len(wallet_data)>1 else 'Data Pending'}\n\n"
    except: summary += "💳 NATIVE ASSET: Offline\n\n"

    # 3. Ambil Data Airdrop/Token (JitoSOL, dll)
    try:
        with open(os.path.join(PATH, "airdrop_status.txt"), 'r') as f:
            airdrop_data = f.read().splitlines()
            # Ambil semua token yang terdeteksi (skip header)
            tokens = "\n".join(airdrop_data[1:]) if len(airdrop_data)>1 else "No tokens detected"
            summary += f"🎁 INVESTMENT/AIRDROP:\n{tokens}\n\n"
    except: summary += "🎁 INVESTMENT: No data\n\n"

    summary += "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    summary += "STATUS: ALL SYSTEMS OPERATIONAL"

    # Simpan ke file agar Sentinel mengirimkannya ke Telegram
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(summary)
    print(f"[*] Dashboard Updated at {time.strftime('%H:%M:%S')}")

# 4. Ambil Data Profit (Jika ada trade aktif)
    try:
        with open(os.path.join(PATH, "trade_exit.txt"), 'r') as f:
            exit_data = f.read()
            summary += f"🚨 TRADE ALERT:\n{exit_data}\n\n"
    except: pass

if __name__ == "__main__":
    while True:
        compose()
        # Update setiap 1 jam (3600 detik) agar tidak spamming
        time.sleep(3600)