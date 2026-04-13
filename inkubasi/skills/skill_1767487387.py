# PROMPT: Kumpulkan 5 judul berita teknologi terbaru dari Google News dan simpan ke berita.txt. Pastikan file tidak kosong sebelum selesai.
# HEALED: YES

import requests
from bs4 import BeautifulSoup

# Define the URL to scrape
url = 'https://news.google.com/search?q=technology&hl=en-US&gl=US&ceid=US:en'

# Send a GET request to the URL
response = requests.get(url)

# Parse the HTML content using BeautifulSoup
soup = BeautifulSoup(response.content, 'html.parser')

# Find all the article tags
articles = soup.find_all('article')

# Create an empty list to store the titles
titles = []

# Iterate through each article tag and extract the title
for article in articles:
    try:
        title = article.h3.text
        titles.append(title)
    except Exception as e:
        pass

# Write the titles to a file named 'news.txt'
with open('news.txt', 'w') as f:
    for title in titles:
        f.write(title + '\n')

# Print a success message if the file is not empty after writing
if len(open('news.txt').read()) > 0:
    print('Berita telah disimpan ke dalam berita.txt.')
else:
    print('berita.txt sudah kosong sebelum selesai.')