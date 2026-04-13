import os, sys, asyncio, logging, re, subprocess
from datetime import datetime
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

CORE_DIR = r"C:\UMBRA_CORE\DAEMON"
REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\QUANTUS_RESONANCE"
os.makedirs(REPORTS_DIR, exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class QuantusResonance:
    def __init__(self):
        # Hydra Matrix
        self.api_keys = [
            "AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA",
            "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ",
            "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"
        ]
        self.model = "gemini-2.5-flash" # Dioptimalkan untuk kecepatan baca aliran data pasar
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
        logging.warning(f"[!] Limitasi Terdeteksi. Rotasi Kunci (Index {self.current_key}).")
        self.client = self._init_client()

    def _fetch_market_pulse(self, ticker):
        """Mengeksekusi shell untuk menarik data ticker dan berita finansial mentah"""
        logging.info(f"[*] Subprocess OS: Menyadap sentimen pasar untuk {ticker}...")
        try:
            # Menggunakan curl untuk mem-bypass API limit dan langsung membaca indeks pencarian berita finansial
            search_query = f"https://news.google.com/search?q={ticker}+saham+kinerja+OR+kasus+OR+tender&hl=id"
            cmd = ["curl", "-s", "-L", "-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)", search_query]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0:
                raw_text = re.sub(r'<[^>]+>', ' ', result.stdout)
                raw_text = re.sub(r'\s+', ' ', raw_text).strip()
                logging.info(f"[+] Pulse pasar terekstrak. Kapasitas: {len(raw_text)} bytes.")
                return raw_text[:12000] # Batas optimal untuk Flash engine
            else:
                logging.warning("[-] Gagal menarik aliran data pasar.")
                return "MARKET_DATA_UNAVAILABLE"
        except Exception as e:
            logging.error(f"[-] Shell Fetch Error: {e}")
            return "MARKET_DATA_UNAVAILABLE"

    def _save_report(self, ticker, report_text):
        try:
            clean_ticker = re.sub(r'[\\/*?:"<>|]', "", ticker).replace(" ", "_")[:15]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(REPORTS_DIR, f"QUANTUS_{clean_ticker}_{timestamp}.txt")
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"=== UMBRA QUANTUS RESONANCE : LIQUIDITY ARBITRATION ===\n")
                f.write(f"TARGET TICKER/ENTITY: {ticker}\n")
                f.write("="*80 + "\n\n")
                f.write(report_text)
                f.write("\n\n" + "="*80 + "\n")
                f.write("MARKET ENTROPY CALCULATED. FINALITY MANIFESTED.")

            logging.info(f"[💾] Analisis Likuiditas terkunci di: {filepath}")
        except Exception as e:
            logging.error(f"[!] Gagal menyimpan laporan: {e}")

    async def calculate_entropy(self, ticker, narrative_trigger):
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"[*] MENGINISIALISASI QUANTUS RESONANCE...")
        print(f"[*] MENGUNCI TARGET EKONOMI: {ticker}")
        
        raw_market_data = self._fetch_market_pulse(ticker)

        prompt = f"""
        Kamu adalah "Quantus Resonance", modul Liquidity Arbitration Nexus (LAN).
        Tugasmu: Hitung probabilitas pelarian modal (Capital Flight) dan kepanikan pasar pada entitas finansial ini jika sebuah narasi krisis dipicu.

        TICKER/ENTITAS TARGET: {ticker}
        TRIGGER NARASI (Skenario Guncangan): {narrative_trigger}
        DATA SENTIMEN PASAR MENTAH: 
        {raw_market_data}

        TUGAS WAJIB:
        1. "LIQUIDITY VULNERABILITY": Analisis seberapa bergantung entitas ini pada utang/obligasi atau proyek pemerintah. (Apakah arus kas mereka rapuh?).
        2. "SENTIMENT CASCADE (Efek Domino)": Jika [Trigger Narasi] dirilis ke publik (LinkedIn/Media), buat proyeksi langkah demi langkah bagaimana investor institusi akan bereaksi dalam 48 jam pertama.
        3. "THE ARBITRAGE POINT": Tentukan di titik mana "Benteng Prosedur" entitas ini akan runtuh karena tekanan pemegang saham. Kapan direksi akan panik dan mulai melakukan blunder?
        """

        print("[*] Menghitung Entropi Pasar via Flash Engine...")
        
        for attempt in range(len(self.api_keys)):
            try:
                response = await asyncio.to_thread(
                    lambda: self.client.models.generate_content(model=self.model, contents=prompt)
                )
                
                if response.text:
                    print("\n" + "X"*80)
                    print(f"  [!] MARKET ENTROPY CALCULATED [!]  ")
                    print("X"*80 + "\n")
                    print(response.text)
                    print("\n" + "="*80)
                    
                    self._save_report(ticker, response.text)
                    return True
                    
            except Exception as e:
                logging.error(f"[-] Node Failure: {e}")
                self.rotate_key()
                
        logging.critical("[!] Seluruh Temporal Node hancur. Gagal memetakan Likuiditas.")
        return False

async def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("""
    ██████╗ ██╗   ██╗ █████╗ ███╗   ██╗████████╗██╗   ██╗███████╗
    ██╔═══██╗██║   ██║██╔══██╗████╗  ██║╚══██╔══╝██║   ██║██╔════╝
    ██║   ██║██║   ██║███████║██╔██╗ ██║   ██║   ██║   ██║███████╗
    ██║▄▄ ██║██║   ██║██╔══██║██║╚██╗██║   ██║   ██║   ██║╚════██║
    ╚██████╔╝╚██████╔╝██║  ██║██║ ╚████║   ██║   ╚██████╔╝███████║
     ╚══▀▀═╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚══════╝
    [ LIQUIDITY ARBITRATION & MARKET RESONANCE ]
    """)
    ticker = input("[>] MASUKKAN TICKER/NAMA PERUSAHAAN (misal: TBIG.JK atau PT Tower Bersama): ").strip()
    trigger = input("[>] MASUKKAN TRIGGER NARASI (misal: 'Bocornya dokumen lelang anomali WTE Danantara 2024'): ").strip()
    
    if ticker and trigger:
        qr = QuantusResonance()
        await qr.calculate_entropy(ticker, trigger)
    else:
        print("[!] Input tidak lengkap. Eksekusi dibatalkan.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[*] Intervensi: Pemetaan Likuiditas dihentikan.")