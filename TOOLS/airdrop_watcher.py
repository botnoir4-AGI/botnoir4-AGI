import requests
import time
import os

# --- CONFIG ---
WALLET_ADDRESS = "H6agkz44iLJFKU15FSKBGpX3kweoupy6yLNTvD3WcKx8"
FILE_PATH = "C:/UMBRA_CORE/airdrop_status.txt"
RPC_URL = "https://api.mainnet-beta.solana.com"

def check_airdrops():
    payload = {
        "jsonrpc": "2.0", "id": 1,
        "method": "getTokenAccountsByOwner",
        "params": [
            WALLET_ADDRESS,
            {"programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"},
            {"encoding": "jsonParsed"}
        ]
    }
    
    try:
        r = requests.post(RPC_URL, json=payload, timeout=15)
        if r.status_code == 200:
            data = r.json()
            accounts = data.get('result', {}).get('value', [])
            
            found_tokens = []
            for acc in accounts:
                info = acc['account']['data']['parsed']['info']
                mint = info['mint']
                amount = info['tokenAmount']['uiAmount']
                
                if amount > 0:
                    # Identifikasi JitoSOL (Mint: J1t...)
                    name = "Unknown Token"
                    if mint == "J1tG8ow1Fv9Pgy1jzDxuS9zMcNTfcK7At6BfJ261r7f": name = "JitoSOL"
                    
                    found_tokens.append(f"{name}: {amount} (Mint: {mint[:4]}...)")
            
            if found_tokens:
                content = "=== AIRDROP/TOKEN RADAR ===\n" + "\n".join(found_tokens)
                content += f"\nLast Check: {time.strftime('%H:%M:%S')}"
                with open(FILE_PATH, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"[*] Radar Active: {len(found_tokens)} Token Terdeteksi.")
            else:
                print("[*] Radar Clear: Belum ada token baru.")
        else:
            print(f"[!] RPC Error: {r.status_code}")
    except Exception as e:
        print(f"[!] Radar Connection Failed: {e}")

if __name__ == "__main__":
    while True:
        check_airdrops()
        time.sleep(600) # Cek tiap 10 menit