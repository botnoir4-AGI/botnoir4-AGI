"""
UMBRA COMMANDER v3.6 — POINT-TO-POINT AUTONOMOUS
Eksekutor brutal tanpa loop.
"""

import os, sys, json, asyncio, subprocess
import requests
import chromadb

# ==========================================
# KONFIGURASI ABSOLUT
# ==========================================
CORE_DIR       = r"C:\UMBRA_CORE"
BRIDGE_CMD     = os.path.join(CORE_DIR, "bridge_cmd.tmp")
BRIDGE_REPLY   = os.path.join(CORE_DIR, "bridge_reply.tmp")
GATEWAY_URL    = "http://127.0.0.1:8001/v1/chat/completions"
MAX_RETRIES    = 5

os.makedirs(CORE_DIR, exist_ok=True)

# ==========================================
# FUNGSI EKSEKUSI (SIMPLIFIED FOR STABILITY)
# ==========================================
def extract_code(text):
    if "```python" in text:
        return text.split("```python")[1].split("```")[0].strip()
    return text.strip()

async def execute_system(code, original_intent=""):
    print(f"\n[⚡] MENGEKSEKUSI KODE DI NUC...")
    try:
        # Tulis kode ke file temp untuk dieksekusi
        script_path = os.path.join(CORE_DIR, "temp_exec.py")
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(code)
        
        # Eksekusi dengan subprocess
        result = subprocess.run(
            [sys.executable, script_path], 
            capture_output=True, text=True, timeout=60
        )
        
        output = result.stdout
        if result.stderr:
            output += f"\n[ERROR]\n{result.stderr}"
            
        return output if output.strip() else "[OK] Kode dieksekusi tanpa output layar."
    except Exception as e:
        return f"[FATAL EXCEPTION] {str(e)}"

# ==========================================
# BRIDGE WATCHER (ANTI-LOOP)
# ==========================================
async def bridge_watcher():
    print("[*] Bridge Watcher AKTIF. Menunggu instruksi otonom...")
    while True:
        if os.path.exists(BRIDGE_CMD):
            try:
                await asyncio.sleep(0.3) # Tunggu WA selesai menulis
                
                with open(BRIDGE_CMD, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                # [CRITICAL] LANGSUNG HAPUS FILE AGAR TIDAK LOOP
                try:
                    os.remove(BRIDGE_CMD)
                except Exception as e:
                    print(f"[!] Gagal menghapus {BRIDGE_CMD}: {e}")
                    await asyncio.sleep(1)
                    continue

                intent = data.get("body", "")
                sender = data.get("sender", "UNKNOWN")
                raw_code = data.get("code", "")

                print(f"\n{'='*50}")
                print(f"[!] INSTRUKSI MASUK DARI: {sender}")
                print(f"[{intent}]")
                
                code = extract_code(raw_code)
                result = await execute_system(code, intent)
                
                print(f"[+] Eksekusi selesai. Mengirim balasan ke WA...")
                
                # Tulis balasan untuk dibaca WA
                reply_payload = {"output": result}
                with open(BRIDGE_REPLY, "w", encoding="utf-8") as f:
                    json.dump(reply_payload, f)

            except Exception as e:
                print(f"[BRIDGE_ERR] {str(e)}")

        await asyncio.sleep(1)

# ==========================================
# BOOT SEQUENCE
# ==========================================
async def main():
    os.system("cls" if os.name == "nt" else "clear")
    print("=" * 60)
    print(" UMBRA COMMANDER — POINT-TO-POINT ACTIVE")
    print("=" * 60)
    await bridge_watcher()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Commander dimatikan.")