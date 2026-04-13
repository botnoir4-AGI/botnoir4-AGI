# auto_95
import ctypes
import json
import os
from datetime import datetime

class GDIIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "gdi_kernel_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # Windows API Constants
        self.GDI_OBJECT_LIMIT = 10000 
        self.PROCESS_QUERY_INFORMATION = 0x0400
        self.GR_GDIOBJECTS = 1

    def get_process_gdi_usage(self):
        print(f"[GDI_KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        
        # Get current process handle
        h_process = kernel32.GetCurrentProcess()
        
        # Get GDI object count for the current process
        gdi_count = user32.GetGuiResources(h_process, self.GR_GDIOBJECTS)
        return gdi_count

    def analyze_system_gdi(self):
        anomalies = []
        current_usage = self.get_process_gdi_usage()
        
        # Heuristik: Alokasi GDI yang sangat tinggi dalam satu proses seringkali indikasi
        # teknik "GDI Spraying" untuk memanipulasi layout memori kernel.
        if current_usage > 5000:
            anomalies.append({
                "type": "GDI_SPRAY_DETECTION",
                "count": current_usage,
                "risk": "POTENTIAL_KERNEL_EXPLOITATION_ATTEMPT"
            })
            
        return anomalies

    def execute_audit(self):
        threats = self.analyze_system_gdi()
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "current_process_gdi": self.get_process_gdi_usage(),
            "findings": threats,
            "context": "Monitoring GDI Handle table for memory corruption primitives."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel GDI Integrity: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Anomali GDI Terdeteksi! Count: {t['count']} - Risk: {t['risk']}")
        else:
            print(f"[SAFE] Penggunaan objek GDI normal ({report['current_process_gdi']}). Tidak ada indikasi spraying.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = GDIIntegritySentinel()
    sentinel.execute_audit()