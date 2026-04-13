def update_heuristics(win_rate):
    # Jika win rate stagnan, tingkatkan eksplorasi secara agresif
    explore = 0.5 + (1.0 - win_rate) * 0.2
    with open(r'C:\UMBRA_CORE\ARCH\weights.json', 'w') as f:
        f.write(str({"explore": round(explore, 2)}))
    return explore