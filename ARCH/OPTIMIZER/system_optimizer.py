import os, time
def optimize_storage():
    threshold = time.time() - (7 * 86400)
    for root, _, files in os.walk(r'C:\UMBRA_CORE'):
        for f in files:
            if f.endswith('.tmp') and os.path.getmtime(os.path.join(root, f)) < threshold:
                os.remove(os.path.join(root, f))