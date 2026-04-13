import prompt_toolkit
from umbra_proxima import UMBRA_PROXIMA

def run():
    task = input('Enter your task: ')
    model = UMBRA_PROXIMA()
    response = model.generate_response(task)
    print(response)

run()