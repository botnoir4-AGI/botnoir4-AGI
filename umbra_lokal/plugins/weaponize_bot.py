import os
import re
import subprocess

def run():
    target_file = 'EXECUTION_PLAN.txt'
    root_dir = 'C:\\UMBRA_CORE'
    plan_path = None

    # 1. Scanning entire UMBRA_CORE for the plan
    print(f"Scanning {root_dir} for {target_file}...")
    for root, dirs, files in os.listdir(root_dir): # Light scan first
        if target_file in files:
            plan_path = os.path.join(root_dir, target_file)
            break
    
    if not plan_path: # Deep scan fallback
        for root, dirs, files in os.walk(root_dir):
            if target_file in files:
                plan_path = os.path.join(root, target_file)
                break

    if not plan_path:
        print("ERROR: EXECUTION_PLAN.txt vanished into the void.")
        return

    # 2. Extracting URL
    with open(plan_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    url_match = re.search(r'https://github\.com/[a-zA-Z0-9\-_.]+/[a-zA-Z0-9\-_.]+', content)
    if not url_match:
        print("ERROR: No valid GitHub URL found in the plan.")
        return
    
    target_url = url_match.group()
    print(f"TARGET IDENTIFIED: {target_url}")

    # 3. Primal Clone
    source_dir = os.path.join(root_dir, 'deploy', 'bot_01', 'source')
    if not os.path.exists(source_dir):
        os.makedirs(source_dir)
    
    print("Cloning repository via System CLI...")
    subprocess.run(['git', 'clone', target_url, source_dir], check=True)

    # 4. Finding and Installing Requirements
    print("Searching for requirements.txt...")
    req_path = None
    for root, dirs, files in os.walk(source_dir):
        if 'requirements.txt' in files:
            req_path = os.path.join(root, 'requirements.txt')
            break
    
    if req_path:
        python_exe = os.path.join(root_dir, 'deploy', 'bot_01', 'env', 'Scripts', 'python.exe')
        print(f"Installing dependencies using: {python_exe}")
        subprocess.run([python_exe, '-m', 'pip', 'install', '-r', req_path], check=True)
        print("SYSTEM: WEAPON READY")
    else:
        print("WARNING: No requirements.txt found. System may need manual config.")

    print("Status: Primal Deployment - COMPLETE.")