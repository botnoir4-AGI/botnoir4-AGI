import os, sys, time, hashlib, subprocess, logging, random
from datetime import datetime

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

LOG_DIR = r"C:\UMBRA_CORE\REPORTS\RESONANCE_LOGS"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class UmbraResonance:
    def __init__(self):
        self.provocative_agents = [
            "Mozilla/5.0 (compatible; BPK-Digital-Forensics/2.0; +http://bpk.go.id)",
            "KPK-Cyber-Scout/1.1 (Automated Procurement Audit)",
            "PPATK-Financial-Trace-Bot/3.0",
            "Kejagung-Pidsus-Crawler/1.0"
        ]
        
    def _execute_shell_curl(self, url, user_agent=None):
        """Menjalankan curl via subprocess OS untuk mem-bypass batasan library Python standar."""
        cmd = ["curl", "-s", "-L", url]
        if user_agent:
            cmd.extend(["-H", f"User-Agent: {user_agent}"])
        else:
            # Default stealth mode
            cmd.extend(["-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)"])
            
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            return result.returncode, result.stdout
        except Exception as e:
            logging.error(f"[-] Shell execution failed: {e}")
            return -1, ""

    def _generate_hash(self, data):
        return hashlib.sha256(data.encode('utf-8')).hexdigest()

    def _save_log(self, target, status, note):
        filename = datetime.now().strftime("%Y%m%d_%H%M%S") + "_VIBRATION.txt"
        filepath = os.path.join(LOG_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"=== UMBRA RESONANCE: SEISMIC PING ===\n")
            f.write(f"TARGET: {target}\n")
            f.write(f"STATUS: {status}\n")
            f.write(f"NOTE: {note}\n")
            f.write("="*50 + "\n")
        logging.info(f"[💾] Log Resonansi tersimpan: {filename}")

    def inject_vibration(self, url, duration_minutes=10, interval_seconds=30):
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"[*] MENGINISIALISASI UMBRA RESONANCE...")
        print(f"[*] TARGET JARING: {url}")
        print(f"[*] MENGUKUR BASELINE (STEALTH PING)...")
        
        # 1. Baseline Measurement
        code, baseline_html = self._execute_shell_curl(url)
        if code != 0 or not baseline_html:
            print("[!] Target tidak merespons atau dilindungi mitigasi DDoS tingkat tinggi.")
            return

        baseline_hash = self._generate_hash(baseline_html)
        print(f"[+] Baseline Hash Terkunci: {baseline_hash[:15]}...")

        print(f"\n[!] MEMULAI INJEKSI VIBRASI (PROVOCATIVE PING)")
        print(f"[*] Menembakkan identitas forensik palsu secara berkala...")
        
        end_time = time.time() + (duration_minutes * 60)
        iteration = 1
        
        while time.time() < end_time:
            agent = random.choice(self.provocative_agents)
            print(f"   [Iterasi {iteration}] Injecting payload -> {agent.split('/')[0]}...")
            
            ping_code, ping_html = self._execute_shell_curl(url, user_agent=agent)
            
            if ping_code != 0:
                alert_msg = f"TARGET MEMBLOKIR KONEKSI (Error/Timeout). Indikasi Paranoia/WAF Manual diaktifkan!"
                print(f"\n[!!!] RESONANSI TERDETEKSI: {alert_msg}")
                self._save_log(url, "CONNECTION_BLOCKED", alert_msg)
                break
                
            current_hash = self._generate_hash(ping_html)
            if current_hash != baseline_hash:
                alert_msg = f"PERUBAHAN DATA/METADATA TERDETEKSI SAAT DI-PING OLEH {agent.split('/')[0]}! Hash berubah."
                print(f"\n[!!!] RESONANSI TERDETEKSI: {alert_msg}")
                self._save_log(url, "DATA_MUTATION", alert_msg)
                
                # Update baseline agar tidak looping error
                baseline_hash = current_hash 
            else:
                print("   [-] Status: Jaring stabil. Tidak ada reaksi.")

            iteration += 1
            # Randomize interval slightly to avoid algorithmic detection
            time.sleep(interval_seconds + random.uniform(-5, 5))
            
        print("\n[*] OPERASI VIBRASI SELESAI.")

if __name__ == "__main__":
    ur = UmbraResonance()
    print("""
    ██╗   ██╗███╗   ███╗██████╗ ██████╗  █████╗ 
    ██║   ██║████╗ ████║██╔══██╗██╔══██╗██╔══██╗
    ██║   ██║██╔████╔██║██████╔╝██████╔╝███████║
    ██║   ██║██║╚██╔╝██║██╔══██╗██╔══██╗██╔══██║
    ╚██████╔╝██║ ╚═╝ ██║██████╔╝██║  ██║██║  ██║
     ╚═════╝ ╚═╝     ╚═╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝
    [ RESONANCE ENGINE : SEISMIC PING MODULE ]
    """)
    target_url = input("[>] Masukkan URL Target (misal: halaman tender LPSE/File PDF): ").strip()
    if target_url:
        ur.inject_vibration(target_url, duration_minutes=5, interval_seconds=15)