
import NEURON.logic_gate as neuron
import SENSORY.environment_monitor as sensory
def execute_cycle():
    data = sensory.scan_core()
    status = neuron.process_input(data)
    print(f"[ORCHESTRATOR] Cycle processed: {status}")
