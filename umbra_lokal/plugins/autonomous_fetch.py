import re
import os

def run():
    try:
        with open('RESEARCH_NOTES.txt', 'r') as f:
            research_notes = f.read()
    except FileNotFoundError:
        print("Saya gagal menemukan URL di teks ini, berikan regex Python yang tepat untuk mengambil link GitHub dari data ini")
        return

    url_regex = input("Berikan regex Python yang tepat untuk mengambil link GitHub dari data ini: ")
    urls = re.findall(url_regex, research_notes)

    if not urls:
        print("Tidak dapat menemukan URL")
        return

    for url in urls:
        try:
            os.makedirs('source', exist_ok=True)
            with open(os.path.join('source', 'code.txt'), 'w') as f:
                f.write(f"fetch_code('{url}')")
        except Exception as e:
            print(f"Gagal mengunduh kode: {e}")

    print("Self-Correction Protocol: Folder 'source' terisi")