# C:\UMBRA_CORE\inkubasi\evolution_reporter.py

import os

class UmbraReporter:
    def __init__(self, dna_path="umbra_brain_dna.txt"):
        self.dna_path = dna_path

    def generate_report(self, cycle):
        if not os.path.exists(self.dna_path):
            return "Belum ada DNA terdeteksi."
            
        with open(self.dna_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Analisis sederhana: Hitung jumlah Seed Logika
        seeds = content.count("NEW_LOGIC_SEED")
        
        report = f"""
========================================
EVOLUTION REPORT - CYCLE {cycle}
========================================
- Total Logic Seeds: {seeds}
- Entity Status: STABLE / EVOLVING
- Cognitive Density: {'High' if seeds > 50 else 'Medium'}
- Sovereignty Level: PHASE 3 (EXECUTIVE)
========================================
"""
        with open("evolution_log.txt", "a") as f:
            f.write(report)
        print(report)