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
        logger.error(f"Permission denied: {file_path}")
        return None
    except Exception as e:
        logger.error(f"CSV loading error: {e}")
        return None

def analyze_data(income):
    try:
        total_gabungan = income + val_dawn_rp  # Add DAWN value later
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
    except Exception as e:
        logger.error(f"Analysis error: {e}")

income = load_csv('C:\\UMBRA_CORE\\Causal_Substrate\\mining_stats.csv')
if income is not None:
    analyze_data(income)
else:
    logger.warning("No data loaded. Skipping analysis.")

time.sleep(20)