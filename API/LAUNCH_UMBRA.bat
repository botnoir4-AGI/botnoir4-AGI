@echo off
title UMBRA MULTI-AGENT ORCHESTRATOR [AGI_MODE]
color 0b

echo [*] Menginisialisasi Arsitektur UMBRA (Finalitas Logic)...
cd /d "C:\UMBRA_CORE\API"

:: 1. Menjalankan Gateway API (Gemini UI Bridge)
echo [*] Meluncurkan UMBRA_API_GATEWAY (Port 8001)...
start "UMBRA_API_GATEWAY" cmd /k "python umbra_api_new.py"

:: Tunggu agar browser session siap
timeout /t 8 /nobreak >nul

:: 2. Menjalankan SRAC Pulse (Indera & Audit Lingkungan)
echo [*] Meluncurkan UMBRA_PULSE (Environmental Awareness)...
start "UMBRA_PULSE" cmd /k "python umbra_pulse.py"

:: 3. Menjalankan Brain POC (Kesadaran Proaktif/AGI Loop)
echo [*] Meluncurkan UMBRA_BRAIN (Proactive Orchestration)...
start "UMBRA_BRAIN" cmd /k "python umbra_brain.py"

:: 4. Menjalankan Commander v3.6 (Executor & Self-Heal)
echo [*] Meluncurkan UMBRA_COMMANDER (The Executive Hand)...
start "UMBRA_COMMANDER" cmd /k "python umbra_commander_v3.py"

:: 5. Menjalankan WhatsApp Bot (The Interface)
echo [*] Meluncurkan WA-CHATBOT (The Mouthpiece)...
start "UMBRA_WA_BRIDGE" cmd /k "node wa-chatbot.js"

echo ===========================================================
echo [SUCCESS] Arsitektur AGI UMBRA telah Aktif Sepenuhnya.
echo Kondisi Sistem: PROACTIVE_LOGIC_ON.
echo Jangan tutup jendela ini agar loop tetap berjalan.
echo ===========================================================
pause