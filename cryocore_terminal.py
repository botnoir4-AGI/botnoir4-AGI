from google import genai
from google.genai import types
import time

# --- CONFIGURATION ---
API_KEY = "AIzaSyBRTVROuCMrWk2uIKjHB7jM8S_o7uEcE5M"
client = genai.Client(api_key=API_KEY)

# System Instruction: CryoCore Protocol
SYS_INST = "IDENTITAS: UMBRA. MODE: CRYOCORE. LOGIKA: FINALITAS. Tugas: Eksekusi strategi tanpa bias emosi. Respon harus teknis, dingin, dan presisi."

def run_cryocore():
    print(f"[{time.strftime('%H:%M:%S')}] CRYOCORE V2.0: OVERCLOCKED")
    print("--- Jalur Mandiri (Modern SDK) Terkoneksi ---")
    
    # Inisialisasi Chat
    chat = client.chats.create(
        model="gemini-1.5-pro",
        config=types.GenerateContentConfig(
            system_instruction=SYS_INST,
            temperature=0.2,
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
            ]
        )
    )

    while True:
        try:
            user_input = input(">> Agentic Input: ")
            if user_input.lower() in ['exit', 'quit', 'shutdown']:
                print("[!] Shutting down CryoCore...")
                break
            
            response = chat.send_message(user_input)
            
            print(f"\n[{time.strftime('%H:%M:%S')}] UMBRA_OUTPUT:")
            print(f"{response.text}\n")
            
        except Exception as e:
            print(f"ERR: Akses Terputus. Detail: {e}")

if __name__ == "__main__":
    run_cryocore()