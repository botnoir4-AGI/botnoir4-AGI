import requests
import time

def scan_trending():
    url = "https://api.dexscreener.com/token-boosts/top/v1"
    headers = {"User-Agent": "Mozilla/5.0"} # Tambahkan ini agar tidak diblokir
    try:
        r = requests.get(url, headers=headers, timeout=15)
        # ... sisa kode tetap sama ...
        if r.status_code == 200:
            boosts = r.json()[:5] # Ambil 5 koin yang paling banyak di-boost/trending
            report = "🎯 TOP SOLANA OPPORTUNITIES:\n"
            report += "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            
            for b in boosts:
                if b.get('chainId') == 'solana':
                    name = b.get('tokenAddress', 'N/A')
                    # Buat Quick Swap Link ke Jupiter
                    swap_link = f"https://jup.ag/swap/SOL-{name}"
                    
                    report += f"🔹 Token: {name[:6]}...{name[-4:]}\n"
                    report += f"🔗 Quick Swap: {swap_link}\n"
                    report += "---------------------------\n"
            
            with open("C:/UMBRA_CORE/market_opportunity.txt", "w", encoding='utf-8') as f:
                f.write(report)
            print("[*] Market Opportunity Updated with Quick Links.")
        else:
            print(f"[!] API Error: {r.status_code}")
    except Exception as e:
        print(f"[!] Scanner Error: {e}")

if __name__ == "__main__":
    while True:
        scan_trending()
        time.sleep(300) # Scan tiap 5 menit