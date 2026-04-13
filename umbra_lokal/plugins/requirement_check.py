import subprocess
import os

def run():
    with open('RESEARCH_NOTES.txt', 'r') as f:
        research_notes = f.read()

    required_software = []
    if 'Python' in research_notes:
        required_software.append('Python')
    if 'Node.js' in research_notes:
        required_software.append('Node.js')
    if 'Docker' in research_notes:
        required_software.append('Docker')

    with open('SYSTEM_READY.txt', 'w') as f:
        for software in required_software:
            f.write(f"{software}\n")

    for software in required_software:
        if software == 'Python':
            try:
                subprocess.run(['python', '--version'], check=True)
            except FileNotFoundError:
                print(f"Error: Python not found on the system.")
        elif software == 'Node.js':
            try:
                subprocess.run(['node', '--version'], check=True)
            except FileNotFoundError:
                print(f"Error: Node.js not found on the system.")
        elif software == 'Docker':
            try:
                subprocess.run(['docker', '--version'], check=True)
            except FileNotFoundError:
                print(f"Error: Docker not found on the system.")

    print("Pre-Deployment Audit Complete.")