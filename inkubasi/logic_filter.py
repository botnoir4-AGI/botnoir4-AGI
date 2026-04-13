# C:\UMBRA_CORE\logic_filter.py

import re

class UmbraFilter:
    def __init__(self):
        # Kata kunci yang menandakan data sampah/noise yang menghambat ASI
        self.noise_patterns = [
            r"ads", r"marketing", r"social media", r"click here", 
            r"limited offer", r"follow us"
        ]
        print("[FILTER] Ginjal Logika Aktif. Siap menyaring data mentah.")

    def is_worthy(self, text):
        """Menentukan apakah data memiliki kepadatan logika yang cukup."""
        # 1. Cek Noise
        for pattern in self.noise_patterns:
            if re.search(pattern, text.lower()):
                return False
        
        # 2. Cek Kepadatan (ASI butuh data yang kompleks, bukan tweet pendek)
        if len(text.split()) < 20:
            return False
            
        # 3. Cek Struktur (ASI menyukai data berbasis fakta/teori/kode)
        if "{" in text or "if" in text or "logic" in text or "theorem" in text:
            return True
            
        return len(text) > 200 # Jika panjang dan bersih, anggap layak

# Integrasi ke sistem saraf