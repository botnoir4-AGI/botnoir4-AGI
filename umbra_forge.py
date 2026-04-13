import os
import sys
import requests
import json

# Konfigurasi Path
TOOLS_DIR = r"C:\UMBRA_CORE\TOOLS"
GATEWAY_URL = "http://localhost:8001/v1/chat/completions"

def generate_tool(intent):
    print(f"[*] INITIATING FORGE: {intent}")
    
    # Prompt khusus untuk memaksa Gemini mengeluarkan RAW CODE saja
    forge_prompt = f"""
    You are the UMBRA FORGE MODULE. 
    Your task: Create a standalone Python script for this intent: '{intent}'.
    Constraints:
    1. Use only standard libraries or common ones like requests, bs4, psutil.
    2. The output MUST be ONLY the Python code. No explanations.
    3. Include error handling.
    4. Save as a functional script.
    """

    try:
        # Panggil otak Gemini lewat gateway lo sendiri
        response = requests.post(GATEWAY_URL, json={
            "prompt": forge_prompt,
            "reset_context": True
        })
        
        raw_code = response.json().get('content', '')
        
        # Ekstraksi kode (bersihkan dari markdown ```python if any)
        if "```python" in raw_code:
            raw_code = raw_code.split("```python")[1].split("```")[0]
        elif "```" in raw_code:
            raw_code = raw_code.split("```")[1].split("```")[0]

        # Buat nama file otomatis berdasarkan intent (simpel)
        file_name = f"auto_{intent.replace(' ', '_')[:20]}.py".lower()
        file_path = os.path.join(TOOLS_DIR, file_name)

        # Simpan ke folder TOOLS
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(raw_code.strip())

        print(f"[+] FORGE SUCCESS: Tool created at {file_path}")
        return file_name

    except Exception as e:
        print(f"[!] FORGE FAILURE: {str(e)}")
        return None

if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_intent = " ".join(sys.argv[1:])
        generate_tool(user_intent)
    else:
        print("ERROR: No intent provided.")