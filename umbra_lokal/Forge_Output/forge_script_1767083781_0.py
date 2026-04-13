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
                    raise ValueError("CSV file is empty or has fewer than 4 rows")
                row = rows[-1]  # Get the last row
                return int(row[1]) * self.grass_price

    def log_data(self):
        try:
            val_dawn_rp = DAWN_POIN_ANDA * 0.0003 * usdt_idr * 10  # Multiplier spekulasi
            total_gabungan = val_grass_rp + val_dawn_rp
            
            logger.success(f"💰 Total Est: Rp{total_gabungan:,.0f} | GRASS: ${grass_usd} | Kurs: Rp{usdt_idr:,.0f}")
            logger.debug(f"Breakdown: Grass Rp{val_grass_rp:,.0f} | DAWN Rp{val_dawn_rp:,.0f}")

            # CEK GAP PASAR
            for g_sym, t_sym in targets:
                global_p = get_global_price(g_sym)
                local_p = get_indodax_price(t_sym)
                if global_p and local_p:
                    gap = ((local_p - (global_p * usdt_idr)) / (global_p * usdt_idr)) * 100
                    if abs(gap) > 0.18:
                        logger.warning(f"🚀 GAP ALERT! {t_sym}: {gap:.2f}%")
        
        except ValueError as e:
            logger.error(f"CSV file error: {e}")
        except Exception as e:
            logger.error(f"Sync Error: {e}")
            
        time.sleep(20)