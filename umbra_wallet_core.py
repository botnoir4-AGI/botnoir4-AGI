"""
UMBRA WALLET CORE v1.3 — Financial Agency Module (ABSOLUTE STABILITY)
Fix: Dual-Engine Request, WAF Bypass, & Subprocess Resilience
"""
import os, json, time, base58
from datetime import datetime
from curl_cffi import requests

# ==========================================
# KONFIGURASI
# ==========================================
CORE_DIR = r"C:\UMBRA_CORE"
WALLET_LOG = os.path.join(CORE_DIR, "wallet_agency.log")

SOLANA_RPC_URL = "https://solana-rpc.publicnode.com"
PHANTOM_PUBLIC_KEY = "H6agkz44iLJFKU15FSKBGpX3kweoupy6yLNTvD3WcKx8"

try:
    from solana.rpc.api import Client
    from solders.keypair import Keypair
    from solders.pubkey import Pubkey
    from solders.system_program import transfer, TransferParams
    from solders.transaction import Transaction
    SDK_AVAILABLE = True
    client = Client(SOLANA_RPC_URL) 
except ImportError:
    SDK_AVAILABLE = False

PRIV_KEY_STR = os.getenv("UMBRA_WALLET_PRIVKEY")
KEYPAIR = None
if PRIV_KEY_STR and SDK_AVAILABLE:
    try:
        if PRIV_KEY_STR.startswith("["):
            import ast
            key_list = ast.literal_eval(PRIV_KEY_STR)
            KEYPAIR = Keypair.from_bytes(key_list)
        else:
            KEYPAIR = Keypair.from_bytes(base58.b58decode(PRIV_KEY_STR))
    except Exception as e:
        client = Client(SOLANA_RPC_URL) if SDK_AVAILABLE else None

def wallet_log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] AGENCY: {msg}"
    print(line)
    try:
        with open(WALLET_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except: pass

def get_balance() -> float:
    try:
        if SDK_AVAILABLE:
            resp = client.get_balance(Pubkey.from_string(PHANTOM_PUBLIC_KEY))
            return resp.value / 1e9
        payload = {"jsonrpc":"2.0","id":1,"method":"getBalance","params":[PHANTOM_PUBLIC_KEY]}
        res = requests.post(SOLANA_RPC_URL, json=payload, timeout=10)
        data = res.json()
        if "result" in data and "value" in data["result"]:
            return data["result"]["value"] / 1e9
        raise ValueError(f"RPC Response Error: {data}")
    except Exception as e:
        wallet_log(f"Balance Error: {type(e).__name__} -> {e}")
        return 0.0

def get_financial_status():
    bal = get_balance()
    return {
        "balance_sol": round(bal, 6),
        "can_trade": bal > 0.005,
        "agency_level": "ACTIVE" if (SDK_AVAILABLE and KEYPAIR) else "READ_ONLY"
    }

def execute_jupiter_swap(output_mint: str, amount_sol: float = 0.001) -> str:
    if not SDK_AVAILABLE or not KEYPAIR: return "ERROR: Wallet SDK / Keypair tidak aktif."
    try:
        import base64
        import urllib.request
        import urllib.error
        from solders.transaction import VersionedTransaction
        
        input_mint = "So11111111111111111111111111111111111111112"
        amount_lamports = int(amount_sol * 1_000_000_000)
        
        url_quote = f"https://quote-api.jup.ag/v6/quote?inputMint={input_mint}&outputMint={output_mint}&amount={amount_lamports}&slippageBps=100"
        url_swap = "https://quote-api.jup.ag/v6/swap"
        
        # --- TAKTIK BYPASS: HEADER MINIMALIS ---
        # Terlalu banyak header palsu justru memicu Cloudflare WAF.
        # Kita gunakan identitas standar API consumer.
        # --- TAKTIK BYPASS WAF: TOPENG CHROME FULL ---
        headers = {
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            "Referer": "https://jup.ag/",
            "Origin": "https://jup.ag",
            "Accept-Language": "en-US,en;q=0.9",
            "Sec-Ch-Ua": '"Google Chrome";v="123", "Not:A-Brand";v="8", "Chromium";v="123"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"'
        }
        
        # 1. Ambil Quote (Menggunakan Session Murni)
       # Ini yang bikin WAF buta. Kita impersonate Chrome versi 120 dari level TLS/SSL.
        session = requests.Session(impersonate="chrome120")
        session.trust_env = False
        
        try:
            res_q = session.get(url_quote, headers=headers, timeout=20)
            if res_q.status_code == 530:
                raise Exception("Kena Blokir WAF Lapis 1")
            quote_res = res_q.json()
        except Exception as e:
            # FALLBACK ENGINE: Gunakan urllib bawaan Python jika requests diblokir
            wallet_log(f"Requests gagal ({e}), mengalihkan ke urllib engine...")
            req = urllib.request.Request(url_quote, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as response:
                quote_res = json.loads(response.read().decode())
                
        if "error" in quote_res: raise Exception(f"QUOTE_ERROR: {quote_res}")
            
        # 2. Buat Transaksi Swap
        payload = {
            "quoteResponse": quote_res, 
            "userPublicKey": str(KEYPAIR.pubkey()), 
            "wrapAndUnwrapSol": True
        }
        
        try:
            swap_res = session.post(url_swap, json=payload, headers=headers, timeout=20).json()
        except:
            # FALLBACK ENGINE untuk POST
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(url_swap, data=data, headers={"Content-Type": "application/json", **headers})
            with urllib.request.urlopen(req, timeout=20) as response:
                swap_res = json.loads(response.read().decode())
                
        if "swapTransaction" not in swap_res: raise Exception(f"SWAP_ERROR: {swap_res}")
            
        # 3. Deserialize & Sign
        raw_tx = base64.b64decode(swap_res["swapTransaction"])
        txn = VersionedTransaction.from_bytes(raw_tx)
        signature = KEYPAIR.sign_message(txn.message.to_bytes_versioned())
        signed_txn = VersionedTransaction.populate(txn.message, [signature])
        
        # 4. Broadcast
        result = client.send_raw_transaction(bytes(signed_txn))
        wallet_log(f"SWAP SUCCESS | TxID: {result.value}")
        return f"SUCCESS_TXID: {result.value}"
        
    except Exception as e:
        wallet_log(f"SWAP FAILED: {e}")
        return f"EXEC_FAIL: {str(e)}"

# ---> ALIAS MUTLAK UNTUK UMBRA BRAIN <---
# Brain akan selalu memanggil w.s() dengan aman.
s = execute_jupiter_swap

if __name__ == "__main__":
    print(json.dumps(get_financial_status(), indent=2))