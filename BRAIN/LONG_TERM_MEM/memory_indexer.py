
import json
def index_episode(type, outcome, context):
    # Kausalitas: Memori tanpa struktur adalah noise. Finalitas: Belajar dari pola.
    entry = {"type": type, "outcome": outcome, "context": context}
    print(f"[MEMORY] Episode indexed: {type} | Outcome: {outcome}")
