import csv

# Buka file 'C:\UMBRA_CORE\Causal_Substrate\mining_stats.csv'
with open('C:\\UMBRA_CORE\\Causal_Substrate\\mining_stats.csv', 'r') as file:
    reader = csv.reader(file)
    
    # Baca 5 baris terakhir
    for _ in range(4):
        next(reader, None)

    # Print setiap baris ke layar menggunakan loop
    for row in reader:
        print(row)