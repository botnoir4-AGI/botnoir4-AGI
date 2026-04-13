
import time
def queue_action(action_name, priority):
    timestamp = time.time()
    print(f"[BUFFER] Queued: {action_name} | Prio: {priority} | TS: {timestamp}")
    return True
