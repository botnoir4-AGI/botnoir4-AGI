import imaplib
import email

EMAIL = "fwd.idein@gmail.com"
APP_PASS = "mgwsqaahxifvbwao"

def one_shot_search():
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(EMAIL, APP_PASS)
        
        # Kita cari di "All Mail" agar mencakup semua folder (termasuk folder Update/Promo)
        # Nama folder All Mail di Gmail biasanya '[Gmail]/All Mail'
        mail.select('"[Gmail]/All Mail"') 
        
        print(f"[*] Searching for Infrastructure Keys in All Mail...")
        
        # Cari kata kunci yang pasti ada di email hosting
        status, messages = mail.search(None, '(OR BODY "Rumahweb" BODY "cPanel")')
        ids = messages[0].split()

        if ids:
            print(f"[!!!] Found {len(ids)} relevant emails.")
            # Ambil subjek dari 5 email terbaru saja
            for mail_id in ids[-5:]:
                res, msg_data = mail.fetch(mail_id, "(RFC822)")
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        print(f" [+] Found: {msg['subject']} (From: {msg['from']})")
        else:
            print("[-] No infrastructure emails found. They might have been deleted.")

        mail.logout()
    except Exception as e:
        print(f"[-] Error: {e}")

if __name__ == "__main__":
    one_shot_search()