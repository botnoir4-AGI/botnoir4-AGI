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
                for _ in range(4):
                    next(reader, None)
                row = next(reader, None)  # Read the last row
                return int(row[1]) * self.grass_price
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            return None
        except IsADirectoryError:
            logger.error(f"{file_path} is a directory")
            return None
        except PermissionError:
            logger.error(f"No permission to read file: {file_path}")
            return None
        except Exception as e:
            logger.error(f"CSV loading error: {e}")
            return None

    # ... (rest of the code remains the same)