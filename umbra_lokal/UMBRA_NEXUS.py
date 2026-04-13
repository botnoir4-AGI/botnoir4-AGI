import os
import sys
import glob
import importlib.util
import subprocess
import gc
from duckduckgo_search import DDGS

# --- CONFIG ---
PLUGIN_DIR = "plugins"
MEMORY_FILE = "session_memory.txt"
if not os.path.exists(PLUGIN_DIR): os.makedirs(PLUGIN_DIR)

def log(txt): print(f"[SYSTEM] {txt}")

def search_internet(query):
    try:
        with DDGS() as ddgs:
            res = [f"{r['title']}: {r['body']}" for r in ddgs.text(query, max_results=2)]
            return "\n".join(res)
    except: return "OFFLINE"

def generate_skill(skill_name, instruction):
    """FITUR MATA DEWA: Membuat Plugin Baru (Modular)."""
    log(f"Forging new skill: {skill_name}...")
    
    prompt = f"""
ROLE: Python Expert.
TASK: Create a Python script based on request.
REQUEST: "{instruction}"
REQUIREMENT:
1. The script MUST contain a function named 'run()'.
2. The logic goes inside 'run()'.
3. Import all necessary libraries inside the script.
4. Output ONLY the code inside ```python block.
"""
    try:
        proc = subprocess.Popen(['ollama', 'run', 'qwen2.5-coder:3b', prompt], 
                                stdout=subprocess.PIPE, text=True, encoding='utf-8')
        code_raw = ""
        for line in proc.stdout:
            print(line, end='', flush=True)
            code_raw += line
        proc.wait()

        if "```python" in code_raw:
            code = code_raw.split("```python")[1].split("```")[0].strip()
            # Simpan sebagai file baru di folder plugins
            filename = os.path.join(PLUGIN_DIR, f"{skill_name}.py")
            with open(filename, "w", encoding="utf-8") as f: f.write(code)
            log(f"Skill '{skill_name}' successfully installed.")
        else:
            log("Forge failed: No valid code.")
    except Exception as e: log(f"Forge Error: {e}")

def execute_skill(skill_name):
    """Menjalankan Plugin/Skill Tertentu."""
    skill_path = os.path.join(PLUGIN_DIR, f"{skill_name}.py")
    if not os.path.exists(skill_path):
        log(f"Skill '{skill_name}' not found.")
        return False

    try:
        # Load Module secara Dinamis
        spec = importlib.util.spec_from_file_location(skill_name, skill_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Jalankan fungsi run()
        print(f"\n>>> EXECUTING MODULE: {skill_name}")
        module.run()
        return True
    except Exception as e:
        log(f"CRITICAL MODULE FAILURE: {e}")
        return False

def ask_umbra(user_input, web_data):
    # Cek apakah user memanggil nama skill yang ada
    available_skills = [os.path.basename(f)[:-3] for f in glob.glob(f"{PLUGIN_DIR}/*.py")]
    
    # Jika input sama dengan nama skill, jalankan skill itu
    if user_input.strip() in available_skills:
        execute_skill(user_input.strip())
        return

    # Jika bukan skill, chat biasa via Ollama
    payload = f"DATA: {web_data}\nUSER: {user_input}\nContext: Short answer only."
    proc = subprocess.Popen(['ollama', 'run', 'qwen2.5-coder:3b', payload], 
                            stdout=subprocess.PIPE, text=True, encoding='utf-8')
    for line in proc.stdout: print(line, end='', flush=True)
    proc.wait()
    gc.collect()

if __name__ == "__main__":
    print("--- UMBRA NEXUS (MODULAR ARCHITECTURE) ---")
    print(f"Active Plugins: {[os.path.basename(f)[:-3] for f in glob.glob(f'{PLUGIN_DIR}/*.py')]}")
    print("Commands: 'SKILL: <nama> -> <instruksi>' to create new capability.")
    
    while True:
        try:
            cmd = input("\n[NEXUS] >>> ")
            if cmd.lower() in ['exit', 'quit']: break
            
            # TRIGGER PEMBUATAN SKILL
            if cmd.startswith("SKILL:"):
                # Format: SKILL: cek_ram -> Buat script cek ram pc
                try:
                    parts = cmd.split("->")
                    name = parts[0].replace("SKILL:", "").strip()
                    instr = parts[1].strip()
                    generate_skill(name, instr)
                except: log("Format Error. Use: SKILL: name -> instruction")
                continue

            web = search_internet(cmd) if "cari" in cmd else ""
            ask_umbra(cmd, web)
            
        except KeyboardInterrupt: break