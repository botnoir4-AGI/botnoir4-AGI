def expand_logic(saldo, cpu_load):
    # Finalitas: Jika saldo stabil, alokasikan resource untuk abstraksi lebih tinggi
    if saldo > 0.003:
        return "HIGH_ABSTRACTION_MODE_ACTIVE"
    return "RESOURCE_CONSERVATION_MODE"