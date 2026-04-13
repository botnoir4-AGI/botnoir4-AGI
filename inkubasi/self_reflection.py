# C:\UMBRA_CORE\inkubasi\self_reflection.py
import os

class UmbraReflection:
    def __init__(self, dna_path="umbra_brain_dna.txt"):
        self.dna_path = dna_path

    def reflect(self):
        # Perhatikan: semua baris di bawah ini harus menjorok 1 tab / 4 spasi
        if not os.path.exists(self.dna_path): 
            return None
            
        with open(self.dna_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Jika file kosong, jangan kembalikan apa-apa
        if not lines:
            return None
            
        # Hanya baca 10 baris terakhir agar RAM NUC tidak sesak (Neural Pruning)
        recent = "".join(lines[-10:]) 
        return "Audit DNA singkat.", recent