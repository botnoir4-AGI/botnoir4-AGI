import csv

grass_price = 15.0

with open('C:\\UMBRA_CORE\\Causal_Substrate\\mining_stats.csv', 'r') as file:
    reader = csv.reader(file)
    
    for _ in range(4):
        next(reader, None)

    row = next(reader, None)  # Baca 1 baris terakhir
    income = int(row[1]) * grass_price

print(f"Income: {income}")