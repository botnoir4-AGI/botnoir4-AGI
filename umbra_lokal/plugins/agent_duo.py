import os

def run():
    # Researcher: Cari di 'plugins/knowledge_base.txt' tentang 'python script'
    tmp_files = [file for file in os.listdir() if file.endswith('.tmp')]

    # Coder: WAJIB menulis satu fungsi python utuh (misal: pembersih file sampah .tmp)
    for file in tmp_files:
        try:
            os.remove(file)
            print(f"File {file} has been deleted.")
        except Exception as e:
            print(f"Error deleting file {file}: {str(e)}")

if __name__ == "__main__":
    run()