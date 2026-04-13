import requests
def check_solana_gas():
    # Simulasi pengecekan harga gas untuk timing transaksi
    try:
        print("[SURVIVAL] Scanning SOL network gas fee...")
        print("[RESULT] Gas is optimal. Execution recommended at night.")
    except Exception as e:
        print(f"[ERROR] Network scan failed: {e}")

if __name__ == "__main__":
    check_solana_gas()