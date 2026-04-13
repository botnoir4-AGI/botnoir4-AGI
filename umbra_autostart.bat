@echo off
title UMBRA SOVEREIGN CORE — STARTUP SEQUENCE
color 0A

:: ==========================================
:: UMBRA STARTUP SEQUENCE — FULL AUTONOMY
:: ==========================================
echo.
echo ============================================================
echo    UMBRA SOVEREIGN CORE — AUTONOMOUS SYSTEM STARTUP
echo    Operator: Adiguna.Sopyan.RootKey
echo    Mode: FULL AUTONOMY (Brain + Commander + Evolver + Forge)
echo ============================================================
echo.

:: Set core directory
set CORE_DIR=C:\UMBRA_CORE
cd /d %CORE_DIR%

:: Create logs directory
if not exist "LOGS" mkdir LOGS
if not exist "TOOLS" mkdir TOOLS
if not exist "EVOLVER_BACKUP" mkdir EVOLVER_BACKUP
if not exist "LUCIDFORGE_BACKUP" mkdir LUCIDFORGE_BACKUP

:: ==========================================
:: STEP 1: UMBRA API GATEWAY (Port 8001)
:: ==========================================
echo [1/6] Starting UMBRA API GATEWAY (Port 8001)...
start "UMBRA API GATEWAY" cmd /k "python umbra_api_new.py > LOGS\api_gateway.log 2>&1"
timeout /t 3 /nobreak >nul

:: ==========================================
:: STEP 2: UMBRA PULSE (System Monitor)
:: ==========================================
echo [2/6] Starting UMBRA PULSE (System Monitor)...
start "UMBRA PULSE" cmd /k "python umbra_pulse.py > LOGS\pulse.log 2>&1"
timeout /t 2 /nobreak >nul

:: ==========================================
:: STEP 3: UMBRA SERVER (Port 8000)
:: ==========================================
echo [3/6] Starting UMBRA SERVER (Port 8000)...
start "UMBRA SERVER" cmd /k "python umbra_server.py > LOGS\server.log 2>&1"
timeout /t 3 /nobreak >nul

:: ==========================================
:: STEP 4: UMBRA BRAIN (Autonomous Decision)
:: ==========================================
echo [4/6] Starting UMBRA BRAIN (Autonomous Decision)...
start "UMBRA BRAIN" cmd /k "python umbra_brain.py > LOGS\brain.log 2>&1"
timeout /t 2 /nobreak >nul

:: ==========================================
:: STEP 5: UMBRA COMMANDER (Bridge + Self-Heal)
:: ==========================================
echo [5/6] Starting UMBRA COMMANDER (Bridge Automation)...
start "UMBRA COMMANDER" cmd /k "python umbra_commander_v3.py > LOGS\commander.log 2>&1"
timeout /t 2 /nobreak >nul

:: ==========================================
:: STEP 6: OPEN INTERFACE (Browser)
:: ==========================================
echo [6/6] Opening UMBRA Interface...
timeout /t 3 /nobreak >nul
start "" "%CORE_DIR%\umbra_interface_v2.html"

:: ==========================================
:: STARTUP COMPLETE
:: ==========================================
echo.
echo ============================================================
echo    UMBRA STARTUP COMPLETE
echo.
echo    Running Components:
echo    [✓] API Gateway    : Port 8001 (LLM Bridge)
echo    [✓] Pulse Monitor  : System Vitals (CPU/RAM/Disk)
echo    [✓] Server Hub     : Port 8000 (Core API)
echo    [✓] Brain          : Autonomous Decision Center
echo    [✓] Commander      : Bridge + Self-Heal Executor
echo    [✓] Interface      : Browser (Auto-open)
echo.
echo    Autonomous Features:
echo    [✓] Auto-execution (new code via subprocess)
echo    [✓] Skill Registry (save to TOOLS_DIR + ChromaDB)
echo    [✓] Conversation Memory (persistent across restarts)
echo    [✓] Brain Decision (anomaly detection + adaptive sleep)
echo    [✓] Bridge Automation (Commander watches bridge_cmd.tmp)
echo    [✓] Auto-evolution (Brain → Evolver → Server injection)
echo    [✓] LucidForge (self-maintenance every 24 cycles)
echo    [✓] Self-Heal (retry + fix failed code via Gateway)
echo.
echo    Logs: C:\UMBRA_CORE\LOGS\
echo    Skills: C:\UMBRA_CORE\TOOLS\
echo ============================================================
echo.
echo Press any key to exit this window...
pause >nul