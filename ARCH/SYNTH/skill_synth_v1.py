import os, subprocess, time
def synth_net_log():
    res = subprocess.run(['ping', '8.8.8.8', '-n', '1'], capture_output=True).returncode
    status = "STABLE" if res == 0 else "INSTABILITY_DETECTED"
    with open(r'C:\UMBRA_CORE\ARCH\semantic_memory.log', 'a') as f:
        f.write(f'[{time.ctime()}] SYNTH_NET_CHECK: {status}\n')