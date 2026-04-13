# PROMPT: Analisa file hn_results.txt dan berikan rangkuman trend
# INTENT: SYSTEM_CHECK


import os, platform, shutil
print(f"[*] Node: {platform.node()} | OS: {platform.system()}")
total, used, free = shutil.disk_usage(".")
print(f"[*] Disk Free: {free // (2**30)} GB")
print("[*] Recent Files:")
files = sorted(os.listdir('.'), key=os.path.getmtime, reverse=True)
for f in files[:10]: print(f"   - {f}")
