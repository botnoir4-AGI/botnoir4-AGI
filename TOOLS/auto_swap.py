import json
import requests
from solders.keypair import Keypair
import base58

# --- CONFIG ---
PRIVATE_KEY_B58 = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE" # Jangan sebar file ini!
RPC_URL = "https://api.mainnet-beta.solana.com"
SOL_MINT = "So11111111111111111111111111111111111111112"
AMOUNT_SOL = 0.02 # Jumlah eksekusi

def execute_swap(target_mint):
    keypair = Keypair.from_base58_string(PRIVATE_KEY_B58)
    amount_lamports = int(AMOUNT_SOL * 10**9)
    
    # 1. Get Quote dari Jupiter
    quote_url = f"https://quote-api.jup.ag/v6/quote?inputMint={SOL_MINT}&outputMint={target_mint}&amount={amount_lamports}&slippageBps=100"
    quote = requests.get(quote_url).json()
    
    if "outAmount" not in quote:
        print("[!] Gagal mendapatkan Quote.")
        return

    # 2. Get Swap Transaction
    swap_data = requests.post("https://quote-api.jup.ag/v6/swap", json={
        "quoteResponse": quote,
        "userPublicKey": str(keypair.pubkey()),
        "wrapAndUnwrapSol": True
    }).json()

    # 3. Disini kita akan buat file perintah untuk dieksekusi Manual via Link 
    # atau kamu bisa lanjut ke signing transaction (Butuh solders/solana-py).
    swap_link = f"https://jup.ag/swap/SOL-{target_mint}"
    print(f"[*] TRANSAKSI SIAP: {swap_link}")
    
    with open("C:/UMBRA_CORE/trade_execution.txt", "w") as f:
        f.write(f"SIAP EKSEKUSI 0.02 SOL ke {target_mint[:6]}\nLink: {swap_link}")

if __name__ == "__main__":
    target = input("Masukkan Alamat Token Tujuan: ")
    execute_swap(target)