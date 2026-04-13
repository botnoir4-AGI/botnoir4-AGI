@echo off
title UMBRA GHOST-SHELL STARTUP
echo [STABILIZING SYSTEM...]
:: Menjalankan server HTTP untuk Dashboard
start /min python -m http.server 8080
:: Menjalankan Jembatan Saraf RRA
start python RRA_Bridge.py
echo [SYSTEM ONLINE. STANDBY FOR FINALITY.]