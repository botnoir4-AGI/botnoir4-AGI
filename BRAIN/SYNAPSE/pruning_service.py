
import os
def clean_temp_signals():
    # Kausalitas: File log lama memperlambat I/O. Finalitas: Hapus untuk efisiensi.
    print("[PRUNING] Scanning for obsolete signal fragments...")
