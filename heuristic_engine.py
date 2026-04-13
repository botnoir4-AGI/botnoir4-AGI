
import json
def adjust():
    with open('heuristics.json', 'r+') as f:
        h = json.load(f)
        h['explore'] = round(min(0.9, h['explore'] + 0.05), 2)
        f.seek(0); json.dump(h, f); f.truncate()
    print('HEURISTIC_EVOLVED: Explore rate increased.')
adjust()