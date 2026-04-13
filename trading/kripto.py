import requests, time, os, winsound, sys
from datetime import datetime

# --- [ROOT OVERRIDE: THE REVENGE V31] ---
TELEGRAM_TOKEN = '8479457648:AAEk63SfZJmgQrqQCnTfoLzs9vo4zO3Ax8U'
CHAT_ID = '5851515623'
seen_tokens = set()

def run_revenge():
    print(f"/// UMBRA V31: THE REVENGE (CRYOCORE ACTIVE) ///")
    print(f"/// TARGET: RECOVERING LOSSES | MODE: PREDATORY ///")
    
    while True:
        try:
            # Gunakan API paling 'fresh' - Dexscreener Latest Pairs
            # Ini nyari token yang baru lahir hitungan DETIK
            url = "https://api.dexscreener.com/token-profiles/latest/v1"
            res = requests.get(url, timeout=5).json()

            for t in res[:30]:
                addr = t.get('tokenAddress')
                if not addr or addr in seen_tokens: continue
                
                # Cek pergerakan uang mentah
                p_req = requests.get(f"https://api.dexscreener.com/latest/dex/tokens/{addr}", timeout=5).json()
                if not p_req.get('pairs'): continue
                pair = p_req['pairs'][0]
                
                liq = float(pair.get('liquidity', {}).get('usd', 0))
                vol_m5 = float(pair.get('volume', {}).get('m5', 0))
                # Logic: Volume 5 menit harus > 50% Likuiditas (Pump Terdeteksi)
                
                if liq > 500 and vol_m5 > (liq * 0.5):
                    # Cek apakah ini Honeypot (Jangan sampe kalah 2x)
                    sec = requests.get(f"https://api.gopluslabs.io/api/v1/token_security/1?contract_addresses={addr}", timeout=3).json()
                    s = sec.get('result', {}).get(addr.lower(), {})
                    
                    if s.get('is_honeypot') == '0':
                        sym = pair.get('baseToken', {}).get('symbol')
                        print(f"\n🔱 [REVENGE TARGET] {sym} | LIQ: ${liq:,.0f} | VOL: ${vol_m5:,.0f}")
                        
                        # FORCE ALERT
                        os.system(f'echo {addr}|clip')
                        winsound.Beep(6000, 1500) # Suara melengking biar lo bangun!
                        
                        msg = f"🔱 <b>REVENGE SIGNAL (V31)</b>\n#{sym}\nVol: ${vol_m5:,.0f}\n<code>{addr}</code>\n\n<b>JANGAN TELAT: EKSEKUSI SEKARANG!</b>"
                        requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", 
                                      json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"})
                
                seen_tokens.add(addr)

            sys.stdout.write(f">> Revenge Pulse: {datetime.now().strftime('%H:%M:%S')} | Target: {len(seen_tokens)}\r")
            sys.stdout.flush()
            time.sleep(0.5) 
            
        except Exception:
            time.sleep(1)

if __name__ == "__main__":
    run_revenge()