import csv

# Buka file 'C:\UMBRA_CORE\Causal_Substrate\mining_stats.csv'
with open('C:\\UMBRA_CORE\\Causal_Substrate\\mining_stats.csv', 'r') as file:
    reader = csv.reader(file)
    
    # Baca 5 baris terakhir
    for _ in range(4):
        next(reader, None)

    # Print setiap baris ke layar menggunakan loop
    for row in reader:
        print(f"[{row[0]}] | GRASS: {row[1]} | DAWN: {row[2]}")
        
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
        
    except Exception as e:
        logger.error(f"Sync Error: {e}")
            
    time.sleep(20)

# Tambahkan baris di paling bawah
logger.info('ESTIMASI INCOME: Rp ' + str(val_grass_rp * 0.5))