import subprocess
import os
import re
from duckduckgo_search import DDGS

MEMORY_FILE = "session_memory.txt"
FORGE_PATH = r"C:\UMBRA_CORE\Forge_Output"
if not os.path.exists(FORGE_PATH): os.makedirs(FORGE_PATH)

def search_internet(query):
    if any(word in query.lower() for word in ["cek", "cari", "search"]):
        print(f"--- UMBRA SEARCHING ---")
        with DDGS(timeout=30) as ddgs:
            try:
                results = [f"Source: {r['title']} | Content: {r['body']}" for r in ddgs.text(query, max_results=3)]
                return "\n".join(results)
            except: return "NETWORK_ERROR"
    return "NO_NEW_WEB_DATA"

def execute_forge(content):
    """FUNGSI TANGAN: Eksekusi otomatis jika ada blok kode python"""
    code_blocks = re.findall(r'```(?:python)?\s*(.*?)\s*```', content, re.DOTALL)
    for i, code in enumerate(code_blocks):
        clean_code = code.strip()
        if any(bad in clean_code for bad in ["os.remove", "shutil"]): 
            print(">>> SECURITY: Blocked potentially dangerous script.")
            continue
        
        filename = f"standby_forge_{i}.py"
        filepath = os.path.join(FORGE_PATH, filename)
        with open(filepath, 'w', encoding='utf-8') as f: f.write(clean_code)
        
        print(f"\n>>> EXECUTING FORGE: {filename}...")
        subprocess.run(["python", filepath], shell=True)

def ask_umbra(user_input, web_data):
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f: history = f.read()[-3000:]
    else: history = ""

    full_payload = (
        f"MEMORI_SESI:\n{history}\n\nDATA_WEB:\n{web_data}\n\n"
        f"PERINTAH_OPERATOR: {user_input}\n\n"
        "INSTRUKSI: Jika perintah membutuhkan eksekusi teknis, hasilkan kode Python dalam blok ```python. "
        "Gunakan memori sesi untuk menjaga konteks."
    )
    
    process = subprocess.Popen(['ollama', 'run', 'UMBRA', full_payload], 
                               stdout=subprocess.PIPE, text=True, encoding='utf-8')
    
    full_response = ""
    for line in process.stdout:
        print(line, end='', flush=True)
        full_response += line
    process.wait()

    # TRIGGER TANGAN: Jika ada kode, langsung eksekusi!
    if "```python" in full_response:
        execute_forge(full_response)

    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"OP: {user_input}\nAI: {full_response}\n---\n")

if __name__ == "__main__":
    print("--- UMBRA EXECUTIVE INTERFACE (STANDBY + EXECUTE) ---")
    while True:
        cmd = input("\n\n[OPERATOR] >>> ")
        if cmd.lower() in ['exit', 'quit']: break
        data = search_internet(cmd)
        ask_umbra(cmd, data)