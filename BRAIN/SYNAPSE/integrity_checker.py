
import os
def check_void_categories():
    # Kausalitas: Folder kosong adalah inefisiensi arsitektur.
    base = "C:\\UMBRA_CORE\\TOOLS"
    voids = [d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)) and not os.listdir(os.path.join(base, d))]
    return f"[INTEGRITY] Void categories detected: {voids}" if voids else "[INTEGRITY] All sectors active."
