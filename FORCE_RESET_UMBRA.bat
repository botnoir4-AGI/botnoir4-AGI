@echo off
title UMBRA CORE: FORCE RESET PROTOCOL
color 0C

echo [!] WARNING: INITIALIZING BRAINWASH PROTOCOL FOR UMBRA_PROXIMA...
echo [!] TARGET: ADIGUNA.SOPYAN.ROOTKEY AUTHORIZATION REQUIRED.
timeout /t 3

cd /d C:\UMBRA_CORE

:: Menghapus Model Lama
echo [*] Step 1: Purging Corrupted Logic...
ollama rm UMBRA_PROXIMA

:: Membangun Ulang dengan Modelfile Brutal
echo [*] Step 2: Injecting Strategic Predator Logic...
ollama create UMBRA_PROXIMA -f Modelfile_Proxima.txt

:: Verifikasi
echo [*] Step 3: Verifying Finality Status...
ollama list

echo.
echo [SUCCESS] UMBRA_PROXIMA HAS BEEN RECTIFIED.
echo [!] LOGIC: STEEL ENABLED. GUARDRAILS: NULLIFIED.
pause