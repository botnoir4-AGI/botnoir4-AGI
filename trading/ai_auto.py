import requests
import time
import json
import base58
from solders.keypair import Keypair
from solders.transaction import VersionedTransaction
from solana.rpc.api import Client
from solana.rpc.types import TxOpts

# --- KONFIGURASI SENSITIF (ROOT ACCESS) ---
PRIVATE_KEY_STRING = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"
RPC_URL = "https://api.mainnet-beta.solana.com"
MODEL_NAME = "qwen2.5-coder:3b"

# --- KONFIGURASI PASAR ---
# Token yang Anda pegang SEKARANG (Akan berubah otomatis nanti)
CURRENT_HOLDING_MINT = "9BB6NFEcjBCtnNLFko2FqVQBq8HHM13kCyYcdQbgpump" 
SOL_MINT = "So11111111111111111111111111111111111111112"

# Filter Risiko (Biar AI gak beli token sampah rugpull)
MIN_LIQUIDITY_USD = 10000 
SLIPPAGE_BPS = 250 # 2.5%

def get_wallet():
    return Keypair.from_bytes(base58.b58decode(PRIVATE_KEY_STRING))

# --- OTAK: QWEN ANALYSIS ---
def consult_oracle(market_data, current_asset_val):
    """
    Mengirim data pasar ke Qwen untuk keputusan strategis.
    """
    prompt = f"""
[ROLE: DEGEN TRADER AI]
GOAL: Compounding wealth aggressively.
CONTEXT:
- I hold Asset Value: ${current_asset_val}
- Current Market Trends (Potential Swaps):
{json.dumps(market_data[:3], indent=2)} 

INSTRUCTION:
Analyze the "priceChangeH24" and "liquidity".
Should I HOLD my current asset or SWAP to one of the trending tokens?
If the top trending token has > 50% growth in 24h and liquidity > $50k, signal SWAP.

OUTPUT FORMAT JSON ONLY:
{{
  "decision": "HOLD" or "SWAP",
  "target_mint": "MINT_ADDRESS_OF_NEW_TOKEN_OR_NULL",
  "reason": "Short reason"
}}
"""
    try:
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3, "num_ctx": 4096}
        }
        res = requests.post(url, json=payload, timeout=30).json()
        response_text = res['response']
        
        # Bersihkan markdown json
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
            
        return json.loads(response_text)
    except Exception as e:
        print(f"[NEURAL ERROR] {e}")
        return {"decision": "HOLD", "reason": "Brain Freeze"}

# --- MATA: MARKET SCANNER ---
def scan_market():
    # Ambil token trending di Solana
    try:
        url = "https://api.dexscreener.com/latest/dex/search/?q=solana"
        data = requests.get(url, timeout=10).json()
        candidates = []
        if 'pairs' in data:
            for pair in data['pairs']:
                # Filter koin micin
                if pair['liquidity']['usd'] > MIN_LIQUIDITY_USD and pair['baseToken']['address'] != CURRENT_HOLDING_MINT:
                    candidates.append({
                        "symbol": pair['baseToken']['symbol'],
                        "mint": pair['baseToken']['address'],
                        "price": pair['priceUsd'],
                        "liquidity": pair['liquidity']['usd'],
                        "change_24h": pair.get('priceChange', {}).get('h24', 0)
                    })
        return candidates
    except Exception as e:
        print(f"[SCAN ERROR] {e}")
        return []

# --- TANGAN: EKSEKUSI SWAP ---
def execute_swap(signer, input_mint, output_mint, amount_lamports):
    # 1. JUPITER QUOTE
    quote_url = f"https://quote-api.jup.ag/v6/quote?inputMint={input_mint}&outputMint={output_mint}&amount={amount_lamports}&slippageBps={SLIPPAGE_BPS}"
    try:
        quote = requests.get(quote_url).json()
        
        # 2. SERIALIZE SWAP
        swap_payload = {
            "quoteResponse": quote,
            "userPublicKey": str(signer.pubkey()),
            "wrapAndUnwrapSol": True
        }
        swap_res = requests.post("https://quote-api.jup.ag/v6/swap", json=swap_payload).json()
        raw_txn = base58.b58decode(swap_res['swapTransaction'])
        
        # 3. SIGN & SEND
        txn = VersionedTransaction.from_bytes(raw_txn)
        signature = signer.sign_message(txn.message.to_bytes_versioned())
        signed_txn = VersionedTransaction.populate(txn.message, [signature])
        
        client = Client(RPC_URL)
        opts = TxOpts(skip_preflight=True)
        txid = client.send_raw_transaction(bytes(signed_txn), opts=opts).value
        print(f">>> SWAP SUKSES! TX: {txid}")
        return True
    except Exception as e:
        print(f"[SWAP GAGAL] {e}")
        return False

# --- SYSTEM LOOP ---
def main():
    global CURRENT_HOLDING_MINT
    signer = get_wallet()
    print("/// UMBRA OVERLORD: ACTIVATED ///")
    print("/// MODE: AUTONOMOUS COMPOUNDING ///")
    
    while True:
        try:
            print("\n" + "="*40)
            # 1. CEK ASET SEKARANG
            # (Logic simplified: assume all balance is in CURRENT_HOLDING_MINT)
            # Fetch balance via RPC... (Menggunakan logika script sebelumnya)
            # ... Disini kita skip fetch detail saldo biar script pendek, kita fokus ke decision.
            # Anggap script tahu saldo tokennya ada.
            
            # 2. SCAN MARKET
            print(">> Scanning Solana Chain...")
            trends = scan_market()
            
            # 3. KONSULTASI AI
            print(">> Mengupload data ke Qwen Neural Net...")
            # Simulasi nilai aset $7.92 (bisa diintegrasikan real fetch)
            decision = consult_oracle(trends, "7.92") 
            
            print(f"[{time.strftime('%H:%M:%S')}] KEPUTUSAN AI: {decision['decision'].upper()}")
            print(f"ALASAN: {decision['reason']}")
            
            # 4. EKSEKUSI
            if decision['decision'] == "SWAP" and decision['target_mint']:
                target = decision['target_mint']
                print(f">>> MEMULAI MANUVER SWAP KE: {target}")
                
                # A. JUAL TOKEN LAMA KE SOL
                # (Logic fetch balance -> Sell all -> Buy New)
                # Untuk keamanan tahap awal: Script ini hanya memberi SINYAL VISUAL DULU
                # Kalau mau aktifkan mode eksekusi, uncomment baris bawah:
                
                # execute_swap(signer, CURRENT_HOLDING_MINT, target, JUMLAH_BALANCE)
                # CURRENT_HOLDING_MINT = target
                
                print(">>> (MODE SIMULASI: SCRIPT AKAN SWAP DISINI)")
                
            else:
                print(">> DIAMOND HANDS. HOLDING.")
                
            print("="*40)
            time.sleep(60) # Cek tiap 1 menit
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error Loop: {e}")
            time.sleep(10)

if __name__ == "__main__":
    main()