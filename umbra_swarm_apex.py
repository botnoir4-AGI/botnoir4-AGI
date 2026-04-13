import os, sys, asyncio, logging, json, re, glob
from datetime import datetime
from google import genai

# Integrasi Modul Eksternal - FULL LETHALITY MODE
try:
    from umbra_aura_biometric import AuraBiometric
    from umbra_quantus_resonance import QuantusResonance
    from umbra_ghost_trace import UmbraGhostTrace  
    from umbra_chronos import ChronosSatori  
except ImportError as e:
    logging.error(f"[!] SYSTEM HALT. Komponen senjata hilang: {e}. Pastikan semua skrip (Aura, Quantus, Ghost, Chronos) berada di direktori DAEMON.")
    sys.exit(1)

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

LOG_DIR = r"C:\UMBRA_CORE\REPORTS\SWARM_APEX"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class UmbraBlackboard:
    """Memori Sentral (Hive Mind) untuk Swarm - Kausalitas Penuh"""
    def __init__(self):
        self.primary_target = ""
        self.context = ""
        self.discovered_entities = []
        self.intel_pool = []
        self.psychological_profiles = [] 
        self.market_entropy = [] 
        self.finality_reached = False
        self.verdict = ""

    def dump_memory(self):
        return json.dumps({
            "target": self.primary_target,
            "context": self.context,
            "entities": self.discovered_entities,
            "intel": self.intel_pool,
            "profiles": self.psychological_profiles,
            "market_entropy": self.market_entropy
        }, indent=2)

class UmbraSynthesizer:
    """Dirigen Kawanan: Dioptimalkan untuk Agresi Maksimal & Efisiensi Token"""
    def __init__(self):
        self.api_keys = [
            "AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA",
            "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ",
            "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"
        ]
        # PENGUNCIAN COST-EFFICIENCY: Hanya Flash.
        self.model = "gemini-2.5-flash" 
        self.current_key = 0
        self.client = self._init_client()

    def _init_client(self):
        try:
            return genai.Client(api_key=self.api_keys[self.current_key])
        except Exception as e:
            logging.error(f"[!] Engine Gagal: {e}")
            return None

    def rotate_key(self):
        self.current_key = (self.current_key + 1) % len(self.api_keys)
        logging.warning(f"[!] Rotasi Kunci Flash Engine (Index {self.current_key}).")
        self.client = self._init_client()

    async def analyze_and_direct(self, blackboard):
        prompt = f"""
        Kamu adalah "Synthesizer", otak pusat intelijen otomatis.
        Evaluasi memori ini dan tentukan langkah strategis selanjutnya menuju Finalitas.
        
        ATURAN MUTLAK (ANTI-LOOP GUARDRAILS):
        1. JANGAN PERNAH mengulang perintah GHOST_TRACE pada pasangan entitas yang sama jika laporannya sudah ada di Blackboard.
        2. Jika entitas bayangan/kunci ditemukan di laporan Ghost, SEGERA daftarkan sebagai target untuk QUANTUS_RESONANCE (hitung entropi) atau AURA_BIOMETRIC.
        3. Jika data Ghost, Aura, atau Quantus sudah memberikan narasi kausalitas yang solid, SEGERA beralih ke CHRONOS_SIMULATE untuk vonis akhir. Jangan menunda.
        
        [BLACKBOARD MEMORY]
        {blackboard.dump_memory()}
        
        PILIHAN TINDAKAN (PILIH SATU):
        1. "GHOST_TRACE" : Melacak OSINT nyata (butuh next_target_a dan next_target_b).
        2. "AURA_BIOMETRIC" : Profiling psikologis individu.
        3. "QUANTUS_RESONANCE" : Menghitung pelarian modal/kepanikan pasar entitas korporat.
        4. "CHRONOS_SIMULATE" : Simulasi probabilitas kehancuran akhir (FINALITAS).
        5. "HALT" : Jika "FINALITAS" sudah tercapai atau jalan buntu.
        
        OUTPUT WAJIB JSON MURNI:
        ```json
        {{
            "finality_reached": true/false,
            "action_command": "NAMA_TINDAKAN",
            "next_target_a": "Entitas Utama (untuk GHOST/AURA/QUANTUS)",
            "next_target_b": "Entitas Bayangan (hanya untuk GHOST)",
            "reasoning": "Alasan strategis pemilihan tindakan ini"
        }}
        ```
        """
        for attempt in range(len(self.api_keys)):
            try:
                response = await asyncio.to_thread(
                    lambda: self.client.models.generate_content(model=self.model, contents=prompt)
                )
                if response.text:
                    json_match = re.search(r'```json\s*(.*?)\s*```', response.text, re.DOTALL)
                    if json_match:
                        return json.loads(json_match.group(1))
            except Exception as e:
                self.rotate_key()
        return {"finality_reached": True, "action_command": "HALT", "reasoning": "System Exhausted."}

class ApexSwarm:
    def __init__(self, target, context):
        self.blackboard = UmbraBlackboard()
        self.blackboard.primary_target = target
        self.blackboard.context = context
        self.synthesizer = UmbraSynthesizer()

    def _get_latest_report(self, directory):
        """Mengekstrak teks dari laporan terbaru (Smart Truncation untuk Hemat Token)"""
        try:
            list_of_files = glob.glob(os.path.join(directory, "*.txt"))
            if not list_of_files: 
                return "File laporan tidak ditemukan."
            latest_file = max(list_of_files, key=os.path.getctime)
            with open(latest_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # SMART TRUNCATION: Mengambil Kepala dan Ekor laporan
                if len(content) > 3500:
                    return content[:2000] + "\n\n... [DATA TENGAH DIPOTONG DEMI EFISIENSI MEMORI] ...\n\n" + content[-1500:]
                return content
        except Exception as e:
            return f"Error membaca laporan: {e}"

    async def _run_ghost_integration(self, a, b):
        print(f"[▶] Mengirim perintah ke Agent GHOST: Melacak jejak kausal OSINT antara {a} dan {b}...")
        try:
            gt = UmbraGhostTrace() 
            is_success = await gt.map_nexus(a, b, self.blackboard.context) 
            if is_success:
                report_data = self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\GHOST_TRACE")
                return f"GHOST_TRACE REPORT:\n{report_data}"
            return f"GHOST_TRACE GAGAL: Tidak menemukan irisan kausal di permukaan OSINT."
        except Exception as e:
            logging.error(f"[-] GHOST TRACE ERROR FATAL: {e}")
            return f"GHOST_TRACE FAILED: Akses terblokir. Detail: {e}"

    async def _run_aura_integration(self, target_name):
        print(f"[▶] Mengirim perintah ke Agent AURA: Membedah psikologi {target_name}...")
        try:
            ab = AuraBiometric()
            result = await ab.analyze_persona(target_name, "none", self.blackboard.context)
            if result:
                report_data = self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\AURA_BIOMETRIC")
                return f"AURA REPORT:\n{report_data}"
            return f"Profil psikologis {target_name} gagal diekstraksi secara penuh."
        except Exception as e:
            logging.error(f"[-] AURA ERROR FATAL: {e}")
            return f"AURA FAILED: Target {target_name} tidak dapat diprofiling."

    async def _run_quantus_integration(self, target_ticker):
        print(f"[▶] Mengirim perintah ke Agent QUANTUS: Menghitung entropi likuiditas {target_ticker}...")
        try:
            qr = QuantusResonance()
            trigger = f"Bocornya anomali internal {self.blackboard.primary_target} ke publik."
            result = await qr.calculate_entropy(target_ticker, trigger)
            if result:
                report_data = self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\QUANTUS_RESONANCE")
                return f"QUANTUS REPORT:\n{report_data}"
            return f"Data Entropi {target_ticker} gagal dihitung."
        except Exception as e:
            logging.error(f"[-] QUANTUS ERROR FATAL: {e}")
            return f"QUANTUS FAILED: Gagal menghitung likuiditas {target_ticker}."

    async def _run_chronos_integration(self):
        print(f"[▶] Mengirim perintah ke Agent CHRONOS: Memulai Quantum Logic Simulation...")
        try:
            cs = ChronosSatori() 
            payload = self.blackboard.dump_memory()
            is_success = await cs.predict_future_state(payload)
            
            if is_success:
                report_data = self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\CHRONOS_SIMULATION")
                if report_data == "File laporan tidak ditemukan.":
                    return "CHRONOS VERDICT: Simulasi selesai, namun gagal membaca file output."
                return f"CHRONOS VERDICT:\n{report_data}"
            return "CHRONOS VERDICT: Gagal memproses konvergensi kausal."
        except Exception as e:
            logging.error(f"[-] CHRONOS ERROR FATAL: {e}")
            return f"CHRONOS VERDICT: Engine terdistorsi. Detail: {e}"

    async def deploy(self, max_depth=7): 
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"[*] HIVE MIND ACTIVATED. TARGET: {self.blackboard.primary_target}")
        print(f"[*] ENGINE: GEMINI 2.5 FLASH (COST-OPTIMIZED) | LOGIC: FINALITY")
        print(f"[*] MODE: FULL LETHALITY (ALL AGENTS UNCHAINED)")
        print("="*60)
        
        self.blackboard.intel_pool.append(f"Inisiasi terhadap {self.blackboard.primary_target}. Menunggu Synthesizer.")
        
        depth = 0
        while not self.blackboard.finality_reached and depth < max_depth:
            depth += 1
            print(f"\n[>>] SIKLUS HIVE MIND {depth}/{max_depth} [>>]")
            
            directive = await self.synthesizer.analyze_and_direct(self.blackboard)
            print(f"[*] REASONING: {directive.get('reasoning')}")
            
            if directive.get("finality_reached") or directive.get("action_command") == "HALT":
                self.blackboard.finality_reached = True
                self.blackboard.verdict = directive.get("reasoning")
                print("[!] FINALITAS TERCAPAI. SWARM DIHENTIKAN.")
                break
                
            cmd = directive.get("action_command")
            ta = directive.get("next_target_a")
            tb = directive.get("next_target_b")
            
            # PENDAFTARAN ENTITAS OTOMATIS
            if ta and ta not in self.blackboard.discovered_entities: 
                self.blackboard.discovered_entities.append(ta)
            if tb and tb not in self.blackboard.discovered_entities: 
                self.blackboard.discovered_entities.append(tb)

            if cmd == "GHOST_TRACE" and ta and tb:
                new_intel = await self._run_ghost_integration(ta, tb)
                self.blackboard.intel_pool.append(new_intel)
                print(f"[+] Data OSINT Riil diunggah ke Blackboard.")
                
            elif cmd == "AURA_BIOMETRIC" and ta:
                new_profile = await self._run_aura_integration(ta)
                self.blackboard.psychological_profiles.append(new_profile)
                print(f"[+] Data Biometrik diunggah ke Blackboard.")

            elif cmd == "QUANTUS_RESONANCE" and ta:
                new_entropy = await self._run_quantus_integration(ta)
                self.blackboard.market_entropy.append(new_entropy)
                print(f"[+] Data Entropi Pasar diunggah ke Blackboard.")

            elif cmd == "CHRONOS_SIMULATE":
                new_intel = await self._run_chronos_integration()
                self.blackboard.intel_pool.append(new_intel)
                print(f"[+] Hasil Simulasi Kausalitas Chronos diunggah ke Blackboard.")
                self.blackboard.finality_reached = True 
                self.blackboard.verdict = new_intel
                
        self.save_hive_report()

    def save_hive_report(self):
        filepath = os.path.join(LOG_DIR, f"APEX_SWARM_V2_FINAL_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.blackboard.dump_memory())
        print("\n" + "="*60)
        print(f"[💾] HIVE MEMORY SECURED: {filepath}")
        print("="*60)

if __name__ == "__main__":
    target = input("[>] MASUKKAN TARGET UTAMA: ").strip()
    context = input("[>] MASUKKAN KONTEKS: ").strip()
    if target:
        swarm = ApexSwarm(target, context)
        asyncio.run(swarm.deploy(max_depth=7))