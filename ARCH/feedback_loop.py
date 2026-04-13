import os, json
def process_outcome(success):
    mem_path = r'C:\UMBRA_CORE\ARCH\semantic_memory.log'
    with open(mem_path, 'a') as f:
        f.write(f'[FEEDBACK] Success: {success} | Adjusting neural weights...\n')
    # Trigger heuristic shift if failure detected
    if not success:
        exec(open(r'C:\UMBRA_CORE\ARCH\heuristics_engine.py').read())