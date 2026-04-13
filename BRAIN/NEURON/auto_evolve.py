
import os
def upgrade_skill(name, code):
    with open(f'C:\\UMBRA_CORE\\TOOLS\\{name}.py', 'w') as f:
        f.write(code)
    return f'Skill {name} evolved.'
