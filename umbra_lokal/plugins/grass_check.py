import requests
import time

def run():
    target_urls = ['https://google.com', 'https://getgrass.io']
    total_latency = 0
    
    for url in target_urls:
        start_time = time.time()
        response = requests.get(url, timeout=5)
        end_time = time.time()
        
        latency = (end_time - start_time) * 1000
        total_latency += latency
        
        if response.status_code == 200 and total_latency / len(target_urls) < 200:
            print('STATUS: MINING OPTIMIZED')