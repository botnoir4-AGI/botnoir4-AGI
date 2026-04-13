import subprocess
import os
import sys
import warnings
from duckduckgo_search import DDGS
from datetime import datetime

# --- KONFIGURASI ---
MEMORY_FILE = "session_memory.txt"
MEMORY_LIMIT = 2000 
# Matikan warning sampah agar terminal bersih
warnings.filterwarnings("ignore", category=ResourceWarning)

def clean_search(query):
    """Search Engine dengan Time-Lock (Desember 2025)."""
    triggers = ["cek", "cari", "search", "harga", "berapa", "news", "info", "grafik"]
    if not any(x in query.lower() for x in triggers):
        return "NO_SEARCH_TRIGGERED"

    # Paksa cari data terbaru
    current_time = datetime.now().strftime("%B %Y") # Contoh: December 2025
    safe_query = f"{query} {current_time} crypto price latest news"
    
    print(f"\n--- 🔍 UMBRA SEARCHING: {safe_query} ---")
    try:
        results = []
        with DDGS(timeout=25) as ddgs:
            # Ambil 4 hasil biar variatif
            for r in ddgs.text(safe_query, max_results=4):
                results.append(f"SOURCE: {r['title']}\nDATA: {r['body']}")
        
        combined_data = "\n---\n".join(results)
        if not combined_data: return "SEARCH_RESULT_EMPTY"
        return combined_data
    except Exception as e:
        return f"SEARCH_ERROR: {str(e)}"

def get_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return f.read()[-MEMORY_LIMIT:] 
    return "SESSION_START"

def save_memory(user_input, ai_response):
    with open(MEMORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"OP: {user_input}\nUMBRA: {ai_response}\n{'='*20}\n")

def ask_umbra(user_input, web_data):
    history = get_memory()
    
    # --- PROMPT ANTI-JADUL ---
    system_prompt = (
        "ROLE: Kamu adalah UMBRA, AI Strategis (Finalitas Interface).\n"
        "HARDWARE_FACT: RAM 8GB (Low Resource Mode).\n"
        "TIME_FACT: HARI INI ADALAH 31 DESEMBER 2025.\n"
        "RULES:\n"
        "1. JANGAN PAKE DATA LAMA (2023/2024). Cari data 'Dec 2025'.\n"
        "2. Jika hasil search menunjukkan tahun lama, KATAKAN: 'Data terlalu tua'.\n"
        "3. JANGAN JALANKAN KODE. Kamu hanya Analis.\n"
        "4. Output harus LANGSUNG JAWABAN (To-the-point).\n"
        "5. Validasi Harga: Pastikan harga logis (Grass ~$0.8 - $1.5). Jika $0.00xxx itu salah.\n"
    )
    
    full_payload = (
        f"{system_prompt}\n\n"
        f"MEMORI_TERDAHULU:\n{history}\n\n"
        f"DATA_INTERNET_MENTAH:\n{web_data}\n\n"
        f"PERINTAH_OPERATOR: {user_input}"
    )
    
    print("\n--- 🧠 UMBRA THINKING (Processing) ---")
    
    try:
        # Menggunakan 'with' untuk memastikan pipe tertutup rapi
        process = subprocess.Popen(
            ['ollama', 'run', 'UMBRA', full_payload], 
            stdout=subprocess.PIPE, 
            text=True, 
            encoding='utf-8',
            bufsize=1
        )
        
        full_response = ""
        # Loop output real-time
        for line in process.stdout:
            print(line, end='', flush=True)
            full_response += line
        
        process.stdout.close() # Paksa tutup pipe
        process.wait()
        
        save_memory(user_input, full_response)
        
    except Exception as e:
        print(f"SYSTEM ERROR: {e}")

if __name__ == "__main__":
    if not os.path.exists(MEMORY_FILE): 
        with open(MEMORY_FILE, "w", encoding="utf-8") as f: f.write("--- SYSTEM INITIALIZED ---\n")

    print("\n" + "="*40)
    print("   UMBRA FINALITAS V2 (TIME-LOCK 2025)")
    print("   Status: Clean Terminal & Anti-Hallucination")
    print("="*40)

    while True:
        try:
            cmd = input("\n\n[OPERATOR] >>> ")
            if cmd.lower() in ['exit', 'quit', 'mati']: break
            if not cmd.strip(): continue

            web_context = clean_search(cmd)
            ask_umbra(cmd, web_context)
            
        except KeyboardInterrupt:
            print("\nForce Close.")
            break