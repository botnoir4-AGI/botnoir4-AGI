@echo off
title UMBRA AGENCY: COMMAND CENTER
color 0B

echo 🌑 UMBRA SYSTEM: INITIALIZING AGENTIC INFRASTRUCTURE...
echo [!] AUTHORIZATION: ADIGUNA.SOPYAN.ROOTKEY
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
timeout /t 2

:: 1. Menjalankan Ollama Service (di background)
echo [*] Launching Brain: UMBRA_PROXIMA (Ollama Service)...
start /min "Ollama" ollama serve
timeout /t 5

:: 2. Menjalankan Price Scanner
echo [*] Activating Sense: Price Scanner (SOL Monitor)...
start "Price Scanner" python C:\UMBRA_CORE\price_scanner.py
timeout /t 2

:: 3. Menjalankan Sentinel Hybrid
echo [*] Activating Nerve: Sentinel Hybrid (Telegram Uplink)...
start "Sentinel" python C:\UMBRA_CORE\sentinel.py
timeout /t 2

:: 4. Menjalankan Wallet Watcher
echo [*] Activating Sense: Wallet Watcher (On-Chain SOL)...
start "Wallet Watcher" python C:\UMBRA_CORE\wallet_watcher.py

:: 5. Menjalankan Airdrop Watcher
echo [*] Activating Radar: Airdrop & Token Scanner...
start "Airdrop Watcher" python C:\UMBRA_CORE\airdrop_watcher.py

:: 6. Menjalankan Dashboard Composer
echo [*] Activating Composer: Executive Report Generator...
start "Dashboard" python C:\UMBRA_CORE\dashboard_composer.py

echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo [SUCCESS] ALL MODULES ARE ONLINE.
echo [!] MONITORING C:\UMBRA_CORE...
echo [!] CHECK YOUR TELEGRAM FOR UPLINK CONFIRMATION.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
pause