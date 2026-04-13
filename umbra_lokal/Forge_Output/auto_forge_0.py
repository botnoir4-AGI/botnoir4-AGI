import csv

try:
    with open('C:/UMBRA_CORE/Causal_Substrate/mining_stats.csv', 'r') as file:
        reader = csv.reader(file)
        last_row = list(reader)[-1]
        grass = float(last_row[1])
        dawn = float(last_row[2])

    print(f"Grass Price: ${grass:.2f}")
    print(f"Dawn Price: {dawn:.2f}")

except Exception as e:
    print(f"Error: {e}")