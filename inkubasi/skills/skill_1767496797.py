# INTENT: ANALYZE_DATA

import requests, sys, os

def run():
    target_file = "Analisa file raw_intel.txt dan temukan 3 tren ancaman siber lalu simpan ke FINAL_REPORT.txt"
    output_file = "out.txt"
    
    print(f"[*] Intelligence Source: {target_file}")
    if not os.path.exists(target_file):
        print(f"[!] Target {target_file} missing.")
        return

    with open(target_file, 'r', encoding='utf-8') as f:
        data = f.read()

    print("[*] Processing with Dolphin-3B...")
    
    # Prompt yang sangat sederhana agar tidak error string
    payload = {
        "model": "dolphin-llama3",
        "prompt": "Analyze these news titles and list 3 cyber security trends:\n\n" + data[:2000],
        "stream": False
    }

    try:
        r = requests.post("http://localhost:11434/api/generate", json=payload, timeout=90)
        report = r.json().get('response', 'No Response')
        
        # Simpan ke file
        with open(output_file, 'w', encoding='utf-8') as f_out:
            f_out.write(report)
            
        print("-" * 30)
        print("REPORT PREVIEW:")
        print(report[:500] + "...")
        print("-" * 30)
        print(f"[SUCCESS] Finality reached: {output_file} created.")
    except Exception as e:
        print(f"[ERROR] Logic Failure: {e}")

run()
