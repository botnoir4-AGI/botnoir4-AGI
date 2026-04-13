import os, sys, asyncio, re, json
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from umbra_node import call_umbra

class VeritasCore:
    def __init__(self):
        # Direktori laporan untuk penyimpanan hasil inkuisisi
        self.reports_dir = r"C:\UMBRA_CORE\REPORTS\VERITAS_DETERRENT"
        os.makedirs(self.reports_dir, exist_ok=True)

    def _sanitize_data(self, raw_text):
        """Membersihkan noise agar Gemini tidak halusinasi kognitif."""
        # Menghapus URL, karakter non-alphanumeric yang mengganggu, dan whitespace berlebih
        text = re.sub(r'http\S+', '', raw_text)
        text = re.sub(r'[^\w\s.,!?]', '', text)
        return " ".join(text.split())[:2000] # Limitasi token untuk fokus analisis

    async def _hunt(self, query):
        """Pencarian fakta murni menggunakan OSINT Surface Web."""
        print(f"[*] [VERITAS] Hunting Facts: {query}")
        try:
            with DDGS() as ddgs:
                # Mengambil 3 hasil teratas untuk meminimalisir noise context
                results = list(ddgs.text(query, max_results=3))
                return [{"title": r['title'], "body": self._sanitize_data(r['body'])} for r in results]
        except Exception as e:
            print(f"[!] Search Error: {e}")
            return []

    async def inquisition(self, target_name):
        """
        Alur Clean-Logic (Optimized): 
        Menggabungkan Ekstraksi dan Vonis dalam satu siklus kognitif (Single Bridge Call)
        untuk mencegah SATORI_TIMEOUT.
        """
        print(f"\n[!] VERITAS_CLEAN_LOGIC: {target_name}")
        
        # 1. Ekstraksi Data Mentah dari Web
        intel_list = await self._hunt(target_name)
        if not intel_list:
            return "STATUS: OBFUSCATION_DETECTED. NO_SURFACE_SIGNAL."

        # 2. Konstruksi Prompt Tunggal (Atomic Inquisition)
        # Menggabungkan fakta dan instruksi vonis agar tidak perlu 2x panggil Bridge
        intel_json = json.dumps(intel_list)
        atomic_prompt = f"""
[TASK: ATOMIC_INQUISITION]
DATA_CONTEXT: {intel_json}
TARGET: {target_name}

INSTRUCTION:
1. EKSTRAKSI: Identifikasi Nama, Jabatan, Afiliasi, dan Kontradiksi data.
2. ANALISA: Temukan titik lemah (Vulnerability) dari data tersebut.
3. VONIS: Berikan Vonis Strategis secara brutal dan presisi.

FORMAT_OUTPUT:
### VERITAS_FACT_SHEET
(Point-by-point fakta)

### FINAL_VONIS
(Vonis strategis tanpa narasi tambahan)
        """.strip()
        
        print(f"[*] [VERITAS] Executing Atomic Inquisition via Bridge...")
        
        # Eksekusi tunggal ke Cloud Bridge (mengurangi resiko timeout)
        try:
            # FIX: Jangan gunakan 'True' sebagai argumen kedua karena akan dibaca sebagai timeout 1 detik.
            # Kita biarkan menggunakan default timeout (300s) dari umbra_node.
            final_report = await asyncio.to_thread(call_umbra, atomic_prompt)
            
            # Jika Bridge mengembalikan timeout internal, tangkap di sini
            if not final_report or "TIMEOUT" in str(final_report):
                return "❌ [VERITAS_CORE_TIMEOUT] Satori Bridge gagal merespon tepat waktu."
                
            return final_report
            
        except Exception as e:
            return f"❌ [VERITAS_CRITICAL_FAILURE]: {str(e)}"

if __name__ == "__main__":
    # Test murni via terminal
    v = VeritasCore()
    # Menjalankan tes inkuisisi pada target yang sering memicu timeout
    try:
        print(asyncio.run(v.inquisition("Cindy Citra Agnesyah")))
    except KeyboardInterrupt:
        print("\n[!] Operasi dihentikan oleh operator.")