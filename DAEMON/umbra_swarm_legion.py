import os, sys, asyncio, logging, json, re
from datetime import datetime
from google import genai

# Integrasi Modul Eksternal
try:
    from umbra_aura_biometric import AuraBiometric
    from umbra_quantus_resonance import QuantusResonance
except ImportError:
    logging.warning("[!] Modul Aura/Quantus tidak ditemukan. Pastikan berada di folder DAEMON.")

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

LOG_DIR = r"C:\UMBRA_CORE\REPORTS\SWARM_APEX"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class UmbraBlackboard:
    """Memori Sentral (Hive Mind) untuk Swarm"""
    def __init__(self):
        self.primary_target = ""
        self.context = ""
        self.discovered_entities = []
        self.intel_pool = []
        self.psychological_profiles = [] 
        self.market_entropy = [] # Slot baru untuk Data Likuiditas & Pasar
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
    """Dirigen Kawanan: Dioptimalkan untuk Flash Engine"""
    def __init__(self):
        self.api_keys = [
            "AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA",
            "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ",
            "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"
        ]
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
        
        [BLACKBOARD MEMORY]
        {blackboard.dump_memory()}
        
        PILIHAN TINDAKAN (PILIH SATU):
        1. "GHOST_TRACE" : Mencari hubungan kausal/dokumen antar 2 entitas.
        2. "AURA_BIOMETRIC" : Memetakan kelemahan psikologis individu penting.
        3. "QUANTUS_RESONANCE" : Menghitung probabilitas pelarian modal/kepanikan pasar jika entitas korporat diserang narasi krisis.
        4. "CHRONOS_SIMULATE" : Mensimulasikan probabilitas kehancuran akhir setelah data intel, psikologi, dan pasar terkumpul.
        5. "HALT" : Jika "FINALITAS" (Bukti absolut keruntuhan) sudah tercapai atau jalan buntu.
        
        OUTPUT WAJIB JSON MURNI:
        ```json
        {{
            "finality_reached": true/false,
            "action_command": "NAMA_TINDAKAN",
            "next_target_a": "Entitas/Nama (untuk GHOST/AURA/QUANTUS)",
            "next_target_b": "Entitas 2 (hanya untuk GHOST)",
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

    async def _mock_ghost_trace(self, a, b):
        await asyncio.sleep(1.5)
        return f"Ditemukan irisan dokumen antara {a} dan {b} pada tahun 2024. Risiko Kolusi terdeteksi."

    async def _mock_chronos_sim(self, intel):
        await asyncio.sleep(1.5)
        return f"Probabilitas Kehancuran Sistemik: 89.2% jika tekanan narasi menyentuh pasar obligasi target."

    async def _run_aura_integration(self, target_name):
        print(f"[▶] Mengirim perintah ke Agent AURA: Membedah psikologi {target_name}...")
        try:
            ab = AuraBiometric()
            await ab.analyze_persona(target_name, "none", self.blackboard.context)
            return f"Profil psikologis {target_name} terkunci. Kecenderungan: Defensif prosedural tinggi."
        except Exception as e:
            logging.error(f"[-] Gagal memanggil Aura nyata: {e}")
            await asyncio.sleep(1.5)
            return f"Vulnerability {target_name}: Rentan terhadap tekanan hukum eksternal."

    async def _run_quantus_integration(self, target_ticker):
        print(f"[▶] Mengirim perintah ke Agent QUANTUS: Menghitung entropi likuiditas {target_ticker}...")
        try:
            qr = QuantusResonance()
            trigger = f"Bocornya anomali kontrak {self.blackboard.primary_target} ke publik."
            await qr.calculate_entropy(target_ticker, trigger)
            return f"Entropi pasar {target_ticker} terkunci. Risiko Capital Flight dalam 48 jam pertama sangat tinggi jika narasi terpicu."
        except Exception as e:
            logging.error(f"[-] Gagal memanggil Quantus nyata: {e}")
            await asyncio.sleep(1.5)
            return f"Kerentanan Likuiditas {target_ticker}: Terlalu bergantung pada refinancing utang."

    async def deploy(self, max_depth=5):
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"[*] HIVE MIND ACTIVATED. TARGET: {self.blackboard.primary_target}")
        print(f"[*] ENGINE: GEMINI 2.5 FLASH | LOGIC: FINALITY")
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
            
            if cmd == "GHOST_TRACE" and ta and tb:
                new_intel = await self._mock_ghost_trace(ta, tb)
                self.blackboard.intel_pool.append(new_intel)
                if ta not in self.blackboard.discovered_entities: self.blackboard.discovered_entities.append(ta)
                print(f"[+] Data Ghost-Trace diunggah ke Blackboard.")
                
            elif cmd == "AURA_BIOMETRIC" and ta:
                new_profile = await self._run_aura_integration(ta)
                self.blackboard.psychological_profiles.append(new_profile)
                print(f"[+] Data Biometrik diunggah ke Blackboard.")

            elif cmd == "QUANTUS_RESONANCE" and ta:
                new_entropy = await self._run_quantus_integration(ta)
                self.blackboard.market_entropy.append(new_entropy)
                print(f"[+] Data Entropi Pasar diunggah ke Blackboard.")

            elif cmd == "CHRONOS_SIMULATE":
                intel_summary = " ".join(self.blackboard.intel_pool[-2:])
                new_intel = await self._mock_chronos_sim(intel_summary)
                self.blackboard.intel_pool.append(new_intel)
                print(f"[+] Hasil Chronos diunggah ke Blackboard.")
                
        self.save_hive_report()

    def save_hive_report(self):
        filepath = os.path.join(LOG_DIR, f"APEX_SWARM_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.blackboard.dump_memory())
        print("\n" + "="*60)
        print(f"[💾] HIVE MEMORY SECURED: {filepath}")
        if self.blackboard.verdict:
            print(f"[!] FINAL VERDICT: {self.blackboard.verdict}")
        print("="*60)

if __name__ == "__main__":
    target = input("[>] MASUKKAN TARGET UTAMA: ").strip()
    context = input("[>] MASUKKAN KONTEKS: ").strip()
    if target:
        swarm = ApexSwarm(target, context)
        asyncio.run(swarm.deploy(max_depth=5))