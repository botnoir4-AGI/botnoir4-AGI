# UMBRA SKILL: cek ip publik dan latency ke 8.8.8.8
# Generated: 2026-04-03 14:48
# Intent: cek ip publik dan latency ke 8.8.8.8

"""
UMBRA BRAIN v3.0 — Adaptive Orchestration Core (Hardened)
Upgrade dari v2:
- POST ke Server Hub (visible di Interface)
- Baca Skill Registry (tahu kemampuan sistem)
- Adaptive sleep (lebih waspada saat kondisi kritis)
- Long-term goals (bukan hanya reaktif per siklus)
- Introspeksi memori percakapan user
- Anomaly detection berbasis tren
- ✅ EVOLVER INTEGRATION: Brain bisa trigger kapabilitas baru secara otonom
- ✅ HARDENING: Robust error handling, context management, and atomic file ops
"""
import os, json, time, requests, chromadb, subprocess, sys, re, traceback
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional

# ==========================================
# KONFIGURASI
# ==========================================
CORE_DIR        = r"C:\\UMBRA_CORE"
BRIDGE_CMD      = os.path.join(CORE_DIR, "bridge_cmd.tmp")
GATEWAY_URL     = "http://localhost:8001/v1/chat/completions"
SERVER_URL      = "http://localhost:8000"
LUCIDFORGE_PATH = os.path.join(CORE_DIR, "umbra_lucidforge.py")
EVOLVER_PATH    = os.path.join(CORE_DIR, "umbra_evolver.py")
BRAIN_LOG       = os.path.join(CORE_DIR, "brain.log")