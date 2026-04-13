import os
def update_capability_index():
    tools = os.listdir(r'C:\UMBRA_CORE\TOOLS')
    with open(r'C:\UMBRA_CORE\ARCH\semantic_memory.log', 'a') as f:
        f.write(f'[DISCOVERY] Found {len(tools)} tools. Updating cognitive map.\n')
    return tools