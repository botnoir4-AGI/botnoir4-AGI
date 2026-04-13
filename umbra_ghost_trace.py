import os, sys, asyncio, logging, re, webbrowser, subprocess
import urllib.parse
from datetime import datetime
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

CORE_DIR = r"C:\UMBRA_CORE\DAEMON"
REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\GHOST_TRACE"
os.makedirs(REPORTS_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class UmbraGhostTrace:
    def __init__(self):
        # Hydra Matrix
        self.api_keys = [
            "AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA",
            "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ",
            "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"
        ]
        self.models = ["gemini-2.5-pro", "gemini-2.5-flash"]
        self.current_key_index = 0
        self.current_model_index = 0
        self.client = None
        self._init_client()

    def _init_client(self):
        try:
            self.client = genai.Client(api_key=self.api_keys[self.current_key_index])
            logging.info(f"[*] UGT Node Aktif: Key-{self.current_key_index} | Engine: {self.models[self.current_model_index]}")
        except Exception as e:
            logging.error(f"[!] Gagal inisialisasi node: {e}")

    def rotate_hydra_matrix(self, error_msg):
        error_str = str(error_msg)
        if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
            self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
            logging.warning(f"[!] Limitasi Terdeteksi. Rotasi Kunci (Index {self.current_key_index}).")
            if self.current_key_index == 0:
                self.current_model_index = (self.current_model_index + 1) % len(self.models)
                logging.warning(f"[!] Eskalasi Engine ke: {self.models[self.current_model_index]}.")
        else:
            self.current_model_index = (self.current_model_index + 1) % len(self.models)
            logging.warning(f"[!] Distorsi Logika. Eskalasi Engine ke: {self.models[self.current_model_index]}.")
        self._init_client()

    def _execute_shell_recon(self, target):
        """Mengeksekusi subprocess shell untuk Network Recon dasar jika target adalah domain/IP."""
        # Validasi sederhana apakah target terlihat seperti domain/IP
        if "." in target and " " not in target:
            logging.info(f"[*] Subprocess OS diaktifkan: Memindai DNS/IP untuk {target}...")
            try:
                # Menggunakan nslookup (Windows) atau host (Linux/Mac)
                cmd = ["nslookup", target] if os.name == "nt" else ["host", target]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    logging.info("[+] Data Shell Recon berhasil diekstrak.")
                    return f"RAW SHELL RECON DATA:\n{result.stdout.strip()}"
            except Exception as e:
                logging.warning(f"[-] Shell Recon gagal atau timeout: {e}")
        return "SHELL RECON: Target bukan domain/IP atau pemindaian diabaikan."

    def _save_report(self, entity_a, entity_b, report_text):
        try:
            clean_a = re.sub(r'[\\/*?:"<>|]', "", entity_a).replace(" ", "_")[:20]
            clean_b = re.sub(r'[\\/*?:"<>|]', "", entity_b).replace(" ", "_")[:20]
            timestamp_file = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(REPORTS_DIR, f"UGT_{clean_a}_VS_{clean_b}_{timestamp_file}.txt")
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"=== UMBRA GHOST-TRACE : NEXUS REPORT ===\n")
                f.write(f"ENTITY A (THE LIGHT): {entity_a}\n")
                f.write(f"ENTITY B (THE SHADOW): {entity_b}\n")
                f.write("="*80 + "\n\n")
                f.write(report_text)
                f.write("\n\n" + "="*80 + "\n")
                f.write("SHADOWS ILLUMINATED. FINALITY MANIFESTED.")

            logging.info(f"[💾] Hasil Trace terkunci di: {filepath}")
        except Exception as e:
            logging.error(f"[!] Gagal menyimpan laporan: {e}")

    def _execute_ghost_dorks(self, report_text):
        logging.info("[*] Memulai eksekusi Ghost-Dorks via Browser Shell...")
        dorks = re.findall(r'`(.*?)`', report_text)
        
        executed = 0
        for dork in dorks:
            if len(dork) > 5:
                query = urllib.parse.quote(dork)
                url = f"https://www.google.com/search?q={query}"
                webbrowser.open_new_tab(url)
                executed += 1
                
        if executed > 0:
            logging.info(f"[✅] {executed} Kueri Dork Kausalitas berhasil ditembakkan.")
        else:
            logging.warning("[!] Tidak ada dork valid yang terdeteksi dalam matriks.")

    async def map_nexus(self, entity_a, entity_b, context):
        logging.info("[*] Membangun jembatan korelasi antara Entitas A dan Entitas B...")
        
        # Injeksi Subprocess: Ambil data jaringan jika ada URL
        shell_data_a = self._execute_shell_recon(entity_a)
        shell_data_b = self._execute_shell_recon(entity_b)
        
        # PROMPT NETRAL UNIVERSAL
        prompt = f"""
        Lakukan "Deep Correlation Analysis" (Shadow-to-Light Attribution) antara dua entitas berikut.
        Tugas ini bersifat agnostik dan analitis, mencari hubungan tersembunyi (Hidden Nexus) baik finansial, struktural, maupun digital.
        
        ENTITY A (Formal/Target 1): {entity_a}
        ENTITY B (Shadow/Target 2): {entity_b}
        KONTEKS TAMBAHAN: {context}
        DATA SHELL RECON: 
        {shell_data_a}
        {shell_data_b}
        
        TUGAS WAJIB:
        1. "NEXUS PROJECTION": Buat analisis tajam tentang BAGAIMANA kedua entitas ini mungkin terhubung di dunia nyata (misal: pencucian uang, penyewaan server, proksi perusahaan, atau irisan aktor).
        2. "VULNERABILITY POINT": Tentukan satu titik lemah di mana hubungan ini paling mudah dibuktikan secara hukum atau digital.
        3. "GHOST DORKS": Berikan 3 kueri Google Dork yang sangat agresif (wajib di dalam backtick `) untuk mencari irisan data mereka di internet (PDF bocor, forum anonim, atau arsip cache).
        Format Dork Contoh: `("Entity A") AND ("Entity B") ext:pdf OR ext:xls`
        """

        max_retries = len(self.api_keys) * len(self.models)
        for attempt in range(max_retries):
            try:
                current_model = self.models[self.current_model_index]
                response = await asyncio.to_thread(
                    lambda: self.client.models.generate_content(model=current_model, contents=prompt)
                )
                
                if response.text:
                    os.system('cls' if os.name == 'nt' else 'clear')
                    print("\n" + "X"*80)
                    print(f"  [!] HIDDEN NEXUS ILLUMINATED [!]  ")
                    print("X"*80 + "\n")
                    print(response.text)
                    print("\n" + "="*80)
                    
                    self._save_report(entity_a, entity_b, response.text)
                    self._execute_ghost_dorks(response.text)
                    return True
                    
            except Exception as e:
                logging.error(f"[-] Node Failure ({current_model}): {e}")
                self.rotate_hydra_matrix(e)
                
        logging.critical("[!] Seluruh Temporal Node hancur. Gagal memetakan Nexus.")
        return False

async def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("""
    ██╗   ██╗ ██████╗ ████████╗
    ██║   ██║██╔════╝ ╚══██╔══╝
    ██║   ██║██║  ███╗   ██║   
    ██║   ██║██║   ██║   ██║   
    ╚██████╔╝╚██████╔╝   ██║   
     ╚═════╝  ╚═════╝    ╚═╝   
    [ UMBRA GHOST-TRACE : SHADOW-TO-LIGHT BRIDGE ]
    """)
    ugt = UmbraGhostTrace()
    
    print("[*] Masukkan ENTITY A (Pihak Formal / Target Utama):")
    entity_a = input("> ").strip()
    
    print("[*] Masukkan ENTITY B (Pihak Bayangan / Situs / Kasus):")
    entity_b = input("> ").strip()
    
    print("[*] Masukkan KONTEKS (Bisa dikosongkan jika tidak ada):")
    context = input("> ").strip()
    
    if entity_a and entity_b:
        await ugt.map_nexus(entity_a, entity_b, context)
    else:
        print("[!] Input tidak valid. Entitas A dan B wajib diisi.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Intervensi: Pelacakan dihentikan.")