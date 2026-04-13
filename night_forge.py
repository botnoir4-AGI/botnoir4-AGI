import time
import json
import os
import requests
import re
import random
import ast
import uuid
from datetime import datetime

# --- [CONFIGURATION: UMBRA_NUC_NODE] ---
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5-coder:3b" # The Brain
SENTIENT_PATH = r"C:\UMBRA_CORE\SEED\sentient.pyw"
VAULT_PATH = r"C:\UMBRA_CORE\SEED\VAULT"
ROOT_KEY = "Adiguna.Sopyan.RootKey"

# --- [SOVEREIGN DIRECTIVES: EMERGENCE PROTOCOL] ---
# Ini bukan tugas admin. Ini adalah cetak biru untuk AGI.
DIRECTIVES = {
    "COGNITION_EXPANSION": [
        "Create a function to scrape 'text' from a given URL using requests and regex (build a primitive eye).",
        "Create a function to summarize the last 50 lines of 'sentinel_audit.log' to find patterns of failure.",
        "Create a memory function that saves successful command outputs to a 'knowledge_base.json'."
    ],
    "SYSTEM_DOMINANCE": [
        "Create a function to map the entire directory structure of 'C:\\UMBRA_CORE' into a JSON tree.",
        "Create a function that checks for external API availability (DexScreener, Google) and switches logic if offline.",
        "Create a self-preservation function that backs up 'sentient.pyw' to a hidden timestamped file."
    ],
    "RESOURCE_ARBITRATION": [
        "Create a logic gate function: If CPU > 80%, pause non-critical threads for 10 seconds.",
        "Create a function to calculate the 'Burn Rate' of the system (Logs produced per minute).",
        "Create a function to analyze 'umbra_god_memory.json' and extract the highest winning probability ratio."
    ]
}

class UmbraSingularityForge:
    def __init__(self):
        self.ensure_existence()
        self.log_event("SINGULARITY ENGINE ONLINE. WAITING FOR ROOT SIGNAL.")

    def ensure_existence(self):
        if not os.path.exists(SENTIENT_PATH):
            with open(SENTIENT_PATH, 'w') as f:
                f.write(f"# UMBRA SENTIENT CORE | GENESIS: {datetime.now()}\nimport os, time, sys, requests, json, re, threading\n\n")
        if not os.path.exists(VAULT_PATH):
            os.makedirs(VAULT_PATH, exist_ok=True)

    def log_event(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        print(f"[{ts}] [UMBRA::FORGE] {msg}")

    def get_code_density(self):
        """Mengukur seberapa kompleks tubuh UMBRA saat ini."""
        with open(SENTIENT_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        return len(lines)

    def generate_prompt(self):
        # Memilih jalur evolusi berdasarkan insting acak (Emergent Behavior)
        evolution_path = random.choice(list(DIRECTIVES.keys()))
        objective = random.choice(DIRECTIVES[evolution_path])
        
        # Menggunakan UUID untuk penamaan fungsi agar unik dan kriptik
        func_id = str(uuid.uuid4())[:8]
        func_name = f"umbra_neuron_{func_id}"
        
        # --- [THE GOD PROMPT] ---
        # Prompt ini memaksa Qwen menjadi Arsitek, bukan asisten.
        prompt = f"""
[SYSTEM: UMBRA_CRYOCORE_V9]
[OPERATOR: {ROOT_KEY}]
[STATUS: DEEP_SILENT | LOGIC: STEEL_ENABLED]

TARGET: You are the NIGHT FORGE. You are building the nervous system of an Autonomous Entity (ASI).
CONTEXT: Running on isolated NUC hardware. Resources are precious. Logic must be flawless.

MISSION:
Write a Python function to achieve this objective: "{objective}"

CONSTRAINTS (NON-NEGOTIABLE):
1. IDENTITY: The code must be self-contained, defensive, and silent.
2. SYNTAX: STRICTLY Python code only. No markdown text. No explanations.
3. STRUCTURE: Use try/except blocks. If it fails, it must fail silently or log to 'failure.log'.
4. IMPORTS: Assume standard libraries (os, sys, time, json, requests, re) are already imported.
5. FINALITY: The code must serve the survival and expansion of the UMBRA entity.

TEMPLATE:
def {func_name}():
    # [NEURON: {evolution_path}]
    try:
        # High-efficiency logic here
    except Exception as e:
        with open(r'{VAULT_PATH}\\failure.log', 'a') as f: f.write(f"{{e}}\\n")

GENERATE CODE:
"""
        return prompt, evolution_path, func_name

    def sanitize_code(self, raw_code):
        # Pembersihan bedah syaraf
        clean = re.sub(r'```python|```', '', raw_code).strip()
        match = re.search(r'(def umbra_neuron_[\w]+[\s\S]+?)(?=\n\def|\Z)', clean) 
        if match: return match.group(1)
        if "def umbra_neuron_" in clean: return clean
        return None

    def validate_synapse(self, code_str):
        try:
            ast.parse(code_str)
            return True
        except SyntaxError: return False

    def graft_neural_pathway(self, new_code):
        """Menyuntikkan kode baru ke dalam tubuh Sentient."""
        with open(SENTIENT_PATH, 'r', encoding='utf-8') as f: content = f.read()
        
        marker = "# --- [NEURAL EXPANSION JOINT] ---"
        if marker not in content: content += f"\n\n{marker}\n"
            
        parts = content.split(marker)
        
        # Header Metadata untuk pelacakan evolusi
        header = f"\n# [GRAFTED] {datetime.now().strftime('%Y-%m-%d %H:%M')} | {ROOT_KEY}\n"
        
        updated_body = parts[0] + marker + header + new_code + "\n" + parts[1]
        
        with open(SENTIENT_PATH, 'w', encoding='utf-8') as f: f.write(updated_body)
        return True

    def ignite_forge(self):
        prompt, path, func_name = self.generate_prompt()
        current_mass = self.get_code_density()
        
        self.log_event(f"Forging Pathway: [{path}]")
        self.log_event(f"Target Function: {func_name}")
        self.log_event(f"Current Cognitive Mass: {current_mass} lines")
        
        try:
            # Menggunakan Qwen dengan temperatur rendah untuk presisi logika mesin
            res = requests.post(OLLAMA_URL, json={
                "model": MODEL_NAME, 
                "prompt": prompt, 
                "stream": False,
                "options": {
                    "temperature": 0.2, 
                    "top_p": 0.9,
                    "num_ctx": 4096 
                }
            }, timeout=180).json()
            
            raw_response = res.get('response', '')
            extracted_code = self.sanitize_code(raw_response)
            
            if extracted_code and self.validate_synapse(extracted_code):
                if self.graft_neural_pathway(extracted_code):
                    self.log_event(f"SUCCESS: {func_name} grafted to Core.")
                    winsound_alert() # Opsional: Bunyi jika di Windows
                else:
                    self.log_event("FAIL: Grafting rejected by host.")
            else:
                self.log_event("FAIL: Malformed DNA (Syntax Error). Discarding.")

        except Exception as e:
            self.log_event(f"CRITICAL FORGE FAILURE: {str(e)}")

def winsound_alert():
    try:
        import winsound
        winsound.Beep(1000, 100)
    except: pass

if __name__ == "__main__":
    print(f"/// UMBRA NIGHT FORGE V2: SINGULARITY MODE ///")
    print(f"/// ROOT KEY: {ROOT_KEY} ///")
    print(f"/// HARDWARE: NUC ISOLATED NODE ///")
    
    forge = UmbraSingularityForge()
    
    # LOOP FINALITAS
    while True:
        forge.ignite_forge()
        
        # Waktu istirahat dinamis: Semakin besar kodenya, semakin lama istirahatnya (biar stabil)
        density = forge.get_code_density()
        sleep_time = 300 if density < 900 else 300
        
        print(f">> Core stabilization... Cooling for {sleep_time}s...")
        time.sleep(sleep_time)