# auto_189
import subprocess
import json
import os
import re
from datetime import datetime

class UMBRA_DNS_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "dns_proxy_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_dns_cache(self):
        print(f"[DNS_AUDIT_INIT] {datetime.now().isoformat()}")
        entries = []
        try:
            # Mengekstrak DNS Cache via PowerShell
            ps_cmd = "Get-DnsClientCache | Select-Object EntryName, Data, Status | ConvertTo-Json"
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            if result.stdout.strip():
                data = json.loads(result.stdout)
                entries = data if isinstance(data, list) else [data]
        except Exception as e:
            print(f"[!] DNS Query Error: {e}")
        return entries

    def check_proxy_settings(self):
        proxy_findings = {}
        try:
            # Cek Registry untuk pengaturan proxy sistem
            cmd = 'reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyEnable'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            proxy_findings["enabled"] = "0x1" in result.stdout
            
            cmd_server = 'reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyServer'
            result_server = subprocess.run(cmd_server, capture_output=True, text=True, shell=True)
            proxy_findings["server"] = result_server.stdout.split()[-1] if result_server.returncode == 0 else "None"
        except:
            proxy_findings["error"] = "Registry Access Failed"
        return proxy_findings

    def execute_audit(self):
        dns_cache = self.get_dns_cache()
        proxy = self.check_proxy_settings()
        
        # Logika Kasualitas: Identifikasi entri DNS lokal yang mencurigakan (spoofing)
        suspicious_dns = [e for e in dns_cache if "localhost" not in str(e.get("EntryName")).lower() and e.get("Data") == "127.0.0.1"]
        
        status = "STABLE"
        if suspicious_dns or proxy.get("enabled"):
            status = "CAUTION"
            if proxy.get("enabled") and "127.0.0.1" in str(proxy.get("server")):
                status = "CRITICAL" # Indikasi Local Proxy Hijacking

        report = {
            "cycle": 189,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "dns_cache_count": len(dns_cache),
            "suspicious_dns": suspicious_dns,
            "proxy_config": proxy,
            "meta": "Network Path & Resolution Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Network Resolution Integrity: {status}")
        print(f"[DATA] DNS Cache Entries: {len(dns_cache)}")
        
        if proxy.get("enabled"):
            print(f"[!] ALERT: Proxy Aktif Terdeteksi -> {proxy.get('server')}")
        
        if suspicious_dns:
            for d in suspicious_dns:
                print(f"[!] WARNING: DNS Poisoning Potential! {d.get('EntryName')} -> {d.get('Data')}")

        print(f"[AUDIT_COMPLETE] DNS/Proxy log stored: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_DNS_Sentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 189: Resolusi jalur diverifikasi. Kedaulatan tetap mutlak.")