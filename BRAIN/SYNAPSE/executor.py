
import os
def run_action(script_path):
    # Finalitas: Eksekusi script yang telah divalidasi oleh NEURON
    print(f"[EXECUTOR] Executing: {script_path}")
    return os.system(f"python {script_path}")
