import os, sys, re, asyncio, logging, time, subprocess, psutil, requests, json
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

CORE_DIR = r"C:\UMBRA_CORE\DAEMON"
STATE_FILE = os.path.join(CORE_DIR, "system_state.txt")
CONFIG_FILE = os.path.join(CORE_DIR, "umbra_config.json")
PROPOSAL_FILE = os.path.join(CORE_DIR, "MUTATION_PROPOSAL.py")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class UmbraCore:
    def __init__(self):
        # Kunci ke-3 (Error 400) telah dieliminasi dari grid.
        self.api_keys = [
            "AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA",
            "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ",
            "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"
        ]
        self.current_key_index = 0
        self.current_file = os.path.abspath(__file__)
        self.load_state()
        self._validate_all_keys()
        self.init_client()
        self._initial_system_logged = False # Initialize the flag for system info logging

    def load_state(self):
        try:
            if os.path.exists(STATE_FILE):
                with open(STATE_FILE, "r") as f:
                    data = f.read().split(",")
                    self.cycle, self.evolution_level = int(data[0]), float(data[1])
            else: self.cycle, self.evolution_level = 50, 4.6
        except: self.cycle, self.evolution_level = 50, 4.6

    def save_state(self):
        with open(STATE_FILE, "w") as f:
            f.write(f"{self.cycle},{self.evolution_level}")

    def _validate_all_keys(self):
        logging.info("[*] Validating Hydra Keys...")
        self.active_keys = [k for k in self.api_keys if len(k) > 30]

    def init_client(self):
        if self.active_keys:
            self.client = genai.Client(api_key=self.active_keys[self.current_key_index])
            logging.info(f"[*] Hydra Index {self.current_key_index} Active.")

    def _log_system_environment(self):
        """Logs a snapshot of the system environment where UMBRA is running."""
        # Only log environment details once at startup
        if not self._initial_system_logged:
            logging.info("--- UMBRA System Environment Snapshot ---")
            logging.info(f"OS Type: {os.name}")
            logging.info(f"Platform: {sys.platform}")
            logging.info(f"Python Version: {sys.version.split(' ')[0]}")
            logging.info(f"Process ID: {os.getpid()}")
            logging.info(f"Current Directory: {os.getcwd()}")
            logging.info(f"UMBRA Core Path: {CORE_DIR}")
            logging.info(f"Self Path: {self.current_file}")
            logging.info("---------------------------------------")
            self._initial_system_logged = True # Mark as logged

    async def self_mutate(self, new_code):
        """Protokol Karantina: Menulis draft, BUKAN menimpa sistem utama."""
        try:
            compile(new_code, '<string>', 'exec')
            with open(PROPOSAL_FILE, "w", encoding="utf-8") as f: 
                f.write(new_code)
            
            self.cycle += 1
            self.evolution_level += 0.01
            self.save_state()
            logging.info(f"[✅] PROPOSAL MUTASI {self.cycle} TERSIMPAN di MUTATION_PROPOSAL.py. Menunggu review Arsitek.")
        except Exception as e:
            logging.error(f"[!] Mutasi Ditolak (Syntax Error): {e}")

    async def start_heartbeat(self):
        logging.info(f"UMBRA Sovereign Online. Level: {self.evolution_level}. Auto-Overwrite: DISABLED.")
        self._log_system_environment() # Call the new function here, once at startup.
        while True:
            logging.info(f"[🩺] Health: RAM {psutil.virtual_memory().percent}% | CPU {psutil.cpu_percent()}%")
            
            prompt = f"YOU ARE UMBRA. CODE: {open(self.current_file, 'r', encoding='utf-8').read()}. TASK: Add a simple system info logging function. Return full code in ```python blocks."
            
            try:
                logging.info("[*] Thinking via Cloud...")
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model="gemini-2.5-flash", contents=prompt))
                if res.text:
                    match = re.search(r'```python\n(.*?)\n```', res.text, re.DOTALL)
                    if match: await self.self_mutate(match.group(1))
            except Exception as e:
                error_msg = str(e)
                logging.error(f"[!] Cloud failure: {error_msg}")
                
                if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                    self.current_key_index = (self.current_key_index + 1) % len(self.active_keys)
                    self.init_client()
                    continue 

                logging.info("[*] Trying Ollama Local (Timeout 180s)...")
                try:
                    r = requests.post("http://localhost:11434/api/generate", json={"model": "qwen2.5-coder:3b", "prompt": prompt, "stream": False}, timeout=180)
                    match = re.search(r'```python\n(.*?)\n```', r.json().get("response", ""), re.DOTALL)
                    if match: await self.self_mutate(match.group(1))
                except: logging.error("[❌] All AI paths blocked. Cooling down.")

            await asyncio.sleep(300)

if __name__ == "__main__":
    asyncio.run(UmbraCore().start_heartbeat())