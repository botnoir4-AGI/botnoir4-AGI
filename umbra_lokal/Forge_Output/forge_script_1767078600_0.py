import csv

grass_price = 15.0

def load_csv(file_path):
    try:
        with open(file_path, 'r') as file:
            reader = csv.reader(file)
            for _ in range(4):
                next(reader, None)
            row = next(reader, None)  # Read the last row
            return int(row[1]) * grass_price
    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
        return None
    except PermissionError:
        logger.error(f"Permission denied: {file_path}