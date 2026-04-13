import os, json, time, requests
from datetime import datetime

CORE_DIR = r"C:\UMBRA_CORE"
INTEL_DIR = os.path.join(CORE_DIR, "INTEL")
GATEWAY_URL = "http://localhost:8001/v1/chat/completions"
os.makedirs(INTEL_DIR, exist_ok=True)

def execute_recon(query):
    print(f"[*] SCOUT: Memulai perburuan data: {query}")
    # Gabungkan instruksi jadi satu string prompt tunggal
    full_prompt = (
        f"Lakukan OSINT Deep-Dive 2026: {query}. "
        "Fokus pada data teknis, aktor, dan pola. "
        "Berikan output RINGKAS dalam format JSON: { 'target': '...', 'findings': '...', 'risk_level': '...' }. "
        "JANGAN BERIKAN TEKS PENJELASAN LAIN, HANYA JSON."
    )
    
    try:
        # Payload disesuaikan dengan kebutuhan umbra_api_new.py
        payload = {
            "prompt": full_prompt
        }
        
        response = requests.post(GATEWAY_URL, json=payload, timeout=120)
        raw_res = response.json()
        
        # Gateway biasanya langsung balikin field 'choices' atau 'output'
        # Tergantung versi umbra_api_new.py lo, kita handle dua-duanya
        if 'choices' in raw_res:
            res_content = raw_res['choices'][0]['message']['content']
        elif 'output' in raw_res:
            res_content = raw_res['output']
        else:
            # Jika respon aneh, simpan raw-nya buat audit
            res_content = str(raw_res)

        filename = f"RECON_{int(time.time())}.txt"
        with open(os.path.join(INTEL_DIR, filename), "w", encoding="utf-8") as f:
            f.write(res_content)
            
        return res_content
            
    except Exception as e:
        return f"ERROR_SCOUT_FATAL: {str(e)}"

if __name__ == "__main__":
    # Test mode jika dijalankan manual
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "Tren Keamanan Siber Indonesia 2026"
    print(execute_recon(target))