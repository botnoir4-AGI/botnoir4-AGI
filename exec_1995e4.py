import subprocess, json, time
from umbra_wallet_core import execute_jupiter_swap

def hunt():
    # Menggunakan curl_cffi via subprocess untuk bypass proteksi bot/cloudflare
    cmd = "curl_cffi https://api.dexscreener.com/latest/dex/search?q=solana --impersonate chrome120"
    
    try:
        res = json.loads(subprocess.check_output(cmd.split()))
    except Exception as e:
        print(f"Error fetching data: {e}")
        return

    # Filter token yang baru dibuat dalam 1 jam terakhir (3600 detik)
    pairs = [x for x in res.get('pairs', []) if int(x.get('pairCreatedAt', 0))/1000 > time.time() - 3600]
    
    for p in pairs:
        base_address = p['baseToken']['address']
        buy_price = float(p.get('priceUsd', 0))
        
        print(f"Attempting to buy: {p['baseToken']['symbol']} at ${buy_price}")
        
        # Eksekusi swap 0.05 SOL ke token baru
        txid = execute_jupiter_swap("SOL", base_address, 0.05)
        
        if txid:
            print(f"SUCCESS BUY: {txid}")
            
            # Loop pemantauan harga untuk exit strategy
            while True:
                time.sleep(10) # Delay agar tidak terkena rate limit
                try:
                    # Ambil harga terbaru token tersebut
                    check_cmd = f"curl_cffi https://api.dexscreener.com/latest/dex/pairs/solana/{p['pairAddress']} --impersonate chrome120"
                    curr_res = json.loads(subprocess.check_output(check_cmd.split()))
                    p_curr = float(curr_res['pair']['priceUsd'])
                    
                    # Logika Take Profit: 10%
                    if p_curr >= buy_price * 1.1:
                        print(f"Target reached (${p_curr}). Selling...")
                        sell_txid = execute_jupiter_swap(base_address, "SOL", "MAX")
                        if sell_txid:
                            print(f"SUCCESS SELL: {sell_txid}")
                        break
                        
                except Exception as e:
                    print(f"Monitoring error: {e}")
                    continue

if __name__ == "__main__":
    while True:
        hunt()
        time.sleep(60) # Scan ulang setiap menit