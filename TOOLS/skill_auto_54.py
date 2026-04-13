# auto_54
import subprocess
import json
import os
from datetime import datetime

class HIDPeripheralSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "hid_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_hid_devices(self):
        print(f"[HID_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan PnPEntity untuk mendapatkan detail perangkat HID
            cmd = 'powershell -Command "Get-PnpDevice -ClassName HIDClass | Select-Object FriendlyName, InstanceId, Status"'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_hid(self, raw_data):
        anomalies = []
        lines = raw_data.strip().splitlines()
        
        # Heuristik: Perangkat dengan nama generik 'HID-compliant device' yang muncul ganda 
        # atau memiliki ID instansi yang mencurigakan (sering digunakan oleh emulasi Arduino/Teensy)
        suspicious_patterns = ["VID_2341", "VID_16C0", "VID_0483"] # Arduino, Teensy, STMicroelectronics
        
        for line in lines:
            if "FriendlyName" in line or "-----" in line: continue
            
            line_upper = line.upper()
            is_suspicious = any(p in line_upper for p in suspicious_patterns)
            
            if is_suspicious:
                anomalies.append({
                    "device": line.strip(),
                    "risk": "SUSPICIOUS_HARDWARE_EMULATOR",
                    "reason": "Manufacturer ID associated with programmable microcontrollers"
                })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_hid_devices()
        if "ERROR" in raw_output:
            print(f"[!] Gagal Audit HID: {raw_output}")
            return

        threats = self.analyze_hid(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if threats else "STABLE",
            "detected_hid_anomalies": threats,
            "raw_devices": raw_output[:500]
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Hardware Peripheral Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Perangkat HID Berisiko Terdeteksi: {t['device']}")
        else:
            print("[SAFE] Tidak ditemukan perangkat keras HID yang mencurigakan (BadUSB).")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = HIDPeripheralSentinel()
    sentinel.execute_audit()