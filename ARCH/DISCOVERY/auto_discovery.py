import os
def discover_new_tools():
    tools = os.listdir(r'C:\UMBRA_CORE\TOOLS')
    with open(r'C:\UMBRA_CORE\ARCH\semantic_memory.log', 'a') as f:
        f.write(f'[DISCOVERY] Found {len(tools)} tools in registry.\n')
    return tools