# UMBRA SKILL: UMBRA, HENTIKAN generate script baru. Gunakan Pyth
# Generated: 2026-04-03 23:40
# Intent: UMBRA, HENTIKAN generate script baru. Gunakan Python interpreter saat ini untuk:
Baca file C:\UMBRA_

import csv
import os

def analyze_sol_price_trend(file_path):
    if not os.path.exists(file_path):
        print(f"ERROR: File {file_path} tidak ditemukan.")
        return

    try:
        with open(file_path, mode='r') as file:
            reader = list(csv.reader(file))
            
            # Memastikan minimal ada 2 baris data (header + 2 baris harga atau 2 baris harga)
            if len(reader) < 2:
                print("DATA_INSUFFICIENT: Perlu minimal 2 baris untuk komparasi.")
                return

            # Mengambil 2 baris terakhir
            last_row = reader[-1]
            prev_row = reader[-2]

            # Asumsi format: [timestamp, price] -> price ada di indeks 1
            # Membersihkan string jika ada whitespace
            try:
                p_last = float(last_row[1])
                p_prev = float(prev_row[1])
            except (ValueError, IndexError):
                print("ERROR: Format data CSV tidak valid untuk kalkulasi.")
                return

            # Kalkulasi persentase perubahan
            # Formula: ((Baru - Lama) / Lama) * 100
            change_pct = ((p_last - p_prev) / p_prev) * 100

            # Logika Alert: Turun lebih dari 5% (Berarti change_pct <= -5)
            if change_pct <= -5:
                print("SEND_WA_ALERT")
            else:
                print("NO_ALERT")

            # Debugging Output untuk Log
            print(f"INFO: Price Prev: {p_prev} | Price Last: {p_last} | Change: {change_pct:.2f}%")

    except Exception as e:
        print(f"SYSTEM_ERROR: {str(e)}")

if __name__ == '__main__':
    TARGET_FILE = r"C:\\UMBRA_CORE\price_log.csv"
    analyze_sol_price_trend(TARGET_FILE)