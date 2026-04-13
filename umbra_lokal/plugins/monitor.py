import psutil
import platform

def run():
    # Get system information
    print(f"System: {platform.system()}")

    # Get CPU usage
    cpu_usage = psutil.cpu_percent()
    print(f"CPU Usage: {cpu_usage}%")

    # Get memory information
    mem = psutil.virtual_memory()
    total_ram_gb = round(mem.total / (1024.0 **3), 2)
    ram_usage_percentage = mem.percent
    print(f"Total RAM: {total_ram_gb} GB")
    print(f"RAM Usage: {ram_usage_percentage}%")

run()