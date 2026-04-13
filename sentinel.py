import os
import time
import requests

# --- CONFIG ---
PATH = "C:/UMBRA_CORE"
TELEGRAM_TOKEN = '8479457648:AAEk63SfZJmgQrqQCnTfoLzs9vo4zO3Ax8U'
CHAT_ID = '5851515623'
MODEL = "UMBRA_PROXIMA"

def send_tg(msg):
    try:
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", 
                      data={"chat_id": CHAT_ID, "text": msg, "disable_web_page_preview": True}, timeout=10)
    except: pass

def ask_ai(prompt):
    max_retries = 3
    for i in range(max_retries):
        try:
            r = requests.post("http://127.0.0.1:11434/api/generate", 
                              json={"model": MODEL, "prompt": prompt, "stream": False}, timeout=120)
            if r.status_code == 200:
                return r.json().get('response', 'Error: Empty Response.')
        except Exception as e:
            print(f"[!] AI Busy, retrying ({i+1}/{max_retries})...")
            time.sleep(5)
    return "AI Deep Sleep. Cek Ollama di CMD."

if __name__ == "__main__":
    print("[*] SENTINEL UPLINK ACTIVE (EXECUTION MODE).")
    last_mtime = {}
    for f in os.listdir(PATH):
        fpath = os.path.join(PATH, f)
        if os.path.isfile(fpath):
            last_mtime[fpath] = os.path.getmtime(fpath)

    while True:
        time.sleep(2)
        try:
            for f in os.listdir(PATH):
                fpath = os.path.join(PATH, f)
                if not os.path.isfile(fpath): continue
                mtime = os.path.getmtime(fpath)
                
                if fpath not in last_mtime or mtime > last_mtime[fpath]:
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as file:
                        content = file.read().strip()
                    if not content: continue

                    # --- LOGIKA FILTERING EKSEKUSI ---
                    if "target" in f.lower():
                        ans = ask_ai(f"Analisa taktis data ini: {content}")
                        send_tg(f"🌑 UMBRA REPORT:\n{ans}")
                    
                    elif "summary" in f.lower():
                        send_tg(content)
                    
                    elif "opportunity" in f.lower():
                        send_tg(f"{content}\n\n⚠️ Ketik di target_strategi untuk analisa!")

                    elif "exit" in f.lower() or "alert" in f.lower():
                        send_tg(f"🚨 SELL ALERT / TAKE PROFIT:\n{content}")
                    
                    elif "solana" in f.lower() or "price" in f.lower():
                        send_tg(f"📈 PRICE UPDATE:\n{content}")
                    
                    elif "airdrop" in f.lower():
                        send_tg(f"🎁 AIRDROP RADAR:\n{content}")
                    
                    elif "wallet_balance" in f.lower():
                        send_tg(f"💳 WALLET STATUS:\n{content}")
                    
                    last_mtime[fpath] = mtime
                    
        except Exception as e:
            print(f"[!] Error: {e}")