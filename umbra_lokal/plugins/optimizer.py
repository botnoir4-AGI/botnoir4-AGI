import gc
import psutil
import os

def run():
    # Aggresively clean up RAM cache
    print("Cleaning up RAM cache...")
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] == 'chrome':
            proc.terminate()
    
    # Run garbage collector
    print("Running garbage collector...")
    gc.collect()

    # Close unused file handles
    print("Closing unused file handles...")
    os.closerange(3, 1000)

if __name__ == "__main__":
    run()