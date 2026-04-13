import os

def analyze_file(filename):
    path = os.path.join("C:/UMBRA_CORE", filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read().lower() # Mengubah semua teks jadi huruf kecil
            
            # Cek kata kunci strategis
            if "grass" in content or "solana" in content or "saldo" in content:
                print(f"ANALYSIS SUCCESS: Critical asset data found in {filename}!")
                print(f"Content Summary: {content.strip()}")
            else:
                print(f"ANALYSIS: Data analyzed, but no strategic markers found.")
    else:
        print("ERROR: File missing from core directory.")

if __name__ == "__main__":
    target = input("Nama file yang mau dianalisa: ")
    analyze_file(target)