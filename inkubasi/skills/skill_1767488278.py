# PROMPT: periksa di folder  C:\UMBRA_CORE\inkubasi ada file apa saja dan berikan output buat/simpan di audit.txt
# HEALED: YES

from bs4 import BeautifulSoup

import os
import requests

# Set the User-Agent header to avoid getting blocked
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}

# List of files in the directory C:\UMBRA_ CORE\inkubasi
files = os.listdir(r'C:\UMBRA_ CORE\inkubasi')

# Create an audit file to store the output
audit_file = open('audit.txt', 'w')

for file in files:
    # Check if each file is a .txt file
    if file.endswith('.txt'):
        try:
            # Send a request to the file's URL and get its content
            response = requests.get(f'http://example.com/{file}', headers=headers)
            
            # Parse the HTML content using BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find common news tags like <h3>, <h2>, or <a> with classes
            for tag in soup.find_all(['h3', 'h2', 'a']):
                print(tag.text, file=audit_file)
        except Exception as e:
            # Add error handling to see why a request fails
            audit_file.write(f'Error with {file}: {str(e)}\n')

# Close the audit file
audit_file.close()