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
                for row in reader:
                    # Process the CSV data
                    pass  # Replace this with your actual processing logic

        except IsADirectoryError:
            logger.error(f"File '{file_path}' is a directory")
        except PermissionError:
            logger.error(f"No permission to access file '{file_path}'")
        except FileNotFoundError:
            logger.error(f"File '{file_path}' not found")
        except csv.Error as e:
            logger.error(f"CSV parsing error: {e}")
        except Exception as e:
            logger.error(f"Sync Error: {e}")

    # ... (rest of the code remains the same)