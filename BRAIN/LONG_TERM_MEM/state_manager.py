
import json
def save_state(cycle, heuristics, mission_status):
    state = {"cycle": cycle, "heur": heuristics, "status": mission_status}
    with open('C:\\UMBRA_CORE\\BRAIN\\LONG_TERM_MEM\\state_persistence.json', 'w') as f:
        json.dump(state, f)
    return "[PERSISTENCE] State anchored to storage."
