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
                # ... (rest of the code remains the same)

        except FileNotFoundError as e:
            logger.error(f"Error: {e}")
            time.sleep(10)  # Wait for 10 seconds before retrying
            self.load_csv(file_path)  # Retry loading the CSV file

        except csv.Error as e:
            logger.error(f"CSV Error: {e}")
            time.sleep(10)  # Wait for 10 seconds before retrying
            self.load_csv(file_path)  # Retry loading the CSV file

        except ZeroDivisionError as e:
            logger.error(f"Zero Division Error: {e}")
            time.sleep(10)  # Wait for 10 seconds before retrying
            self.load_csv(file_path)  # Retry loading the CSV file

        except Exception as e:
            logger.error(f"Sync Error: {e}")

    def run(self):
        try:
            # ... (rest of the code remains the same)

        except Exception as e:
            logger.error(f"Error: {e}")
            time.sleep(10)  # Wait for 10 seconds before retrying
            self.run()  # Retry running the script

if __name__ == "__main__":
    analyzer = RobustAnalyzer()
    analyzer.run()