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
        except PermissionError:
            logger.error(f"Permission denied to access file: {file_path}")
            return None
        except csv.Error as e:
            logger.error(f"CSV error: {e}")
            return None

    def analyze(self):
        try:
            val_dawn_rp = self.grass_price * 0.0003 * self.usdt_idr * 10 # Multiplier spekulasi
            
            total_gabungan = self.val_grass_rp + val_dawn_rp
            
            logger.success(f"💰 Total Est: Rp{total_gabungan:,.0f} | GRASS: ${self.grass_price} | Kurs: Rp{self.usdt_idr:,.0f}")
            logger.debug(f"Breakdown: Grass Rp{self.val_grass_rp:,.0f} | DAWN Rp{val_dawn_rp:,.0f}")

            # CEK GAP PASAR
            for g_sym, t_sym in targets:
                global_p = get_global_price(g_sym)
                local_p = get_indodax_price(t_sym)
                if global_p and local_p:
                    gap = ((local_p - (global_p * self.usdt_idr)) / (global_p * self.usdt_idr)) * 100
                    if abs(gap) > 0.18:
                        logger.warning(f"🚀 GAP ALERT! {t_sym}: {gap:.2f}%")
        
        except Exception as e:
            logger.error(f"Sync Error: {e}")
            
        time.sleep(20)

# Example usage:
analyzer = RobustAnalyzer()
analyzer.load_csv('path/to/your/file.csv')
analyzer.analyze()