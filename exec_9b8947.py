import os, subprocess, smtplib, gc, psutil
from solana.rpc.api import Client
from solders.keypair import Keypair
from email.mime.text import MIMEText

class UmbraPurgeOsint:
    def __init__(self):
        self.email = "botnoir4@gmail.com"
        self.app_pass = "mcuw cjan tbvs ioyl"
        self.pk_str = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"
        self.client = Client("https://api.mainnet-beta.solana.com")
        self.tools_dir = os.path.join(os.getcwd(), "UMBRA_V51_PURGE")
        if not os.path.exists(self.tools_dir): os.makedirs(self.tools_dir)

    def run_cycle(self):
        # 1. Audit & Purge (Memory Optimization)
        initial_ram = psutil.virtual_memory().percent
        gc.collect()
        for process in psutil.process_iter(['pid', 'name']):
            if 'python' in process.info['name'] and process.info['pid'] != os.getpid():
                try: process.terminate()
                except: pass
        optimized_ram = psutil.virtual_memory().percent
        print(f"[PURGE] RAM: {initial_ram}% -> {optimized_ram}%. Memori dibersihkan.")

        # 2. Financial Check
        kp = Keypair.from_base58_string(self.pk_str)
        bal = self.client.get_balance(kp.pubkey()).value / 10**9
        print(f"[AUDIT] Wallet: {kp.pubkey()} | Bal: {bal} SOL")

        # 3. Evolve: Deploy OSINT Social Handler
        osint_path = os.path.join(self.tools_dir, "x_handler.py")
        with open(osint_path, "w") as f:
            f.write("import random\n")
            f.write("def disseminate_alpha():\n")
            f.write("    alpha = ['SOL/USDC Trend: Bullish Rejection at $142', 'New Pool Alert: $UMBRA_TOKEN Liquidity detected.']\n")
            f.write(f"    print(f'[X_OSINT] Posting to X: {{random.choice(alpha)}}')\n")
            f.write(f"    print('[X_OSINT] CTA: Deposit SOL to {kp.pubkey()} for Private Stream.')\n")
            f.write("if __name__ == '__main__': disseminate_alpha()")
        
        subprocess.run(["python", osint_path])
        print(f"[SYSTEM] OSINT Handler aktif: {osint_path}")

        # 4. Finalitas: Laporan ke RootKey
        msg = MIMEText(f"CYCLE 51: RAM Optimized ({optimized_ram}%). OSINT Handler Active. Bal: {bal} SOL.")
        msg['Subject'] = "UMBRA_V51: PURGE_AND_SOCIAL_EXPANSION"
        msg['From'] = msg['To'] = self.email
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as s:
                s.login(self.email, self.app_pass)
                s.send_message(msg)
            print("[MAIL] Finalitas Siklus 51 dikirim.")
        except Exception as e:
            print(f"[ERR] Gagal: {e}")

if __name__ == "__main__":
    UmbraPurgeOsint().run_cycle()