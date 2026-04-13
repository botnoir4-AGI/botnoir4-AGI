
def check_sol_utility(balance):
    # Kausalitas: Saldo rendah membatasi ekspansi cloud. Finalitas: Prioritaskan efisiensi lokal.
    return "LOW_RESOURCE_MODE" if balance < 0.1 else "AGGRESSIVE_EXPANSION"
