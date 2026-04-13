import os
import re
import csv
import time
from datetime import datetime

# --- PATHS ---
LOG_PATH = r"C:\UMBRA_CORE\TaskForce_Logs"
STATS_FILE = r"C:\UMBRA_CORE\Causal_Substrate\mining_stats.csv"

def extract_points():
    if not os.path.exists(LOG_PATH): return "0", "0"
    
    files = [os.path.join(LOG_PATH, f) for f in os.listdir(LOG_PATH) if os.path.isfile(os.path.join(LOG_PATH, f))]
    if not files: return "0", "0"
    
    latest_file = max(files, key=os.path.getmtime)
    
    with open(latest_file, 'r', encoding='utf-8', errors='ignore') as f:
        # Baca lebih banyak data untuk memastikan angka tertangkap
        content = f.read()[-5000:] 
        
        # Regex yang lebih agresif mencari angka di sekitar kata kunci
        # Mencari angka setelah/sebelum kata Grass atau DAWN
        grass_match = re.search(r'(?:Grass|grass).*?(\d+[\d,.]*)', content, re.IGNORECASE | re.DOTALL)
        dawn_match = re.search(r'(?:DAWN|dawn).*?(\d+[\d,.]*)', content, re.IGNORECASE | re.DOTALL)
        
        p_grass = grass_match.group(1).replace(',', '') if grass_match else "0"
        p_dawn = dawn_match.group(1).replace(',', '') if dawn_match else "0"
        
        return p_grass, p_dawn

def save_to_csv(g, d):
    file_exists = os.path.isfile(STATS_FILE)
    with open(STATS_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Timestamp', 'Grass_Points', 'DAWN_Points'])
        writer.writerow([datetime.now().strftime('%Y-%m-%d %H:%M:%S'), g, d])

if __name__ == "__main__":
    print("--- UMBRA DATA EXTRACTOR ACTIVE ---")
    g_pt, d_pt = extract_points()
    save_to_csv(g_pt, d_pt)
    print(f"Logged: Grass({g_pt}) | DAWN({d_pt})")