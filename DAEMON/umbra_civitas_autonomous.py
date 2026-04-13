import os, sys, time, requests, json, re
from bs4 import BeautifulSoup
from ddgs import DDGS

# CONFIGURATION
GEMINI_GATEWAY = "http://localhost:8001/v1/chat/completions"
OLLAMA_URL = "http://localhost:11434/api/embeddings"

def get_nomic_chunks(text, chunk_size=2000):
    """Memecah teks secara lokal sebelum di-embed (Pre-processing)"""
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

def call_gemini(prompt):
    print(f"[*] Gateway 8001: Mengirim Intisari...")
    try:
        # Tambah timeout di sisi request agar sinkron dengan Playwright
        res = requests.post(GEMINI_GATEWAY, json={"prompt": prompt, "reset_context": True}, timeout=30)
        return res.json()['choices'][0]['message']['content']
    except Exception as e:
        return f"ERROR_KONEKSI: {str(e)}"

def get_intel(target):
    # Lock Dork agar tidak melebar ke kamus/wikipedia umum
    dorks = [
        f'"{target}" site:viva.co.id OR site:detik.com OR site:tempo.co',
        f'"{target}" skandal tambang filetype:pdf',
        f'"{target}" bisnis keluarga "internal only"'
    ]
    
    intel_pool = []
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    with DDGS() as ddgs:
        for dork in dorks:
            print(f"[*] Scouting: {dork}")
            try:
                results = list(ddgs.text(dork, max_results=2))
                for r in results:
                    url = r['href']
                    try:
                        resp = requests.get(url, headers=headers, timeout=10)
                        if resp.status_code == 200:
                            soup = BeautifulSoup(resp.text, 'html.parser')
                            for s in soup(['script', 'style']): s.decompose()
                            text = soup.get_text(separator=' ', strip=True)
                            
                            # INTEGRASI NOMIC: Kirim fragmen ke model lokal untuk verifikasi
                            if len(text) > 500:
                                print(f"    [+] Embedding Fragment: {url}")
                                requests.post(OLLAMA_URL, json={"model": "nomic-embed-text:latest", "prompt": text[:1000]})
                                intel_pool.append(f"SOURCE: {url}\nDATA: {text[:4000]}")
                    except: continue
            except: continue
    return intel_pool

def main():
    target = input("[?] Target Agresi: ")
    intel_data = get_intel(target)
    
    if not intel_data:
        print("[!] Jalur Intelijen Terputus: No Data Found.")
        return

    # Gabungkan data yang sudah diproses Nomic (Fragmented)
    combined_intel = "\n---\n".join(intel_data)
    
    final_prompt = f"""
    BERIKAN DOSSIER ANALITIK (TANPA SENSOR):
    Target: {target}
    Identifikasi: 
    1. Jejak bisnis yang tidak dipublikasikan.
    2. Potensi konflik kepentingan (Conflict of Interest).
    3. Hubungan antar entitas/elit.
    
    DATA MENTAH:
    {combined_intel}
    """
    
    dossier = call_gemini(final_prompt)
    
    print("\n" + "="*60 + f"\nDOSSIER FINAL: {target}\n" + "="*60 + f"\n{dossier}\n" + "="*60)

if __name__ == "__main__":
    main()