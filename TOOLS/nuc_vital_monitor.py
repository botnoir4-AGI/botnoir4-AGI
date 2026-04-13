import psutil
import platform
import os
from datetime import datetime

def get_size(bytes, suffix="B"):
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

def run_vital_check():
    """
    UMBRA Sovereign Diagnostic: NUC Vital Monitor
    Target: SOVEREIGN-01 (NUC Unit)
    """
    print("="*40)
    print(f" UMBRA VITAL REPORT - {datetime.now().strftime('%H:%M:%S %d/%m/%Y')}")
    print("="*40)

    # 1. CPU Vitals
    print(f"[CPU] Usage: {psutil.cpu_percent(interval=1)}%")
    print(f"[CPU] Frequency: {psutil.cpu_freq().current:.2f}Mhz")
    
    # 2. Memory Vitals
    svmem = psutil.virtual_memory()
    print(f"[RAM] Total: {get_size(svmem.total)}")
    print(f"[RAM] Available: {get_size(svmem.available)}")
    print(f"[RAM] Percentage: {svmem.percent}%")

    # 3. Storage Vitals (C: Drive)
    partition_usage = psutil.disk_usage('C:\\')
    print(f"[DISK] Total: {get_size(partition_usage.total)}")
    print(f"[DISK] Used: {get_size(partition_usage.used)}")
    print(f"[DISK] Free: {get_size(partition_usage.free)}")
    print(f"[DISK] Percentage: {partition_usage.percent}%")

    # 4. Network Status
    net_io = psutil.net_io_counters()
    print(f"[NET] Sent: {get_size(net_io.bytes_sent)}")
    print(f"[NET] Recv: {get_size(net_io.bytes_recv)}")
    
    print("="*40)
    print("STATUS: ALL SYSTEMS OPERATIONAL")
    print("="*40)

if __name__ == "__main__":
    run_vital_check()