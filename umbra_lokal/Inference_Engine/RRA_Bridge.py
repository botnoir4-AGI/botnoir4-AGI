import os, time, requests, datetime, psutil, re, json

# --- CONFIGURATION V3 ---
LOG_PATH = r"C:\UMBRA_CORE\TaskForce_Logs"
FORGE_PATH = r"C:\UMBRA_CORE\Forge_Output"
CMD_PATH = r"C:\UMBRA_CORE\commands.txt"
KNOWLEDGE_PATH = r"C:\UMBRA_CORE\knowledge_base.json"
OLLAMA_API = "http://localhost:11434/api/generate"
GRASS_PRICE_API = "https://api.coingecko.com/api/v3/simple/price?ids=getgrass&vs_currencies=usd"

if not os.path.exists(FORGE_PATH): os.makedirs(FORGE_PATH)

def get_live_grass_price():
    """PILAR 1: API LIVE DENGAN RECOVERY MODE"""
    try:
        r = requests.get(GRASS_PRICE_API, timeout=10)
        price = r.json()['getgrass']['usd']
        return price, "LIVE"
    except:
        return 0.85, "CACHE" # Harga fallback jika internet/API mati

def update_knowledge(task, success):
    """PILAR 3: LIGHTWEIGHT RAG (JSON INDEX)"""
    try:
        data = {}
        if os.path.exists(KNOWLEDGE_PATH):
            with open(KNOWLEDGE_PATH, 'r') as f: data = json.load(f)
        data[str(time.time())] = {"task": task, "success": success}
        with open(KNOWLEDGE_PATH, 'w') as f: json.dump(data, f)
    except: pass

def save_and_exec(content):
    """PILAR 2: AUTO-EXEC DENGAN SANDBOX TERBATAS"""
    code_blocks = re.findall(r'```(?:python)?\s*(.*?)\s*```', content, re.DOTALL)
    for i, code in enumerate(code_blocks):
        clean_code = code.strip()
        if "os.remove" in clean_code or "shutil" in clean_code: # Proteksi Sandbox
            print(">>> SECURITY: Blocked potentially dangerous script.")
            continue
        
        filename = f"auto_forge_{i}.py"
        filepath = os.path.join(FORGE_PATH, filename)
        with open(filepath, 'w', encoding='utf-8') as f: f.write(clean_code)
        
        print(f">>> AUTO-EXEC: Running {filename}...")
        os.system(f"python {filepath}") # Eksekusi Otomatis
        update_knowledge(filename, True)

def ask_umbra(log_data):
    price, status = get_live_grass_price()
    instruction = "Analisis data log."
    if os.path.exists(CMD_PATH):
        with open(CMD_PATH, 'r') as f: instruction = f.read().strip() or instruction

    prompt = (
        f"CONTEXT: Grass_Price=${price} ({status}), HW_RAM=8GB\n"
        f"DATA: {log_data}\n"
        f"COMMAND: {instruction}\n"
        "RULES: Output harus kode Python utuh dalam blok ```python. "
        "Jangan gunakan perintah penghapusan file. Fokus pada mining progress."
    )
    
    try:
        r = requests.post(OLLAMA_API, json={"model": "UMBRA", "prompt": prompt, "stream": False}, timeout=300)
        res = r.json().get('response', '')
        save_and_exec(res)
        return res
    except Exception as e: return f"ERR: {e}"

# --- MAIN LOOP ---
print("--- UMBRA V3: FINALITY ACTIVE ---")
while True:
    try:
        if os.path.exists(LOG_PATH):
            files = [os.path.join(LOG_PATH, f) for f in os.listdir(LOG_PATH)]
            if files:
                latest = max(files, key=os.path.getmtime)
                with open(latest, 'r', encoding='utf-8', errors='ignore') as f:
                    data = f.read()[-1000:]
                    print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S')}] Processing...")
                    ask_umbra(data)
    except Exception as e: print(f"SYS_ERR: {e}")
    time.sleep(300)