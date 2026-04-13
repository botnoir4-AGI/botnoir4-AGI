import subprocess
import sys
from duckduckgo_search import DDGS

def search_internet(query):
    # Hanya search jika ada kata kunci khusus, untuk hemat kuota
    if "cek" in query.lower() or "search" in query.lower() or "berita" in query.lower():
        print(f"--- FETCHING DATA: {query} ---")
        results = []
        with DDGS(timeout=30) as ddgs:
            try:
                for r in ddgs.text(query, max_results=3):
                    results.append(f"Source: {r['title']} | Content: {r['body']}")
                return "\n".join(results)
            except: return "NETWORK_ERROR"
    return "NO_SEARCH_REQUESTED"

def ask_umbra(user_input, web_data):
    full_payload = f"WEB_DATA:\n{web_data}\n\nUSER_COMMAND: {user_input}"
    process = subprocess.Popen(['ollama', 'run', 'UMBRA', full_payload], 
                               stdout=subprocess.PIPE, text=True, encoding='utf-8')
    
    # Menampilkan output secara real-time (Streaming)
    for line in process.stdout:
        print(line, end='', flush=True)
    process.wait()

if __name__ == "__main__":
    print("--- UMBRA INTERFACE ACTIVE (Type 'exit' to close) ---")
    while True:
        cmd = input("\n\n[OPERATOR] >>> ")
        
        if cmd.lower() in ['exit', 'quit', 'mati']:
            print("Shutting down Neural Bridge...")
            break
            
        data = search_internet(cmd)
        ask_umbra(cmd, data)