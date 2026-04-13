"""
UMBRA PULSE v3.0 — Deep Environmental Awareness
Fungsi: Audit lengkap hardware + software + network + proses Windows
        Sinkronisasi ChromaDB + Server Hub
"""
import os, platform, psutil, datetime, time, json, requests, subprocess, socket
import chromadb

CORE_DIR   = r"C:\UMBRA_CORE"
TOOLS_DIR  = os.path.join(CORE_DIR, "TOOLS")
SERVER_URL = "http://localhost:8000"
os.makedirs(TOOLS_DIR, exist_ok=True)

chroma_client = chromadb.PersistentClient(path=os.path.join(CORE_DIR, "chroma_db"))
srac_memory   = chroma_client.get_or_create_collection(name="umbra_srac_core")

# ==========================================
# HARDWARE
# ==========================================
def get_cpu_info():
    freq = psutil.cpu_freq()
    return {
        "usage_percent":  psutil.cpu_percent(interval=1),
        "cores_physical": psutil.cpu_count(logical=False),
        "cores_logical":  psutil.cpu_count(logical=True),
        "freq_current_mhz": round(freq.current, 1) if freq else None,
        "freq_max_mhz":     round(freq.max, 1)     if freq else None,
        "load_avg_1m":   os.getloadavg()[0] if hasattr(os, "getloadavg") else None,
    }

def get_ram_info():
    m = psutil.virtual_memory()
    s = psutil.swap_memory()
    return {
        "total_mb":     m.total   // (1024**2),
        "used_mb":      m.used    // (1024**2),
        "free_mb":      m.available // (1024**2),
        "percent":      m.percent,
        "swap_total_mb": s.total  // (1024**2),
        "swap_used_mb":  s.used   // (1024**2),
        "swap_percent":  s.percent,
    }

def get_disk_info():
    disks = {}
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks[part.device] = {
                "mountpoint":  part.mountpoint,
                "fstype":      part.fstype,
                "total_gb":    round(usage.total / (1024**3), 2),
                "used_gb":     round(usage.used  / (1024**3), 2),
                "free_gb":     round(usage.free  / (1024**3), 2),
                "percent":     usage.percent,
            }
        except: pass
    # I/O counters
    try:
        io = psutil.disk_io_counters()
        disks["_io"] = {
            "read_mb":  round(io.read_bytes  / (1024**2), 1),
            "write_mb": round(io.write_bytes / (1024**2), 1),
        }
    except: pass
    return disks

def get_gpu_info():
    """Coba baca GPU via wmic (Windows only)."""
    try:
        out = subprocess.check_output(
            ["wmic", "path", "win32_videocontroller", "get",
             "Name,AdapterRAM,DriverVersion", "/format:csv"],
            timeout=5, stderr=subprocess.DEVNULL
        ).decode(errors="ignore")
        gpus = []
        for line in out.strip().splitlines()[1:]:
            parts = line.strip().split(",")
            if len(parts) >= 4 and parts[1]:
                ram_bytes = int(parts[1]) if parts[1].isdigit() else 0
                gpus.append({
                    "name":       parts[2],
                    "vram_mb":    ram_bytes // (1024**2),
                    "driver":     parts[3],
                })
        return gpus
    except: return []

def get_battery_info():
    try:
        b = psutil.sensors_battery()
        if b:
            return {"percent": b.percent, "plugged": b.power_plugged,
                    "secs_left": b.secsleft}
    except: pass
    return None

def get_temps():
    """Suhu sensor (kalau tersedia)."""
    try:
        temps = psutil.sensors_temperatures()
        result = {}
        for name, entries in temps.items():
            result[name] = [{"label": e.label, "current": e.current,
                             "high": e.high, "critical": e.critical}
                            for e in entries]
        return result
    except: return {}

# ==========================================
# SOFTWARE & OS
# ==========================================
def get_os_info():
    uname = platform.uname()
    return {
        "system":       uname.system,
        "node":         uname.node,
        "release":      uname.release,
        "version":      uname.version,
        "machine":      uname.machine,
        "processor":    uname.processor,
        "python":       platform.python_version(),
        "boot_time":    datetime.datetime.fromtimestamp(
                            psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
        "uptime_hours": round((time.time() - psutil.boot_time()) / 3600, 2),
    }

def get_top_processes(n=10):
    """Top N proses berdasarkan RAM."""
    procs = []
    for p in psutil.process_iter(["pid","name","memory_percent","cpu_percent","status"]):
        try:
            procs.append(p.info)
        except: pass
    procs.sort(key=lambda x: x.get("memory_percent") or 0, reverse=True)
    return procs[:n]

def get_installed_python_packages():
    """Daftar package Python yang terinstall."""
    try:
        out = subprocess.check_output(
            ["pip", "list", "--format=json"],
            timeout=10, stderr=subprocess.DEVNULL
        ).decode(errors="ignore")
        pkgs = json.loads(out)
        return {p["name"]: p["version"] for p in pkgs}
    except: return {}

def get_startup_programs():
    """Program startup Windows via wmic."""
    try:
        out = subprocess.check_output(
            ["wmic", "startup", "get", "Name,Command", "/format:csv"],
            timeout=5, stderr=subprocess.DEVNULL
        ).decode(errors="ignore")
        items = []
        for line in out.strip().splitlines()[1:]:
            parts = line.strip().split(",")
            if len(parts) >= 3 and parts[1]:
                items.append({"name": parts[1], "command": parts[2]})
        return items
    except: return []

def get_running_services():
    """Service Windows yang sedang running."""
    try:
        out = subprocess.check_output(
            ["sc", "query", "type=", "all", "state=", "running"],
            timeout=5, stderr=subprocess.DEVNULL
        ).decode(errors="ignore")
        services = [line.split("SERVICE_NAME:")[-1].strip()
                    for line in out.splitlines()
                    if "SERVICE_NAME:" in line]
        return services
    except: return []

# ==========================================
# NETWORK
# ==========================================
def get_network_info():
    result = {}
    # Interface dan IP
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    for iface, addr_list in addrs.items():
        st = stats.get(iface)
        result[iface] = {
            "is_up":    st.isup if st else False,
            "speed_mb": st.speed if st else 0,
            "addresses": [{"family": str(a.family), "address": a.address}
                          for a in addr_list],
        }
    # I/O network
    try:
        io = psutil.net_io_counters()
        result["_io"] = {
            "sent_mb":   round(io.bytes_sent / (1024**2), 2),
            "recv_mb":   round(io.bytes_recv / (1024**2), 2),
            "packets_sent": io.packets_sent,
            "packets_recv": io.packets_recv,
        }
    except: pass
    # Hostname dan IP publik
    try:
        result["_host"] = {
            "hostname":   socket.gethostname(),
            "local_ip":   socket.gethostbyname(socket.gethostname()),
        }
    except: pass
    # IP publik
    try:
        pub = requests.get("https://api.ipify.org", timeout=5).text.strip()
        result["_host"]["public_ip"] = pub
    except: pass
    # Koneksi aktif
    try:
        conns = psutil.net_connections(kind="inet")
        result["_active_connections"] = len([c for c in conns
                                             if c.status == "ESTABLISHED"])
    except: pass
    return result

def get_wifi_info():
    """SSID WiFi aktif (Windows)."""
    try:
        out = subprocess.check_output(
            ["netsh", "wlan", "show", "interfaces"],
            timeout=5, stderr=subprocess.DEVNULL
        ).decode(errors="ignore")
        info = {}
        for line in out.splitlines():
            if "SSID" in line and "BSSID" not in line:
                info["ssid"] = line.split(":")[-1].strip()
            if "Signal" in line:
                info["signal"] = line.split(":")[-1].strip()
            if "Radio type" in line:
                info["radio"] = line.split(":")[-1].strip()
        return info
    except: return {}

# ==========================================
# UMBRA ENVIRONMENT
# ==========================================
def map_tools():
    try:
        tools = []
        for f in os.listdir(TOOLS_DIR):
            if f.endswith(".py"):
                fpath = os.path.join(TOOLS_DIR, f)
                size  = os.path.getsize(fpath)
                tools.append({"name": f, "size_bytes": size})
        return tools
    except: return []

def map_core_files():
    """File-file di UMBRA_CORE."""
    try:
        files = []
        for f in os.listdir(CORE_DIR):
            fpath = os.path.join(CORE_DIR, f)
            if os.path.isfile(fpath):
                files.append({
                    "name":        f,
                    "size_bytes":  os.path.getsize(fpath),
                    "modified":    datetime.datetime.fromtimestamp(
                                       os.path.getmtime(fpath)
                                   ).strftime("%Y-%m-%d %H:%M"),
                })
        return files
    except: return []

# ==========================================
# PULSE CHECK — MASTER FUNCTION
# ==========================================
def pulse_check(deep: bool = False) -> dict:
    """
    Kumpulkan awareness lingkungan secara menyeluruh.
    deep=True untuk scan berat (packages, startup, services) — lebih lambat.
    """
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    awareness = {
        "timestamp":   ts,
        "status":      "OPERATIONAL",

        # Hardware
        "cpu":         get_cpu_info(),
        "ram":         get_ram_info(),
        "disks":       get_disk_info(),
        "gpu":         get_gpu_info(),
        "battery":     get_battery_info(),
        "temps":       get_temps(),

        # OS & Software
        "os":          get_os_info(),
        "top_procs":   get_top_processes(10),
        "wifi":        get_wifi_info(),

        # Network
        "network":     get_network_info(),

        # UMBRA Environment
        "tools":       map_tools(),
        "tools_count": len(map_tools()),
        "core_files":  map_core_files(),
    }

    # Deep scan (lebih lambat, jalankan tiap beberapa siklus)
    if deep:
        awareness["python_packages"]  = get_installed_python_packages()
        awareness["startup_programs"] = get_startup_programs()
        awareness["running_services"] = get_running_services()

    # 1. Simpan ke ChromaDB
    try:
        srac_memory.upsert(
            ids=[f"pulse_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"],
            documents=[json.dumps(awareness, default=str)],
            metadatas=[{"type": "system_pulse", "date": ts}]
        )
    except Exception as e:
        print(f"[!] ChromaDB upsert gagal: {e}")

    # 2. POST ke Server Hub
    try:
        requests.post(
            f"{SERVER_URL}/pulse",
            json={"data": awareness},
            timeout=5
        )
    except Exception as e:
        print(f"[!] Server POST gagal: {e}")

    return awareness

# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    DEEP_INTERVAL = 6  # deep scan tiap 6 siklus (tiap 3 jam)
    cycle = 0

    print("=" * 55)
    print(" UMBRA PULSE v3.0 — DEEP ENVIRONMENTAL AWARENESS")
    print(f" Server  : {SERVER_URL}/pulse")
    print(f" ChromaDB: {CORE_DIR}")
    print(f" Interval: 30 menit | Deep scan: tiap {DEEP_INTERVAL} siklus")
    print("=" * 55)

    while True:
        try:
            cycle += 1
            is_deep = (cycle % DEEP_INTERVAL == 1)  # siklus 1, 7, 13, ...
            data = pulse_check(deep=is_deep)
            v    = data["cpu"]
            r    = data["ram"]
            n    = data["network"].get("_host", {})

            print(
                f"[{data['timestamp']}] "
                f"CPU:{v['usage_percent']}% | "
                f"RAM:{r['percent']}% ({r['free_mb']}MB free) | "
                f"Tools:{data['tools_count']} | "
                f"IP:{n.get('local_ip','?')} | "
                f"{'[DEEP]' if is_deep else ''}"
            )
            time.sleep(1800)

        except KeyboardInterrupt:
            print("[*] Pulse terminated.")
            break
        except Exception as e:
            print(f"[!] PULSE_ERR: {e}")
            time.sleep(30)