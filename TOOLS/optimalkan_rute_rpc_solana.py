"""
UMBRA TOOL: optimalkan_rute_rpc_solana
Generated: 2026-04-05T18:43:31.969243
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import time
import requests
import statistics
import concurrent.futures

def optimalkan_rute_rpc_solana():
    """
    Menganalisis daftar endpoint RPC Solana untuk menemukan rute dengan latency terendah
    demi eksekusi trade ultra-cepat.
    """
    # Daftar endpoint RPC Solana (Public & Premium placeholders)
    rpc_endpoints = [
        "https://api.mainnet-beta.solana.com",
        "https://solana-mainnet.rpc.extrnode.com",
        "https://rpc.ankr.com/solana",
        "https://solana-api.projectserum.com",
        "https://api.nodes.guru/solana"
    ]

    hasil_optimasi = []
    jumlah_percobaan = 3

    print("--- Memulai Net-Path-Optimizer: Mencari Rute Ultra-Cepat ---")

    def ukur_latency(url):
        latencies = []
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getHealth"
        }
        
        try:
            for _ in range(jumlah_percobaan):
                start_time = time.perf_counter()
                response = requests.post(url, json=payload, timeout=2)
                end_time = time.perf_counter()
                
                if response.status_code == 200:
                    # Konversi ke milidetik (ms)
                    latencies.append((end_time - start_time) * 1000)
            
            if latencies:
                avg_latency = statistics.mean(latencies)
                return {"url": url, "latency": avg_latency, "status": "Online"}
        except Exception:
            return {"url": url, "latency": float('inf'), "status": "Offline/Timeout"}

    # Menggunakan ThreadPoolExecutor untuk pemindaian paralel (kecepatan maksimal)
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(rpc_endpoints)) as executor:
        hasil_optimasi = list(executor.map(ukur_latency, rpc_endpoints))

    # Sorting berdasarkan latency terendah
    hasil_optimasi.sort(key=lambda x: x['latency'])

    print(f"{'RANK':<5} | {'LATENCY':<12} | {'STATUS':<10} | {'ENDPOINT'}")
    print("-" * 70)

    for i, hasil in enumerate(hasil_optimasi, 1):
        latency_str = f"{hasil['latency']:.2f} ms" if hasil['latency'] != float('inf') else "N/A"
        print(f"{i:<5} | {latency_str:<12} | {hasil['status']:<10} | {hasil['url']}")

    if hasil_optimasi[0]['latency'] != float('inf'):
        print("\n[REKOMENDASI]")
        print(f"Gunakan: {hasil_optimasi[0]['url']} untuk eksekusi trade tercepat.")
    else:
        print("\n[PERINGATAN] Semua rute mengalami kendala koneksi.")

if __name__ == '__main__':
    optimalkan_rute_rpc_solana()