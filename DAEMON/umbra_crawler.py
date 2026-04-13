import os, sys, asyncio, logging, re, json, io
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from google import genai
from playwright.async_api import async_playwright

try:
    import PyPDF2
except ImportError:
    logging.critical("[!] PyPDF2 missing. Run: pip install PyPDF2")
    sys.exit(1)

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\CRAWLER_LOGS"
os.makedirs(REPORTS_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(message)s')

class UmbraCrawlerV2:
    def __init__(self):
        self.api_keys = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ"]
        self.visited = set()
        self.intel = []
        self.max_pages = 10 
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    def is_valid(self, url, base_domain):
        parsed = urlparse(url)
        return bool(parsed.netloc) and parsed.netloc == base_domain

    async def extract_pdf(self, page, url):
        try:
            # Mengunduh PDF melalui konteks browser
            response = await page.goto(url, wait_until="networkidle")
            content = await response.body()
            reader = PyPDF2.PdfReader(io.BytesIO(content))
            return " ".join([p.extract_text() for p in reader.pages[:3]])
        except Exception as e:
            return f"[!] Gagal Ekstrak PDF: {str(e)[:50]}"

    async def recursive_crawl(self, browser_context, url, depth=2):
        if len(self.visited) >= self.max_pages or depth == 0 or url in self.visited:
            return
        
        self.visited.add(url)
        base_domain = urlparse(url).netloc
        logging.info(f"[*] GHOST CRAWLING: {url}")

        page = await browser_context.new_page()
        try:
            # Penetrasi & Render JS
            response = await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Deteksi PDF
            if url.lower().endswith('.pdf') or 'application/pdf' in (await response.all_headers()).get('content-type', ''):
                content = await self.extract_pdf(page, url)
                if content: self.intel.append(f"SRC (PDF): {url}\nDATA: {content}\n---")
            else:
                # Tunggu elemen dinamis (seperti tabel LPSE) termuat
                await asyncio.sleep(2) 
                html_content = await page.content()
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Pembersihan DOM
                for s in soup(["script", "style", "nav", "footer", "header"]): s.extract()
                clean_text = soup.get_text(separator=' ', strip=True)[:2500]
                
                if clean_text:
                    self.intel.append(f"SRC (HTML): {url}\nDATA: {clean_text}\n---")

                # Discovery link baru dari hasil render
                links = await page.query_selector_all('a')
                for link in links:
                    href = await link.get_attribute('href')
                    if href:
                        next_url = urljoin(url, href)
                        if self.is_valid(next_url, base_domain):
                            await self.recursive_crawl(browser_context, next_url, depth - 1)
        except Exception as e:
            logging.error(f"[-] Penetrasi Gagal {url}: {str(e)[:100]}")
        finally:
            await page.close()

    async def run_standalone(self, seed_url):
        print(f"\n[>>] INITIATING GHOST CRAWL v2.0 ON: {seed_url}")
        async with async_playwright() as p:
            # Stealth Mode: Menjalankan browser dengan profil manusia
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=self.user_agent)
            
            await self.recursive_crawl(context, seed_url)
            
            await browser.close()
        
        report = "\n".join(self.intel)
        filename = os.path.join(REPORTS_DIR, f"CRAWL_V2_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(filename, "w", encoding="utf-8") as f: f.write(report)
        print(f"\n[💾] GHOST CRAWL SELESAI. Intel tersimpan di: {filename}")
        return report

if __name__ == "__main__":
    if sys.stdin.isatty():
        seed = input("[>] MASUKKAN SEED URL: ").strip()
        if seed: asyncio.run(UmbraCrawlerV2().run_standalone(seed))
    else:
        seed = sys.stdin.read().strip()
        if seed: asyncio.run(UmbraCrawlerV2().run_standalone(seed))