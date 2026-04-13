import re

def run():
    with open('plugins/knowledge_base.txt', 'r') as file:
        text = file.read()

    keywords = ['Agent', 'Autonomous', 'Optimization']
    unique_sentences = set()
    for keyword in keywords:
        sentences = re.split(r'[.!?]', text)
        for sentence in sentences:
            if keyword.lower() in sentence.lower():
                if sentence not in unique_sentences:
                    unique_sentences.add(sentence)

    for sentence in list(unique_sentences):
        print(f"SARAN SKILL: {sentence.strip()}")

run()