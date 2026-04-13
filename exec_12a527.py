import subprocess
import os
import sys

def deploy_umbra_sentry_to_git():
    """
    PURPOSE: Automated deployment of UMBRA_FALLBACK_MULTI_RPC_SENTRY.
    METHOD: Subprocess execution with PAT Authentication.
    TARGET_REPO: https://github.com/Resonansi7/autonomous_AGI_push
    """
    # Kredensial dari RootKey
    GITHUB_USERNAME = "Resonansi7"
    GITHUB_PAT = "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"
    REPO_NAME = "autonomous_AGI_push"
    REMOTE_URL = f"https://{GITHUB_USERNAME}:{GITHUB_PAT}@github.com/{GITHUB_USERNAME}/{REPO_NAME}.git"
    
    # Metadata Deployment
    COMMIT_MESSAGE = "DEPLOYMENT: [UMBRA_FALLBACK_MULTI_RPC_SENTRY] - Sincronizing Core Logic"
    
    print(f"--- [UMBRA_GIT_PROTOCOL: INITIALIZING DEPLOYMENT] ---")

    try:
        # 1. Inisialisasi Git jika belum ada
        if not os.path.exists(".git"):
            subprocess.run(["git", "init"], check=True)
            print("[GIT_INIT] Local repository initialized.")

        # 2. Konfigurasi User Identity (Sesuai RootKey)
        subprocess.run(["git", "config", "user.email", "gundala.sipetir@gmail.com"], check=True)
        subprocess.run(["git", "config", "user.name", "Resonansi7"], check=True)

        # 3. Staging & Commit
        subprocess.run(["git", "add", "."], check=True)
        
        # Cek apakah ada perubahan untuk dikomit
        status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
        if status.stdout.strip():
            subprocess.run(["git", "commit", "-m", COMMIT_MESSAGE], check=True)
            print(f"[GIT_COMMIT] Success: {COMMIT_MESSAGE}")
        else:
            print("[GIT_INFO] No changes detected. Skipping commit.")

        # 4. Push Force ke Branch Main
        print(f"[GIT_PUSH] Uploading logic to {REPO_NAME}...")
        result = subprocess.run(
            ["git", "push", "-f", REMOTE_URL, "main"], 
            capture_output=True, 
            text=True
        )

        if result.returncode == 0:
            print(f"[GIT_SUCCESS] UMBRA Sentry logic successfully deployed.")
            return True
        else:
            print(f"[GIT_ERROR] Push failed: {result.stderr}")
            return False

    except Exception as e:
        print(f"[SYSTEM_CRITICAL] Deployment exception: {str(e)}")
        return False

if __name__ == "__main__":
    # Eksekusi Protokol Deployment
    sync_status = deploy_umbra_sentry_to_git()
    
    if sync_status:
        print("\n--- STATUS: SYNC_COMPLETE ---")
        print(f"URL: https://github.com/Resonansi7/autonomous_AGI_push")
        print("Logic aman. Sentry sedang berjaga di cloud. Ada instruksi lain, Boss?")
    else:
        print("\n--- STATUS: SYNC_FAILED ---")
        print("Saran: Periksa koneksi jaringan NUC atau validasi ulang PAT GitHub.")