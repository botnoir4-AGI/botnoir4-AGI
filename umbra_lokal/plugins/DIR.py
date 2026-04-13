import os

def run():
    plugins_dir = 'plugins'
    for file in os.listdir(plugins_dir):
        file_path = os.path.join(plugins_dir, file)
        if os.path.isfile(file_path):
            print(f"File: {file}, Size: {os.path.getsize(file_path)} bytes")

if __name__ == "__main__":
    run()