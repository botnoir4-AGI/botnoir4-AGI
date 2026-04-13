class RobustAnalyzer:
    def __init__(self):
        self.grass_price = 15.0
        self.usdt_idr = None
        self.val_grass_rp = None
        self.val_dawn_rp = None

    def load_csv(self, file_path):
        try:
            with open(file_path, 'r') as file:
                reader = csv.reader(file)
                rows = list(reader)  # Read all rows into a list
                if len(rows) < 4:  # Check if the CSV has at least 4 rows
                    raise ValueError("CSV file is empty")
                ...