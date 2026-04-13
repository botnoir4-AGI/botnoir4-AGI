import os, sys, asyncio, logging, json, re, glob, subprocess
from datetime import datetime
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

LOG_DIR = r"C:\UMBRA_CORE\REPORTS\SWARM_APEX"
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class UmbraBlackboard:
    def __init__(self):
        self.primary_target = ""
        self.context = ""
        self.discovered_entities = []
        self.intel_pool = []
        self.finality_reached = False
        self.verdict = ""

    def dump_memory(self):
        return json.dumps({
            "target": self.primary_target,
            "context": self.context,
            "entities": self.discovered_entities,
            "intel_summary": [intel[:500] + "..." for intel in self.intel_pool[-3:]] # Hanya baca 3 intel terakhir agar tidak over-token
        }, indent=2)

class UmbraSynthesizer:
    def __init__(self):
        self.api_keys = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
        self.models = ["gemini-2.5-flash","gemini-2.5-flash-lite"]
        self.current_key = 0
        self.current_model = 0
        self.client = self._init_client()

    def _init_client(self):
        try: return genai.Client(api_key=self.api_keys[self.current_key])
        except Exception: return None

    def rotate_hydra(self, error_str):
        if "429" in str(error_str): self.current_key = (self.current_key + 1) % len(self.api_keys)
        else: self.current_model = (self.current_model + 1) % len(self.models)
        self.client = self._init_client()

    async def analyze_and_direct(self, blackboard):
        prompt = f"""Kamu adalah APEX SYNTHESIZER. Orkestrator dari mesin intelijen otonom.
        Tujuanmu: Capai FINALITAS kausalitas pada target.
        
        [BLACKBOARD MEMORY]
        {blackboard.dump_memory()}
        
        PILIHAN TINDAKAN:
        1. "CIVITAS_AUDIT" : Membedah kebijakan/proyek/tender.
        2. "GHOST_TRACE" : Melacak jejak bayangan.
        3. "AURA_BIOMETRIC" : Profiling psikologis individu.
        4. "QUANTUS_RESONANCE" : Audit sentimen dan likuiditas.
        5. "CHRONOS_SIMULATE" : Jalankan simulasi kehancuran 10.000 iterasi.
        6. "UMBRA_CRAWLER" : Melakukan crawling mendalam langsung ke URL tanpa mesin pencari.
        7. "NEXUS_STRIKE" : PENGHANCURAN. Hanya gunakan ini SETELAH Chronos menjatuhkan Vonis.
        8. "HALT" : Finalitas tercapai, atau mentok tanpa data.
        
        [!] PROTOKOL ANTI-LOOPING (WAJIB PATUH):
        Jika kamu sudah mengeksekusi satu tindakan (misal UMBRA_CRAWLER) pada siklus sebelumnya, tetapi Blackboard Memory belum menunjukkan data baru, JANGAN MENGULANG perintah yang sama. Pilih agen lain, atau pilih HALT jika sistem sudah kehabisan arah investigasi.
        
        OUTPUT WAJIB JSON MURNI:
        ```json
        {{
            "finality_reached": false,
            "action_command": "NAMA_TINDAKAN",
            "next_target_a": "Entitas/Kebijakan/URL",
            "next_target_b": "Entitas Bayangan (jika Ghost)",
            "reasoning": "Alasan taktis yang tidak boleh sama dengan siklus sebelumnya"
        }}
        ```"""
        
        for _ in range(6):
            try:
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model=self.models[self.current_model], contents=prompt))
                if res.text:
                    match = re.search(r'```json\s*(.*?)\s*```', res.text, re.DOTALL)
                    if match: return json.loads(match.group(1))
            except Exception as e:
                self.rotate_hydra(e)
        return {"finality_reached": True, "action_command": "HALT", "reasoning": "System Exhausted."}

class ApexSwarm:
    def __init__(self, target, context):
        self.blackboard = UmbraBlackboard()
        self.blackboard.primary_target = target
        self.blackboard.context = context
        self.synthesizer = UmbraSynthesizer()

    def _get_latest_report(self, directory):
        try:
            files = glob.glob(os.path.join(directory, "*.txt"))
            if not files: return "Nihil."
            with open(max(files, key=os.path.getctime), 'r', encoding='utf-8') as f: return f.read()
        except: return "Gagal membaca laporan."

    async def _execute_agent(self, script_name, input_data):
        print(f"  [>] Menjalankan Agent: {script_name}")
        try:
            process = await asyncio.create_subprocess_exec(
                sys.executable, os.path.join(r"C:\UMBRA_CORE\DAEMON", script_name),
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            if script_name in ["umbra_civitas.py", "umbra_veritas.py", "umbra_chronos.py"]:
                input_str = f"{input_data}\nSELESAI\n"
            elif script_name == "umbra_ghost_trace.py":
                input_str = f"{input_data}\n"
            else:
                input_str = f"{input_data}\n"
                
            stdout, stderr = await process.communicate(input=input_str.encode('utf-8'))
            
            if process.returncode != 0:
                logging.error(f"  [-] Agent {script_name} Gagal. Error: {stderr.decode('utf-8').strip()}")
                return False
            return True
        except Exception as e:
            logging.error(f"  [-] Kesalahan Subprocess: {e}")
            return False

    async def deploy(self, max_depth=10): 
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"[*] APEX SWARM v3.1 (ISOLATED EXECUTION). TARGET: {self.blackboard.primary_target}")
        print("="*80)
        
        depth = 0
        while not self.blackboard.finality_reached and depth < max_depth:
            depth += 1
            print(f"\n[>>] SIKLUS SWARM {depth}/{max_depth} [>>]")
            
            directive = await self.synthesizer.analyze_and_direct(self.blackboard)
            cmd = directive.get("action_command")
            ta = directive.get("next_target_a")
            tb = directive.get("next_target_b")
            print(f"[*] KEPUTUSAN SYNTHESIZER: {cmd}")
            print(f"[*] REASONING: {directive.get('reasoning')}")
            
            if directive.get("finality_reached") or cmd == "HALT":
                self.blackboard.finality_reached = True
                print("\n[!] FINALITAS TERCAPAI ATAU SISTEM DIHENTIKAN.")
                break

            if ta and ta not in self.blackboard.discovered_entities: self.blackboard.discovered_entities.append(ta)
            if tb and tb not in self.blackboard.discovered_entities: self.blackboard.discovered_entities.append(tb)

            # --- ISOLATED EXECUTION VIA SUBPROCESS ---
            try:
                if cmd == "CIVITAS_AUDIT" and ta:
                    success = await self._execute_agent("umbra_civitas.py", ta)
                    if success: self.blackboard.intel_pool.append(f"CIVITAS AUDIT ({ta}):\n" + self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\CIVITAS_AUDIT"))
                
                elif cmd == "GHOST_TRACE" and ta and tb:
                    success = await self._execute_agent("umbra_ghost_trace.py", f"{ta}\n{tb}")
                    if success: self.blackboard.intel_pool.append(f"GHOST TRACE ({ta}-{tb}):\n" + self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\GHOST_TRACE"))
                    
                elif cmd == "AURA_BIOMETRIC" and ta:
                    success = await self._execute_agent("umbra_aura_biometric.py", ta)
                    if success: self.blackboard.intel_pool.append(f"AURA PROFILING ({ta}):\n" + self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\AURA_BIOMETRIC"))

                elif cmd == "QUANTUS_RESONANCE" and ta:
                    success = await self._execute_agent("umbra_quantus_resonance.py", ta)
                    if success: self.blackboard.intel_pool.append(f"QUANTUS RESONANCE ({ta}):\n" + self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\QUANTUS_RESONANCE"))

                elif cmd == "UMBRA_CRAWLER" and ta:
                    success = await self._execute_agent("umbra_crawler.py", ta)
                    if success: 
                        latest = self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\CRAWLER_LOGS")
                        self.blackboard.intel_pool.append(f"DEEP CRAWL REPORT ({ta}):\n" + latest)

                elif cmd == "CHRONOS_SIMULATE":
                    intel_combined = "\n".join(self.blackboard.intel_pool)
                    success = await self._execute_agent("umbra_chronos.py", intel_combined)
                    if success: 
                        self.blackboard.verdict = self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\CHRONOS_SIMULATION")
                        self.blackboard.intel_pool.append(f"CHRONOS VERDICT:\n" + self.blackboard.verdict)
                        print("\n[!] CHRONOS TELAH MENJATUHKAN VONIS. MENUNGGU KEPUTUSAN AGRESI...")

                elif cmd == "NEXUS_STRIKE":
                    if not self.blackboard.verdict:
                        print("[-] Gagal mengeksekusi Strike: Vonis Chronos belum tersedia di Blackboard.")
                        continue
                    payload = f"{self.blackboard.primary_target}|||{self.blackboard.verdict}"
                    success = await self._execute_agent("umbra_nexus_aggression.py", payload)
                    if success:
                        strike_plan = self._get_latest_report(r"C:\UMBRA_CORE\REPORTS\NEXUS_AGGRESSION")
                        self.blackboard.intel_pool.append(f"NEXUS STRIKE INITIATED:\n" + strike_plan)
                        self.blackboard.finality_reached = True
                        print("\n[☠] NEXUS OF AGGRESSION TELAH DILEPASKAN. SIKLUS BERAKHIR.")
                        break

            except Exception as e:
                logging.error(f"[-] KEGAGALAN ISOLASI AGEN: {e}")
            
            # [PATCH] THROTTLING: Jeda napas mesin agar tidak terkena Rate Limit 429
            await asyncio.sleep(6) 
            
        self.save_hive_report()

    def save_hive_report(self):
        filepath = os.path.join(LOG_DIR, f"OMNISCIENT_SWARM_FINAL_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(json.dumps({"TARGET": self.blackboard.primary_target, "VERDICT": self.blackboard.verdict}, indent=2))
        print(f"\n[💾] SWARM VERDICT SECURED: {filepath}")

if __name__ == "__main__":
    target = input("[>] MASUKKAN TARGET UTAMA (Nama/Kebijakan/URL): ").strip()
    context = input("[>] MASUKKAN KONTEKS AWAL: ").strip()
    if target: asyncio.run(ApexSwarm(target, context).deploy())