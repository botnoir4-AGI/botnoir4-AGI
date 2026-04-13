
def adjust_heuristics(win_rate):
    explore = 0.8 if win_rate < 0.6 else 0.4
    return {"explore": explore, "caution": 1.0 - explore}
