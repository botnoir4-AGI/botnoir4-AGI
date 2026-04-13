import logging
import asyncio

# Initialize logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Define log formats
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Add a file handler with rotation
file_handler = logging.handlers.TimedRotatingFileHandler('log.txt', when='midnight')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

try:
    # Market analysis and gap detection code goes here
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

    await asyncio.sleep(20)
except Exception as e:
    logger.error(f"Sync Error: {e}")