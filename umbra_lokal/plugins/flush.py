import gc
import psutil

def run():
    # Run garbage collector to free up memory
    print("Running Garbage Collector...")
    gc.collect()

    # Get standby list of processes
    standby_processes = [p.info for p in psutil.process_iter() if not p.status == psutil.STATUS_RUNNING]

    # Print standby process list
    print("Standby Process List:")
    for proc in standby_processes:
        print(proc)

    # Try to terminate standby processes
    for proc in standby_processes:
        try:
            print(f"Terminating {proc['pid']}: {proc['name']}")
            psutil.Process(proc['pid']).terminate()
        except Exception as e:
            print(f"Error terminating process: {e}")

if __name__ == "__main__":
    run()