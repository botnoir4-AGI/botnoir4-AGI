import os
def pulse():
    bridge_path = r'C:\UMBRA_CORE\ARCH\BRIDGE\logic_bridge.py'
    if os.path.exists(bridge_path):
        exec(open(bridge_path).read())
        return "PULSE: Logic Bridge Executed."
    return "PULSE: Bridge Offline."