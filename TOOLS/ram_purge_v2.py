"""
UMBRA TOOL: ram_purge_v2
Generated: 2026-04-05T00:47:12.140075
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import os
import psutil
import platform
import ctypes
import gc

def ram_purge_v2():
    """
    Fungsi untuk membersihkan cache RAM dan mengoptimalkan penggunaan memori
    pada sistem operasi Windows atau Linux.
    """
    print("--- RAM Purge V2 Dimulai ---")
    
    # 1. Menampilkan penggunaan RAM sebelum pembersihan
    mem_awal = psutil.virtual_memory()
    print(f"Penggunaan RAM Awal: {mem_awal.percent}% (Digunakan: {mem_awal.used // (1024**2)} MB)")

    # 2. Garbage Collection (Python level)
    # Memaksa Python untuk melepaskan objek yang tidak terpakai ke sistem
    gc.collect()
    print("Memicu Garbage Collector Python... Selesai.")

    # 3. Pembersihan spesifik Sistem Operasi
    sistem = platform.system()
    
    try:
        if sistem == "Windows":
            # Mengosongkan Working Set dari semua proses (Mirip dengan Empty Working Set di RAMMap)
            # Memerlukan hak akses administrator untuk hasil maksimal
            print("Mendeteksi Windows: Mengosongkan Working Set aplikasi...")
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    p = psutil.Process(proc.info['pid'])
                    p.memory_info()
                    # Mengurangi working set seminimal mungkin
                    handle = ctypes.windll.kernel32.OpenProcess(0x001F0FFF, False, proc.info['pid'])
                    if handle:
                        ctypes.windll.psapi.EmptyWorkingSet(handle)
                        ctypes.windll.kernel32.CloseHandle(handle)
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    continue
            
        elif sistem == "Linux":
            # Membersihkan PageCache, dentries, dan inodes
            # Memerlukan akses root/sudo
            print("Mendeteksi Linux: Mencoba membersihkan PageCache...")
            if os.geteuid() == 0:
                os.sync()
                with open('/proc/sys/vm/drop_caches', 'w') as f:
                    f.write('3')
                print("Cache sistem berhasil dibersihkan.")
            else:
                print("Gagal: Pembersihan Linux memerlukan akses root (sudo).")
        
        else:
            print(f"Sistem Operasi {sistem} tidak didukung untuk pembersihan tingkat lanjut.")

    except Exception as e:
        print(f"Terjadi kesalahan saat pembersihan: {e}")

    # 4. Menampilkan hasil akhir
    mem_akhir = psutil.virtual_memory()
    print(f"Penggunaan RAM Akhir: {mem_akhir.percent}% (Digunakan: {mem_akhir.used // (1024**2)} MB)")
    
    hemat = (mem_awal.used - mem_akhir.used) // (1024**2)
    if hemat > 0:
        print(f"Berhasil mengosongkan sekitar: {hemat} MB")
    else:
        print("RAM sudah optimal atau sistem menolak pelepasan memori saat ini.")
        
    print("--- RAM Purge V2 Selesai ---")

if __name__ == '__main__':
    ram_purge_v2()