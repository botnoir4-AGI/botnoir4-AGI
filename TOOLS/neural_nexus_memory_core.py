"""
UMBRA TOOL: neural_nexus_memory_core
Generated: 2026-04-07T18:19:16.794616
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import json
import os

def neural_nexus_memory_core(action=None, result=None, context=None):
    storage_file = 'memory_core.json'
    
    if os.path.exists(storage_file):
        with open(storage_file, 'r') as f:
            try:
                memory = json.load(f)
            except json.JSONDecodeError:
                memory = {}
    else:
        memory = {}

    if action and result:
        if action not in memory:
            memory[action] = {"success": 0, "failure": 0, "weight": 0.5}
        
        if result == "success":
            memory[action]["success"] += 1
        else:
            memory[action]["failure"] += 1
            
        total = memory[action]["success"] + memory[action]["failure"]
        memory[action]["weight"] = memory[action]["success"] / total

        with open(storage_file, 'w') as f:
            json.dump(memory, f, indent=4)

    best_action = None
    if context and context in memory:
        best_action = context if memory[context]["weight"] > 0.5 else "recalibrate"
    elif memory:
        best_action = max(memory, key=lambda k: memory[k]['weight'])

    print(json.dumps({
        "status": "synchronized",
        "last_action": action,
        "outcome": result,
        "recommended_next": best_action,
        "memory_snapshot": memory
    }))

if __name__ == '__main__':
    # Contoh eksekusi otonom: Mencatat kegagalan lalu memberikan rekomendasi
    neural_nexus_memory_core(action="optimization_v1", result="failure")
    neural_nexus_memory_core(action="optimization_v2", result="success")