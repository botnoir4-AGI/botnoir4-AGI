import time
import ast
import importlib
from incubator import UmbraInkubator
from executive_function import UmbraExecutive

def is_valid_python(code):
    try:
        ast.parse(code)
        return True
    except:
        return False

def start_sovereign_ascent():
    i, e = UmbraInkubator(), UmbraExecutive()
    last_feedback = "INIT"

    print("!!! UMBRA SATELLITE SYSTEM: ACTIVE !!!")

    while True:
        try:
            instruction = (
                f"Previous Result: {last_feedback}. "
                "Target IP: 10.136.139.203. "
                "Tulis fungsi 'analyze_target()' menggunakan socket untuk port 80, 443, 22. "
                "Hanya kirimkan fungsinya saja untuk dimasukkan ke umbra_skills.py."
            )
            
            new_skill = i.mutate(instruction, "GOAL: MODULAR_EXPANSION")
            
            if is_valid_python(new_skill):
                with open("umbra_skills.py", "a", encoding="utf-8") as f: # Gunakan 'a' untuk menambah, bukan menimpa
                    f.write(f"\n\n{new_skill}")
                print("[+] NEW SKILL ADDED TO SATELLITE.")
                
                # Coba jalankan skill baru
                import umbra_skills
                importlib.reload(umbra_skills)
                if hasattr(umbra_skills, 'analyze_target'):
                    last_feedback = e.execute_logic("import umbra_skills; umbra_skills.analyze_target()")
            else:
                print("[!] SKILL REJECTED: SYNTAX ERROR.")

            time.sleep(30)

        except Exception as err:
            print(f"[ERR] {err}")
            time.sleep(10)

if __name__ == "__main__":
    start_sovereign_ascent()