import os
def load_tools():
    return [f for f in os.listdir('TOOLS') if f.endswith('.py')]
print(f'UMBRA_LOADER: {load_tools()}')