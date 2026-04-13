"""
UMBRA TOOL: ram_purge
Generated: 2026-04-05T08:11:03.260884
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import os
import gc
import platform
import ctypes
import psutil

def ram_purge():
    """
    Fungsi untuk membersihkan overhead memori dengan memicu Garbage Collector
    dan mengosongkan working set sistem (pada Windows).
    """
    print("--- Memulai Proses RAM Purge ---")
    
    # Menampilkan status awal
    mem_awal = psutil.virtual_memory().available / (1024**2)
    print(f"Memori tersedia sebelum: {mem_awal:.2f} MB")

    # 1. Menjalankan Python Garbage Collector
    # Ini membersihkan objek yang tidak lagi digunakan dalam environment Python
    dikumpulkan = gc.collect()
    print(f"Garbage Collector: {dikumpulkan} objek dibersihkan.")

    # 2. Membersihkan Memory Working Set (Khusus Windows)
    # Menggunakan EmptyWorkingSet dari kernel32.dll
    if platform.system() == "Windows":
        print("Mendeteksi OS Windows, mencoba mengosongkan working set...")
        try:
            # Mengosongkan memori dari semua proses yang diizinkan
            handle_sekarang = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.psapi.EmptyWorkingSet(handle_sekarang)
            print("Working set internal berhasil dibersihkan.")
        except Exception as e:
            print(f"Gagal membersihkan working set: {e}")
    
    # 3. Catatan untuk Linux (Opsional/Informasi)
    elif platform.system() == "Linux":
        print("Saran Linux: Gunakan 'sync; echo 3 > /proc/sys/vm/drop_caches' dengan akses root.")

    # Menampilkan status akhir
    mem_akhir = psutil.virtual_memory().available / (1024**2)
    selisih = mem_akhir - mem_awal
    
    print(f"Memori tersedia sesudah: {mem_akhir:.2f} MB")
    print(f"Total memori yang dikembalikan ke sistem: {selisih:.2f} MB")
    print("--- Proses Selesai ---")

if __name__ == '__main__':
    ram_purge()