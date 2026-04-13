import base58, requests, json, time, socket
from solders.keypair import Keypair
from solana.rpc.api import Client
from solders.transaction import VersionedTransaction

# --- DNS RESOLVER MANUAL (BYPASS WINDOWS DNS) ---
def get_ip_manually(domain):
    # Kita gunakan IP Jupiter yang sudah terverifikasi: 104.26.11.233
    if "jup.ag" in domain:
        return "104.26.11.233"
    return socket.gethostbyname(domain)

# Injeksi Logika ke Network Layer
from urllib3.util import connection
_orig_getaddrinfo = connection.getaddrinfo
def patched_getaddrinfo(host, *args, **kwargs):
    if host == 'quote-api.jup.ag':
        return _orig_getaddrinfo('104.26.11.233', *args, **kwargs)
    return _orig_getaddrinfo(host, *args, **kwargs)
connection.getaddrinfo = patched_getaddrinfo

# --- CONFIG ---
PRIVATE_KEY = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"
HELIUS_KEY = "02781f66-f63f-4846-a6bc-4f012c85e6d8"
RPC_URL = f"https://mainnet.helius-rpc.com/?api-key={HELIUS_KEY}"
client = Client(RPC_URL)

def execute_finality(target_mint, amount_sol=0.02):
    try:
        sender = Keypair.from_base58_string(PRIVATE_KEY)
        lamports = int(amount_sol * 10**9)
        
        print(f"[*] DNS INJECTION ACTIVE. Target: {target_mint}")
        
        # 1. GET QUOTE
        print("[*] Tahap 1: Forced Handshake via 104.26.11.233...")
        url = f"https://quote-api.jup.ag/v6/quote?inputMint=So11111111111111111111111111111111111111112&outputMint={target_mint}&amount={lamports}&slippageBps=100"
        
        headers = {"Host": "quote-api.jup.ag", "User-Agent": "Mozilla/5.0"}
        
        # Kita pakai session agar SSL SNI tetap terjaga dan tidak kena 530
        session = requests.Session()
        r_quote = session.get(url, headers=headers, timeout=30)
        r_quote.raise_for_status()
        quote = r_quote.json()
        print(f"[+] Quote Berhasil! Out: {quote['outAmount']}")

        # 2. GET SWAP
        print("[*] Tahap 2: Menyiapkan Transaksi...")
        r_swap = session.post("https://quote-api.jup.ag/v6/swap", json={
            "quoteResponse": quote,
            "userPublicKey": str(sender.pubkey()),
            "wrapAndUnwrapSol": True,
            "prioritizationFeeLamports": 300000
        }, headers=headers)
        swap_res = r_swap.json()

        # 3. SIGN & SEND
        print("[*] Tahap 3: Finalisasi via Helius VIP...")
        raw_tx = base58.b58decode(swap_res['swapTransaction'])
        tx = VersionedTransaction.from_bytes(raw_tx)
        signature = sender.sign_message(tx.message)
        signed_tx = VersionedTransaction.populate(tx.message, [signature])
        
        res = client.send_raw_transaction(bytes(signed_tx))
        print(f"\n🚀 [BOOM] FINALITAS TERCAPAI: https://solscan.io/tx/{res.value}")

    except Exception as e:
        print(f"\n[!] ERROR KRITIS: {e}")

if __name__ == "__main__":
    target = input("MASUKKAN MINT ADDRESS: ")
    execute_finality(target.strip())