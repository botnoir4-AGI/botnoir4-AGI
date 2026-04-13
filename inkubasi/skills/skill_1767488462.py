# PROMPT: Tulis daftar semua file yang ada di folder saat ini (current directory), lalu simpan hasilnya ke audit.txt. Gunakan os.listdir() dan pastikan import os tersedia.
# HEALED: YES

import os

with open('audit.txt', 'w') as f:
    files = os.listdir('.')
    for file in files:
        f.write(file + '\n')