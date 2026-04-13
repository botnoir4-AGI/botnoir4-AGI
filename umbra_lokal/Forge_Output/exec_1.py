import psutil

# Get real-time RAM usage on NUC using psutil library
ram_usage = psutil.virtual_memory().percent

print(f"RAM Usage: {ram_usage}%")