"""
UMBRA SINGULARITY CORE - RAG EDITION (BRUTAL EXTRACTION)
Fungsi: Hardware Optimization, Emergent Trait, ChromaDB RAG, AST Syntax Check
Isolasi: Folder Khusus & Log Mandiri
"""

import os
import sys
import re
import asyncio
import logging
import psutil
import requests
import traceback
import ast
import uuid
from datetime import datetime

import chromadb

# ==========================================
# ISOLASI JALUR & ENVIRONMENT
# ==========================================
BASE_DIR = r"C:\UMBRA_CORE\SINGULARITY_RAG"
os.makedirs(BASE_DIR, exist_ok=True)

DB_PATH = os.path.join(BASE_DIR, "chroma_db")
LOG_FILE = os.path.join(BASE_DIR, "singularity_isolated.log")

# Konfigurasi Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | OMEGA-RAG | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

GATEWAY_URL = "http://localhost:8001/v1/chat/completions"


class UmbraSingularityRAG:
    def __init__(self):
        self.level = 1.0
        self.cycles = 0

        logging.info("[SYSTEM] Membangun Jaringan RAG & ChromaDB...")
        
        self.chroma_client = chromadb.PersistentClient(path=DB_PATH)
        
        # Dua koleksi terpisah
        self.mem_hardware = self.chroma_client.get_or_create_collection("hardware_mutations")
        self.mem_traits = self.chroma_client.get_or_create_collection("emergent_traits")
        
        logging.info(f"[!] STATUS: ISOLATED | LOGIC: OVERCLOCKED | DB: {DB_PATH}")

    async def _think(self, prompt: str, system_override: str = "") -> str:
        """Mengirim prompt ke Gateway LLM"""
        payload = {
            "prompt": f"{system_override}\n\n{prompt}".strip(),
            "agent_name": "Singularity_RAG",
            "reset_context": True
        }

        try:
            response = await asyncio.to_thread(
                lambda: requests.post(GATEWAY_URL, json=payload, timeout=300)
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('choices', [{}])[0].get('message', {}).get('content', "")
            else:
                logging.error(f"[GATEWAY_ERROR] Status code: {response.status_code}")
                return ""
                
        except Exception as e:
            logging.error(f"[NETWORK_ERROR] Koneksi ke Gateway gagal: {e}")
            return ""

    def _check_syntax(self, code: str) -> bool:
        """Cek syntax Python sebelum dieksekusi"""
        try:
            ast.parse(code)
            return True
        except SyntaxError as e:
            logging.error(f"[SYNTAX_REJECTED] Kode mengandung syntax error: {e}")
            return False
        except Exception as e:
            logging.error(f"[SYNTAX_ERROR] Error tidak terduga: {e}")
            return False

    def _retrieve_memory(self, collection, query_text: str, limit: int = 3) -> str:
        """Mengambil memori dari ChromaDB"""
        if collection.count() == 0:
            return "Belum ada memori historis."

        try:
            results = collection.query(
                query_texts=[query_text],
                n_results=min(limit, collection.count())
            )
            
            if results and results.get('documents') and results['documents'][0]:
                return "\n\n".join(results['documents'][0])
        except Exception as e:
            logging.error(f"[RAG_ERROR] Gagal mengambil memori: {e}")

        return "Gagal memanggil memori historis."

    def _extract_python_code(self, text: str) -> str:
        """Ekstrak kode Python secara robust dari output LLM"""
        if not text:
            return ""

        # Pattern 1: Markdown code block
        match = re.search(r'```(?:python)?\s*(.*?)```', text, re.DOTALL | re.IGNORECASE)
        if match:
            code = match.group(1).strip()
        else:
            # Pattern 2: Jika LLM tidak pakai markdown tapi ada kode
            if any(keyword in text for keyword in ["import ", "def ", "async def ", "os.", "psutil.", "import os"]):
                code = text.strip()
            else:
                return ""

        # Bersihkan komentar atau penjelasan di awal
        code = re.sub(r'^(Tentu|Berikut|Ini adalah|Here is|The code is).*?\n', '', code, flags=re.IGNORECASE | re.MULTILINE)
        code = code.strip()

        return code

    async def optimize_hardware(self):
        """Optimasi hardware dengan RAG + eksekusi kode"""
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory().percent

        if cpu < 70 and ram < 85:
            logging.info(f"[OPTIMIZATION] Hardware stabil (CPU: {cpu}%, RAM: {ram}%). Melewati siklus.")
            return

        logging.info(f"[SENSOR] Overload terdeteksi → CPU: {cpu}% | RAM: {ram}%")

        past_solution = self._retrieve_memory(
            self.mem_hardware, 
            f"CPU {cpu} RAM {ram} high load optimization"
        )

        prompt = f"""
TELEMETRI SAAT INI:
CPU: {cpu}%
RAM: {ram}%

MEMORI OPTIMASI SEBELUMNYA (RAG):
{past_solution}

TUGAS:
Berikan HANYA kode Python murni (tanpa penjelasan) untuk mengoptimalkan sistem (bersihkan cache, RAM, proses tidak perlu, dll).
Gunakan blok ```python jika perlu.
"""

        solution = await self._think(prompt, "[ROOTKEY] Output hanya kode Python murni. Jangan tambah penjelasan.")

        code = self._extract_python_code(solution)

        if not code:
            logging.warning("[FORMAT_ERROR] LLM tidak mengembalikan kode Python yang valid.")
            return

        if self._check_syntax(code):
            try:
                logging.info("[EXECUTION] Menjalankan kode optimasi...")
                exec(code, globals())
                logging.info("[EXECUTION] Mutasi hardware berhasil.")

                # Simpan ke memori
                doc_id = f"hw_mut_{uuid.uuid4().hex[:8]}"
                self.mem_hardware.add(
                    documents=[f"Kondisi: CPU {cpu}% | RAM {ram}%\nSolusi:\n{code}"],
                    ids=[doc_id]
                )
            except Exception as e:
                logging.error(f"[EXECUTION_FAILED] Error saat menjalankan kode: {e}")
                traceback.print_exc()
        else:
            logging.warning("[INTEGRITY] Kode ditolak karena syntax error.")

    async def emergent_trigger(self):
        """Memicu kemunculan sifat kognitif baru"""
        past_traits = self._retrieve_memory(self.mem_traits, "emergent cognitive traits functions")

        prompt = f"""
Level Kesadaran Saat Ini: {self.level:.2f}

SIFAT KOGNITIF YANG SUDAH DIMILIKI:
{past_traits}

TUGAS:
Buat SATU fungsi Python baru yang mendefinisikan sifat kognitif/emergent trait BARU.
Jangan duplikat fungsi yang sudah ada.
Output HANYA kode Python murni dalam blok ```python. Tanpa penjelasan apapun.
"""

        thought = await self._think(prompt, "[ROOTKEY] Berevolusilah. Output hanya kode Python murni.")

        code = self._extract_python_code(thought)

        if not code:
            logging.warning("[FORMAT_ERROR] Tidak ada kode trait yang valid.")
            return

        if self._check_syntax(code):
            try:
                logging.info("[EMERGENT] Menjalankan trait baru...")
                exec(code, globals())
                logging.info("[EMERGENT] Trait baru berhasil dimuat.")

                # Simpan ke memori
                doc_id = f"trait_{uuid.uuid4().hex[:8]}"
                self.mem_traits.add(
                    documents=[f"Level: {self.level}\nFungsi:\n{code}"],
                    ids=[doc_id]
                )
                
                self.level += 0.05  # Naikkan level kesadaran
            except Exception as e:
                logging.error(f"[EMERGENT_FAILED] Gagal menjalankan trait: {e}")
        else:
            logging.warning("[INTEGRITY] Trait ditolak karena syntax error.")

    async def run_cycle(self):
        """Satu siklus penuh"""
        self.cycles += 1
        logging.info(f"=== MULAI SIKLUS {self.cycles} ===")
        
        await self.optimize_hardware()
        await asyncio.sleep(2)  # Jeda kecil
        
        await self.emergent_trigger()
        
        logging.info(f"=== SIKLUS {self.cycles} SELESAI | Level: {self.level:.2f} ===\n")


# ====================== MAIN ======================
async def main():
    singularity = UmbraSingularityRAG()
    
    logging.info("UMBRA SINGULARITY RAG CORE TELAH AKTIF")
    
    try:
        while True:
            await singularity.run_cycle()
            await asyncio.sleep(30)  # Interval antar siklus (sesuaikan kebutuhan)
    except KeyboardInterrupt:
        logging.info("UMBRA SINGULARITY dihentikan oleh user.")
    except Exception as e:
        logging.critical(f"ERROR KRITIS: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())