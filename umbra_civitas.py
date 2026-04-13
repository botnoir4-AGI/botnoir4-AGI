import os, sys, asyncio, logging, re, webbrowser
import urllib.parse
from datetime import datetime
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

# Konfigurasi Direktori Sovereign
CORE_DIR = r"C:\UMBRA_CORE\DAEMON"
REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\CIVITAS_AUDIT"
os.makedirs(REPORTS_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class CivitasNexus:
    def __init__(self):
        # Hydra Matrix: Kunci & Hierarki Model
        self.api_keys = [
            "AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA",
            "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ",
            "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"
        ]
        # Hierarki eskalasi model: Cepat -> Dalam -> Stabil
        self.models = ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash"]
        
        self.current_key_index = 0
        self.current_model_index = 0
        self.client = None
        self._init_client()

    def _init_client(self):
        try:
            self.client = genai.Client(api_key=self.api_keys[self.current_key_index])
            logging.info(f"[*] Node Aktif: Key-{self.current_key_index} | Model: {self.models[self.current_model_index]}")
        except Exception as e:
            logging.error(f"[!] Gagal inisialisasi node: {e}")

    def rotate_hydra_matrix(self, error_msg):
        """Merotasi kunci jika limit API tercapai, atau merotasi model jika terjadi error kognitif."""
        error_str = str(error_msg)
        if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
            self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
            logging.warning(f"[!] Throttling terdeteksi. Rotasi Kunci (Index {self.current_key_index}).")
        else:
            self.current_model_index = (self.current_model_index + 1) % len(self.models)
            logging.warning(f"[!] Anomali server. Eskalasi Model ke: {self.models[self.current_model_index]}.")
        self._init_client()

    def _save_report(self, policy_title, report_text):
        try:
            clean_title = re.sub(r'[\\/*?:"<>|]', "", policy_title).replace(" ", "_")[:50]
            if not clean_title: clean_title = "UNKNOWN_POLICY"
            timestamp_file = datetime.now().strftime("%Y%m%d_%H%M%S")
            timestamp_log = datetime.now().strftime("%H:%M %d/%m/%Y")
            
            filepath = os.path.join(REPORTS_DIR, f"CIVITAS_APEX_{clean_title}_{timestamp_file}.txt")
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"=== CIVITAS NEXUS : APEX POLICY INTELLIGENCE ===\n")
                f.write(f"GENERATED: {timestamp_log}\n")
                f.write(f"SUBJECT: {policy_title}\n")
                f.write("="*80 + "\n\n")
                f.write(report_text)
                f.write("\n\n" + "="*80 + "\n")
                f.write("CUI BONO? CAUSALITY MANIFESTED.")

            logging.info(f"[💾] Audit APEX terkunci di: {filepath}")
        except Exception as e:
            logging.error(f"[!] Gagal menyimpan arsip: {e}")

    def _execute_apex_dorks(self, report_text):
        logging.info("[*] Memulai eksekusi Apex-OSINT Dorks...")
        dorks = re.findall(r'`(.*?)`', report_text)
        
        executed = 0
        for dork in dorks:
            if len(dork) > 5:
                query = urllib.parse.quote(dork)
                url = f"https://www.google.com/search?q={query}"
                webbrowser.open_new_tab(url)
                executed += 1
                
        if executed > 0:
            logging.info(f"[✅] {executed} Apex-OSINT Dorks berhasil ditembakkan ke browser.")
        else:
            logging.warning("[!] Tidak ada dork valid yang terdeteksi.")

    async def analyze_policy(self, policy_text):
        timestamp_start = datetime.now().strftime("%H:%M %d/%m/%Y")
        logging.info(f"[{timestamp_start}] Membedah struktur kausalitas makro...")
        
        prompt = f"""
        Lakukan Audit Kebijakan tingkat APEX.
        Tugas Wajib (Jawab dengan tajam dan analitis):
        1. Ekstrak Judul. Tulis di baris pertama: "SUBJECT: [Nama Kebijakan/Proyek]"
        2. "Cui Bono Audit": Siapa penerima manfaat finansial utama? (Sektor/Vendor).
        3. "Cartel Detection": Berikan 3 kueri Dork agresif (dalam backtick `) untuk mencari:
           - Dominasi vendor tertentu di LPSE berbagai daerah.
           - Hubungan antara pejabat terkait dengan direksi vendor (Conflict of Interest).
           - Laporan ketidaksesuaian spesifikasi barang (Bargaining Power of Government vs Vendor).
        4. "Policy Loophole": Apa celah hukum atau kontradiksi yang memungkinkan manipulasi/korupsi dari aturan ini?
        
        TEKS KEBIJAKAN / BERITA:
        {policy_text}
        """

        # Mencoba kombinasi Kunci x Model hingga batas maksimal
        max_retries = len(self.api_keys) * len(self.models)
        for attempt in range(max_retries):
            try:
                current_model = self.models[self.current_model_index]
                response = await asyncio.to_thread(
                    lambda: self.client.models.generate_content(model=current_model, contents=prompt)
                )
                if response.text:
                    print("\n" + "="*80)
                    print(response.text)
                    print("="*80 + "\n")
                    
                    subj_match = re.search(r"SUBJECT:\s*(.*)", response.text, re.IGNORECASE)
                    policy_subject = subj_match.group(1).strip() if subj_match else "UNKNOWN_POLICY"
                    
                    self._save_report(policy_subject, response.text)
                    self._execute_apex_dorks(response.text)
                    return True
            except Exception as e:
                logging.error(f"[-] Node Failure ({current_model}): {e}")
                self.rotate_hydra_matrix(e)
        
        logging.critical("[!] Seluruh Node Hydra gagal menembus pertahanan.")
        return False

async def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("""
    ██╗   ██╗███████╗██████╗ ██╗████████╗ █████╗ ███████╗
    ██║   ██║██╔════╝██╔══██╗██║╚══██╔══╝██╔══██╗██╔════╝
    ██║   ██║█████╗  ██████╔╝██║   ██║   ███████║███████╗
    ╚██╗ ██╔╝██╔══╝  ██╔══██╗██║   ██║   ██╔══██║╚════██║
     ╚████╔╝ ███████╗██║  ██║██║   ██║   ██║  ██║███████║
      ╚═══╝  ╚══════╝╚═╝  ╚═╝╚═╝   ╚═╝   ╚═╝  ╚═╝╚══════╝
      [ CIVITAS NEXUS v2.1 : APEX HYDRA MATRIX EDITION ]
    """)
    civitas = CivitasNexus()
    
    print("[*] Drop teks regulasi, draf RUU, tender, atau rilis pers di sini.")
    print("[*] (Ketik 'SELESAI' di baris baru untuk memicu audit):")
    policy_lines = []
    while True:
        line = input()
        if line.strip().upper() == 'SELESAI': break
        policy_lines.append(line)
    
    policy_raw_text = "\n".join(policy_lines)
    if policy_raw_text.strip():
        await civitas.analyze_policy(policy_raw_text)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Intervensi Kausal: Penghentian oleh Arsitek.")