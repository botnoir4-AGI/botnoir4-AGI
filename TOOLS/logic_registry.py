def record_logic(cycle, decision, outcome):
    with open('logic_history.log', 'a') as f:
        f.write(f'[{cycle}] DECISION: {decision} | OUTCOME: {outcome}\n')