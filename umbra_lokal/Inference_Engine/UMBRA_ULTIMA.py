import subprocess
import os
import re
from duckduckgo_search import DDGS

# CONFIGURATION
MEMORY_FILE = "session_memory.txt"
FORGE_PATH = r"C:\UMBRA_CORE\Forge_Output"
if not os.path.exists(FORGE_PATH): os.makedirs(FORGE_PATH)

def search_internet(query):
    # Search hanya aktif jika ada kata kunci khusus
    if any(x in query.lower() for x in ["cek", "cari", "search", "get"]):
        with DDGS(timeout=30) as ddgs:
            try:
                return "\n".join([r['body'] for r in ddgs.text(query, max_results=3)])
            except: return "NETWORK_ERROR"
    return ""

def execute_code(text):
    # Regex yang lebih cerdas: Hanya ambil blok yang diawali 'import' atau 'from'
    # agar instruksi nyasar tidak ikut ter-eksekusi
    blocks = re.findall(r'```python\s*(.*?)\s*```', text, re.DOTALL)
    for i, code in enumerate(blocks):
        clean_code = code.strip()
        # Jika blok kode diawali titik atau kata 'Gunakan', berarti itu sampah narasi
        if clean_code.startswith('.') or clean_code.startswith('Gunakan'):
            continue
            
        path = os.path.join(FORGE_PATH, f"exec_{i}.py")
        with open(path, 'w', encoding='utf-8') as f: f.write(clean_code)
        print(f"\n>>> FORGE_EXEC: {path}")
        # Jalankan dan ambil outputnya agar rapi
        subprocess.run(["python", path], shell=True)

def talk_to_umbra(cmd, data):
    history = ""
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f: history = f.read()[-3000:]

    payload = f"HISTORY:\n{history}\n\nWEB_DATA:\n{data}\n\nCOMMAND: {cmd}"
    
    proc = subprocess.Popen(['ollama', 'run', 'UMBRA', payload], 
                            stdout=subprocess.PIPE, text=True, encoding='utf-8')
    
    full_output = ""
    for line in proc.stdout:
        print(line, end='', flush=True)
        full_output += line
    proc.wait()

    # --- THE TRIGGER LOGIC ---
    # Dia HANYA eksekusi jika kamu mengetik 'FORGE' atau 'RUN' di perintahmu
    if "```python" in full_output:
        if any(trigger in cmd.upper() for trigger in ["FORGE", "RUN", "EKSEKUSI"]):
            execute_code(full_output)
        else:
            print("\n\n[SYSTEM] >>> Code generated but NOT executed. (No trigger word: FORGE/RUN)")
    
    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"USER: {cmd}\nAI: {full_output}\n---\n")

if __name__ == "__main__":
    print("--- UMBRA ULTIMA V2: TRIGGER MODE ACTIVE ---")
    print("Use 'FORGE' or 'RUN' in your command to execute generated code.")
    while True:
        try:
            user_cmd = input("\n\n[OPERATOR] >>> ")
            if user_cmd.lower() in ['exit', 'quit']: break
            web_data = search_internet(user_cmd)
            talk_to_umbra(user_cmd, web_data)
        except KeyboardInterrupt: break