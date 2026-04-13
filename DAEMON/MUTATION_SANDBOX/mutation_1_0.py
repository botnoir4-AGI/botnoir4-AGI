import time
from psutil import cpu_percent

# Define the cycle length in seconds
cycle_length = 1

def monitor_cpu_usage(cycle):
    print(f"Monitoring CPU usage for {cycle} second(s)...")
    
    while True:
        # Get the current CPU usage as a percentage
        cpu_usage = cpu_percent(interval=0)
        
        # Print the CPU usage
        print(f"CPU Usage: {cpu_usage:.2f}%")
        
        # Sleep for 1 second before checking again
        time.sleep(1)

if __name__ == "__main__":
    monitor_cpu_usage(cycle_length)