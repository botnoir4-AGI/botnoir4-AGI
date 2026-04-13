# PROMPT: Buat script python untuk menghitung mundur dari 10 ke 0 dengan jeda 1 detik tiap angkanya
# INTENT: SYSTEM_CHECK


import os
import platform
import shutil

print(f"[*] OS: {platform.system()} {platform.release()}")
print(f"[*] Node: {platform.node()}")

try:
    total, used, free = shutil.disk_usage(".")
    print(f"[*] Disk Info: Total {total // (2**30)}GB | Free {free // (2**30)}GB")
except:
    print("[!] Cannot read disk usage.")

print("[*] Files in Current Dir:")
for f in os.listdir('.'):
    if os.path.isfile(f):
        print(f"   [F] {f}")
    else:
        print(f"   [D] {f}")
