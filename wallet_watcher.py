import requests
import time
import os

# --- CONFIG ---
WALLET_ADDRESS = "H6agkz44iLJFKU15FSKBGpX3kweoupy6yLNTvD3WcKx8"
FILE_PATH = "C:/UMBRA_CORE/wallet_balance.txt"

# Daftar RPC Cadangan (Jika satu mati, pindah ke yang lain)
RPC_ENDPOINTS = [
    "https://api.mainnet-beta.solana.com",
    "https://solana-mainnet.rpc.extrnode.com",
    "https://api.blockchain.com/v1/nodes/solana-mainnet"
]

def get_sol_balance():
    payload = {
        "jsonrpc": "2.0", "id": 1,
        "method": "getBalance", "params": [WALLET_ADDRESS]
    }
    
    for url in RPC_ENDPOINTS:
        try:
            print(f"[*] Trying RPC: {url}")
            r = requests.post(url, json=payload, timeout=10)
            if r.status_code == 200:
                res = r.json()
                balance_lamports = res.get('result', {}).get('value', 0)
                balance_sol = balance_lamports / 1000000000
                
                content = f"Aset: SOLANA (WALLET)\nSaldo: {balance_sol:.4f} SOL\nStatus: Verified On-Chain\nTime: {time.strftime('%H:%M:%S')}"
                
                with open(FILE_PATH, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"[SUCCESS] Wallet Balance: {balance_sol} SOL")
                return # Berhasil, keluar dari loop
        except Exception as e:
            print(f"[!] RPC Failed: {url}")
            continue
    
    print("[!!!] SEMUA RPC GAGAL. Cek koneksi internet NUC kamu.")

if __name__ == "__main__":
    while True:
        get_sol_balance()
        time.sleep(300)