
def update_heuristics(current_heur):
    # Kausalitas: Stagnasi win rate 50% memerlukan eksplorasi lebih agresif.
    new_explore = min(current_heur['explore'] + 0.05, 0.9)
    return {"explore": round(new_explore, 2), "caution": round(1.0 - new_explore, 2)}
