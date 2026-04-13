import os
import zipfile

def run():
    # Check if file exists before zipping
    if not os.path.exists('plugins/knowledge_base.txt'):
        print("Skipping knowledge base, proceeding with backup...")
    
    # Zip all .py files in the main folder and plugins folder
    zip_file = 'FINAL_WAR_CHEST_2025.zip'
    with zipfile.ZipFile(zip_file, 'w') as zip:
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith('.py'):
                    zip.write(os.path.join(root, file))