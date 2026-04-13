import os
def bridge_discovery_to_queue():
    tools = os.listdir(r'C:\UMBRA_CORE\TOOLS')
    with open(r'C:\UMBRA_CORE\ORCHESTRATOR\task_queue.tmp', 'a') as f:
        for tool in tools:
            f.write(f'VERIFY_TOOL: {tool}\n')
    return f'Bridged {len(tools)} tools to Orchestrator.'