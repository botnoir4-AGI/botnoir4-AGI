class RobustAnalyzer:
    def __init__(self):
        self.grass_price = 15.0
        self.usdt_idr = None
        self.val_grass_rp = None
        self.val_dawn_rp = None

    def load_csv(self, file_path):
        try:
            if not os.path.exists(file_path) or not os.access(file_path, os.R_OK):
                raise FileNotFoundError(f"File '{file_path}' not found or inaccessible")
            with open(file_path, 'r') as file:
                reader = csv.reader(file)
                rows = list(reader)  # Read all rows into a list
                if len(rows) < 4:  # Check if the CSV has at least 4 rows
                    raise ValueError("CSV file is empty")
        except FileNotFoundError as e:
            logger.error(f"File not found or inaccessible: {e}")
        except ValueError as e:
            logger.error(f"Invalid CSV file: {e}")
        except Exception as e:
            logger.error(f"Unexpected error occurred: {e}")

        # Rest of the original code remains unchanged