import os
import requests
import json
import time
import re
import threading
import warnings
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

# --- CONFIGURATION ---
WATCHER_INTERVAL = 1800 
AUTO_PILOT = False
STOP_EVENT = threading.Event()
OLLAMA_URL = "http://localhost:11434/api/generate"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def causal_logic_engine(impact_score, entities):
    if not entities: return ""
    mapping = {
        "Negative": "CAUSAL: Breach Detected -> Impact: Value Drop -> Action: SELL/SHORT/SUBVERT.",
        "Positive": "CAUSAL: Expansion Detected -> Impact: Value Rise -> Action: BUY/COLLABORATE.",
        "Neutral": "CAUSAL: Noise Detected -> Impact: Low -> Action: MONITOR."
    }
    status = "Neutral"
    if impact_score <= -3: status = "Negative"
    elif impact_score >= 3: status = "Positive"
    return f"\n[NIK MAPPING] {mapping[status]} | Target: {entities}\n"

def quant_signals(intel_text):
    bearish_keys = ['hacked', 'breach', 'exploit', 'zero-day', 'lawsuit', 'investigation', 'failure', 'stolen']
    bullish_keys = ['partnership', 'acquisition', 'approved', 'breakthrough', 'record-profit', 'investment', 'launch']
    impact_score = 0
    entities = list(set(re.findall(r'\b[A-Z]{3,}\b', intel_text)))
    for word in bearish_keys:
        if word in intel_text.lower(): impact_score -= 2
    for word in bullish_keys:
        if word in intel_text.lower(): impact_score += 2
    if impact_score != 0:
        with open("TRADING_SIGNALS.txt", "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M')}] SCORE: {impact_score} | TARGETS: {entities}\n")
    return impact_score, entities

def osint_search():
    print(f"\n[*] [{time.strftime('%H:%M:%S')}] OSINT: Scraping Causal Data...")
    feeds = {
        "Reuters_Biz": "https://www.reutersagency.com/feed/?best-topics=business&format=xml",
        "CoinTelegraph": "https://cointelegraph.com/rss",
        "TheHackerNews": "https://feeds.feedburner.com/TheHackersNews"
    }
    all_headlines = []
    headers = {'User-Agent': 'Mozilla/5.0'}
    for name, url in feeds.items():
        try:
            res = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(res.content, 'html.parser')
            items = soup.find_all('item')[:5]
            for item in items:
                title = item.title.text if item.title else ""
                desc = re.sub(r'<[^<]+?>', '', (item.description.text if item.description else ""))[:150]
                all_headlines.append(f"SRC: {name} | TITLE: {title} | CONTEXT: {desc}")
        except: pass
    if all_headlines:
        with open("raw_intel.txt", "w", encoding="utf-8") as f:
            f.write("\n---\n".join(all_headlines))
        return True
    return False

def run_analysis():
    print(f"[*] [{time.strftime('%H:%M:%S')}] ANALYZE: Injecting Causal Intelligence...")
    if not os.path.exists("raw_intel.txt"): return None
    with open("raw_intel.txt", 'r', encoding='utf-8') as f: content = f.read()
    
    impact, targets = quant_signals(content)
    causal_hint = causal_logic_engine(impact, targets)
    
    knowledge = ""
    if os.path.exists("agensi_brain.txt"):
        with open("agensi_brain.txt", "r", encoding="utf-8") as kb: knowledge = kb.read()

    prompt = f"SYSTEM: {knowledge}\nCAUSAL_HINT: {causal_hint}\nDATA:\n{content}\nTASK: Provide Causal Analysis & Execution Plan. Be Cold and Precise."
    
    payload = {
        "model": "dolphin-llama3",
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 1.0,
            "num_predict": 500,
            "num_ctx": 1024,
            "num_thread": 4
        }
    }

    try:
        # Timeout 10 menit (600 detik) untuk mengakomodasi RAM 8GB
        response = requests.post(OLLAMA_URL, json=payload, timeout=600)
        if response.status_code == 200:
            hasil = response.json().get('response', 'Kosong')
            with open("FINAL_REPORT.txt", 'w', encoding='utf-8') as f_out:
                f_out.write(f"UMBRA CAUSAL REPORT | {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "="*40 + "\n" + hasil)
            print(f"[SUCCESS] Report saved to FINAL_REPORT.txt")
            return hasil
        else:
            print(f"[ERR] Ollama Error: {response.status_code}")
            return None
    except Exception as e:
        print(f"[ERR] Analysis Failed: {e}")
    return None

def watcher_loop():
    while not STOP_EVENT.is_set():
        if AUTO_PILOT:
            if osint_search(): run_analysis()
        for _ in range(WATCHER_INTERVAL // 10):
            if STOP_EVENT.is_set(): break
            time.sleep(10)

def main():
    global AUTO_PILOT
    clear_screen()
    threading.Thread(target=watcher_loop, daemon=True).start()

    print("="*50)
    print("      UMBRA v15.1: CAUSAL LOGIC SENTINEL")
    print("      Architecture: RootKey Simbiosis")
    print("      Mode: Deep Silent (8GB RAM Optimized)")
    print("="*50)
    
    while True:
        print(f"\n[MENU] Auto: {'ON' if AUTO_PILOT else 'OFF'}")
        print("1. cari | 2. analisa | 3. auto | 4. exit")
        cmd = input("UMBRA_CMD > ").lower().strip()
        
        if cmd in ['1', 'cari']: osint_search()
        elif cmd in ['2', 'analisa']: 
            res = run_analysis()
            if res: print(f"\n--- CAUSAL OUTPUT ---\n{res}\n---------------------")
        elif cmd in ['3', 'auto']:
            AUTO_PILOT = not AUTO_PILOT
            print(f"[*] Auto-Pilot: {AUTO_PILOT}")
        elif cmd in ['4', 'exit']:
            STOP_EVENT.set(); break
        elif cmd:
            print("[*] Thinking...")
            prompt = f"Task: {cmd}\nNote: English only for LinkedIn. professional style."
            payload = {"model": "dolphin-llama3", "prompt": prompt, "stream": False, "options": {"num_predict": 500}}
            try:
                r = requests.post(OLLAMA_URL, json=payload, timeout=600)
                print("\nRESPONSE:\n" + r.json().get('response', 'Empty.'))
            except: print("[ERR] Timeout.")

if __name__ == "__main__":
    main()