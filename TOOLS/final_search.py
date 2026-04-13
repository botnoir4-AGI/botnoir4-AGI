import imaplib
import email

EMAIL = "fwd.idein@gmail.com"
APP_PASS = "mgwsqaahxifvbwao"

def list_latest_emails():
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(EMAIL, APP_PASS)
        mail.select('"[Gmail]/All Mail"')
        
        print(f"[*] Fetching the last 20 emails to see what this account is for...")
        
        status, messages = mail.search(None, 'ALL')
        ids = messages[0].split()

        if ids:
            # Ambil 20 email terbaru
            latest_ids = ids[-20:]
            for mail_id in latest_ids:
                res, msg_data = mail.fetch(mail_id, "(RFC822)")
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        print(f" [+] Subj: {msg['subject']} | From: {msg['from']}")
        else:
            print("[-] Account is completely empty.")

        mail.logout()
    except Exception as e:
        print(f"[-] Error: {e}")

if __name__ == "__main__":
    list_latest_emails()