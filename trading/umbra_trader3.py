"""
╔══════════════════════════════════════════════════════════════════╗
║         UMBRA HUNTER V20 - HELIUS EDITION                        ║
║         Fix: Helius RPC, Jupiter-first sell, Token-2022 fixed    ║
╚══════════════════════════════════════════════════════════════════╝

PERUBAHAN DARI V8:
  [BUG FIX] swapTransaction di-decode base64, bukan base58 (root cause gagal sign)
  [BUG FIX] Jupiter endpoint ganti ke lite-api.jup.ag (tidak diblokir Cloudflare)
  [FIX]     Fallback otomatis ke quote-api.jup.ag jika lite-api down
  [FIX]     HTTP 530/429 ditangani per-endpoint, bukan langsung fail
  [PERF]    prioritizationFeeLamports dinaikkan 1000→5000 agar tx cepat confirmed
  [PERF]    Slippage dinaikkan 250→300 bps untuk token pump.fun yang volatile
"""

import os
import json
import requests
import time
import base58
import base64
import sys
import socket
import re
import logging
from datetime import datetime, timedelta
from typing import Optional, Tuple
from pathlib import Path

import numpy as np
import urllib3

from solders.keypair import Keypair
from solders.transaction import VersionedTransaction
from solders.message import to_bytes_versioned
from solana.rpc.api import Client
from solana.rpc.types import TxOpts

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# ─────────────────────────────────────────────
#  KONFIGURASI — Ubah sesuai kebutuhan kamu
# ─────────────────────────────────────────────
PRIVATE_KEY_STRING = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"          # isi private key Base58 kamu
HELIUS_API_KEY     = "02781f66-f63f-4846-a6bc-4f012c85e6d8"
RPC_URL            = f"https://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"
MODEL_NAME         = "gemini-1.5-flash" # Atau nama identitas yang kamu inginkan
OLLAMA_URL         = "http://localhost:8001/v1/chat/completions" # Endpoint Umbra Gateway
SOL_MINT           = "So11111111111111111111111111111111111111112"

# ── Filter Token ──────────────────────────────
MIN_LIQUIDITY     = 3_000    # USD
MIN_VOLUME_24H    = 10_000   # USD
MAX_TOKEN_AGE_H   = 48       # jam

# ── Ukuran Trade ──────────────────────────────
BUY_AMOUNT_SOL    = 0.015    # Diturunkan agar ada buffer SOL lebih besar
MIN_SOL_BALANCE   = 0.005   # Minimum SOL untuk gas fee saja

# ── Target & Stop Loss ───────────────────────
PROFIT_TARGET_PCT         = 35.0    # Realistis untuk meme token (bukan 20%)
STOP_LOSS_PCT             = -5.0
TRAILING_STOP_ACTIVATION  = 3.0    # Aktifkan trailing stop saat profit >= 3%
TRAILING_STOP_PCT         = 2.0    # Jual jika turun 2% dari puncak

# ── AI Prediction ─────────────────────────────
PREDICTION_CONFIDENCE_THRESHOLD = 0.80  # Tidak terlalu ketat
AI_RETRY_COUNT                  = 2
AI_TIMEOUT_SEC                  = 60

# ── Risk Management ───────────────────────────
MAX_DAILY_LOSS_SOL       = 0.2
MAX_TRADES_PER_DAY       = 15
CONSECUTIVE_LOSS_LIMIT   = 3
COOLDOWN_AFTER_LOSS_MIN  = 30

# ── Timing ────────────────────────────────────
SCAN_INTERVAL_SEC     = 12
MONITOR_INTERVAL_SEC  = 5
MAX_HOLD_TIME_MIN     = 30   # Dinaikkan dari 20 menit

# ─────────────────────────────────────────────
#  LOGGING — tulis ke file DAN konsol
# ─────────────────────────────────────────────
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

log_filename = LOG_DIR / f"umbra_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

formatter = logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%H:%M:%S')

file_handler = logging.FileHandler(log_filename, encoding='utf-8')
file_handler.setFormatter(formatter)

console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

logger = logging.getLogger("UmbraV8")
logger.setLevel(logging.DEBUG)
logger.addHandler(file_handler)
logger.addHandler(console_handler)

HEADERS_BROWSER = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
    "Origin": "https://jup.ag",
    "Referer": "https://jup.ag/",
}


# ─────────────────────────────────────────────
#  DNS BYPASS (sama seperti V7, dipertahankan)
# ─────────────────────────────────────────────
def resolve_jup_ip() -> str:
    try:
        r = requests.get(
            "https://dns.google/resolve?name=quote-api.jup.ag&type=A",
            timeout=5,
        )
        data = r.json()
        if "Answer" in data:
            ip = data["Answer"][0]["data"]
            logger.info(f"[DNS] Jupiter IP: {ip}")
            return ip
    except Exception as e:
        logger.warning(f"[DNS] Fallback karena: {e}")
    return "172.67.163.220"


JUPITER_REAL_IP = resolve_jup_ip()
DNS_MAP = {"quote-api.jup.ag": JUPITER_REAL_IP}
_orig_getaddrinfo = socket.getaddrinfo


def patched_getaddrinfo(*args, **kwargs):
    host = args[0]
    if host in DNS_MAP:
        return _orig_getaddrinfo(DNS_MAP[host], *args[1:], **kwargs)
    return _orig_getaddrinfo(*args, **kwargs)


socket.getaddrinfo = patched_getaddrinfo


# ─────────────────────────────────────────────
#  TRACKER STATISTIK HARIAN
# ─────────────────────────────────────────────
class DailyStats:
    def __init__(self):
        self.reset()

    def reset(self):
        self.date              = datetime.now().date()
        self.total_trades      = 0
        self.winning_trades    = 0
        self.losing_trades     = 0
        self.total_pnl_sol     = 0.0
        self.consecutive_loss  = 0
        self.cooldown_until    = None

    def check_date_rollover(self):
        if datetime.now().date() != self.date:
            logger.info("=" * 60)
            logger.info(f"RINGKASAN HARIAN {self.date}")
            logger.info(f"  Total Trade : {self.total_trades}")
            logger.info(f"  Menang      : {self.winning_trades}")
            logger.info(f"  Kalah       : {self.losing_trades}")
            logger.info(f"  P&L (SOL)   : {self.total_pnl_sol:+.4f}")
            logger.info("=" * 60)
            self.reset()

    def record_trade(self, pnl_sol: float):
        self.total_trades += 1
        self.total_pnl_sol += pnl_sol
        if pnl_sol >= 0:
            self.winning_trades   += 1
            self.consecutive_loss  = 0
        else:
            self.losing_trades    += 1
            self.consecutive_loss += 1
            if self.consecutive_loss >= CONSECUTIVE_LOSS_LIMIT:
                self.cooldown_until = datetime.now() + timedelta(minutes=COOLDOWN_AFTER_LOSS_MIN)
                logger.warning(
                    f"⚠️  {self.consecutive_loss} loss berturut-turut! "
                    f"Cooldown hingga {self.cooldown_until.strftime('%H:%M:%S')}"
                )

    def is_safe_to_trade(self) -> Tuple[bool, str]:
        self.check_date_rollover()

        if self.cooldown_until and datetime.now() < self.cooldown_until:
            sisa = (self.cooldown_until - datetime.now()).seconds // 60
            return False, f"Cooldown aktif, sisa {sisa} menit"

        if abs(self.total_pnl_sol) >= MAX_DAILY_LOSS_SOL and self.total_pnl_sol < 0:
            return False, f"Daily loss limit tercapai ({self.total_pnl_sol:.4f} SOL)"

        if self.total_trades >= MAX_TRADES_PER_DAY:
            return False, f"Batas trade harian tercapai ({self.total_trades})"

        return True, "OK"


# ─────────────────────────────────────────────
#  AI PREDICTION ENGINE
# ─────────────────────────────────────────────
class PredictionEngine:
    def __init__(self, model_name: str, ollama_url: str):
        self.model_name = model_name
        self.ollama_url = ollama_url
        logger.info(f"[AI] PredictionEngine siap | Model: {model_name}")

    def get_market_data(self, token_address: str) -> Optional[dict]:
        """Ambil data pasar lengkap dari Dexscreener."""
        try:
            url = f"https://api.dexscreener.com/latest/dex/tokens/{token_address}"
            r = requests.get(url, headers=HEADERS_BROWSER, timeout=10)
            r.raise_for_status()
            data = r.json()

            pairs = data.get("pairs")
            if not pairs:
                return None

            # Pilih pair dengan liquidity tertinggi
            pair = max(pairs, key=lambda p: float(p.get("liquidity", {}).get("usd", 0) or 0))

            price         = float(pair.get("priceUsd", 0) or 0)
            liquidity     = float(pair.get("liquidity", {}).get("usd", 0) or 0)
            price_change  = pair.get("priceChange", {})

            return {
                "price"       : price,
                "liquidity"   : liquidity,
                "volume_m5"   : float(pair.get("volume", {}).get("m5",  0) or 0),
                "volume_h1"   : float(pair.get("volume", {}).get("h1",  0) or 0),
                "volume_h6"   : float(pair.get("volume", {}).get("h6",  0) or 0),
                "volume_h24"  : float(pair.get("volume", {}).get("h24", 0) or 0),
                "change_m5"   : float(price_change.get("m5",  0) or 0),
                "change_h1"   : float(price_change.get("h1",  0) or 0),
                "change_h6"   : float(price_change.get("h6",  0) or 0),
                "change_h24"  : float(price_change.get("h24", 0) or 0),
                "txns_m5_buy" : pair.get("txns", {}).get("m5",  {}).get("buys",  0),
                "txns_m5_sell": pair.get("txns", {}).get("m5",  {}).get("sells", 0),
                "txns_h1_buy" : pair.get("txns", {}).get("h1",  {}).get("buys",  0),
                "txns_h1_sell": pair.get("txns", {}).get("h1",  {}).get("sells", 0),
                "pair_age_h"  : self._pair_age_hours(pair),
                "fdv"         : float(pair.get("fdv", 0) or 0),
                "market_cap"  : float(pair.get("marketCap", 0) or 0),
            }
        except Exception as e:
            logger.error(f"[AI] Gagal ambil market data: {e}")
            return None

    def _pair_age_hours(self, pair: dict) -> float:
        created_at = pair.get("pairCreatedAt")
        if not created_at:
            return 999.0
        return (time.time() - created_at / 1000) / 3600

    def _build_prompt(self, symbol: str, data: dict) -> str:
        buy_sell_ratio = (
            data["txns_m5_buy"] / max(data["txns_m5_sell"], 1)
        )
        volume_acceleration = (
            data["volume_m5"] * 12 / max(data["volume_h1"], 1)
        )  # >1 = volume sedang naik

        return (
            f"Kamu adalah analis kripto. Analisis token Solana berikut:\n"
            f"Token   : {symbol}\n"
            f"Harga   : ${data['price']:.10f}\n"
            f"Likuiditas: ${data['liquidity']:,.0f}\n"
            f"Volume 5m / 1h / 6h / 24h: "
            f"${data['volume_m5']:,.0f} / ${data['volume_h1']:,.0f} / "
            f"${data['volume_h6']:,.0f} / ${data['volume_h24']:,.0f}\n"
            f"Perubahan harga 5m/1h/6h/24h: "
            f"{data['change_m5']:+.2f}% / {data['change_h1']:+.2f}% / "
            f"{data['change_h6']:+.2f}% / {data['change_h24']:+.2f}%\n"
            f"Transaksi 5m (beli/jual): {data['txns_m5_buy']}/{data['txns_m5_sell']} "
            f"(rasio: {buy_sell_ratio:.2f})\n"
            f"Akselerasi volume (5m vs 1h): {volume_acceleration:.2f}x\n"
            f"Usia pair: {data['pair_age_h']:.1f} jam\n"
            f"FDV: ${data['fdv']:,.0f} | Market Cap: ${data['market_cap']:,.0f}\n\n"
            f"Pertimbangkan:\n"
            f"  - Apakah tren harga menunjukkan momentum naik?\n"
            f"  - Apakah volume dan buy pressure mendukung kenaikan?\n"
            f"  - Apakah risiko rug pull rendah (usia, likuiditas cukup)?\n\n"
            f"Prediksi apakah harga akan naik >= {PROFIT_TARGET_PCT}% dalam 30 menit.\n"
            f"Balas HANYA dengan JSON (tanpa teks lain):\n"
            f'{{\"action\": \"BUY\" atau \"SKIP\", '
            f'\"prediction_confidence\": 0.00-1.00, '
            f'\"reason\": \"singkat\", '
            f'\"target_price_usd\": 0.0000000000}}'
        )

    def predict(self, symbol: str, token_address: str) -> dict:
        data = self.get_market_data(token_address)
        if not data:
            return {"action": "SKIP", "confidence": 0.0, "reason": "Gagal ambil data", "target_price": 0.0}

        # Filter dini sebelum tanya AI (hemat waktu & token)
        if data["pair_age_h"] < 1.0:
            return {"action": "SKIP", "confidence": 0.0, "reason": "Token terlalu baru (< 1 jam)", "target_price": 0.0}
        if data["liquidity"] < MIN_LIQUIDITY:
            return {"action": "SKIP", "confidence": 0.0, "reason": "Likuiditas terlalu rendah", "target_price": 0.0}

        prompt = self._build_prompt(symbol, data)

        for attempt in range(1, AI_RETRY_COUNT + 1):
            try:
                # Payload disesuaikan dengan ChatRequest di umbra_api_new.py
                payload = {
                    "prompt": prompt,
                    "agent_name": "Umbra-Analyst",
                    "reset_context": True  # Memastikan setiap prediksi fresh
                }
                
                r = requests.post(self.ollama_url, json=payload, timeout=AI_TIMEOUT_SEC)
                r.raise_for_status()
                
                # Mengambil data dari response structure: {"choices": [{"message": {"content": "..."}}]}
                full_res = r.json()
                res_text = full_res.get("choices", [{}])[0].get("message", {}).get("content", "")

                # Regex untuk mencari JSON di dalam teks balasan Gemini
                json_match = re.search(r'\{[^{}]+\}', res_text, re.DOTALL)
                if not json_match:
                    raise ValueError("JSON tidak ditemukan dalam respons AI")

                decision = json.loads(json_match.group(0))
                action     = decision.get("action", "SKIP").upper()
                confidence = float(decision.get("prediction_confidence", 0.0))
                reason     = decision.get("reason", "N/A")
                target     = float(decision.get("target_price_usd", 0.0))

                logger.debug(f"[AI] {symbol} → {action} | conf={confidence:.2f} | {reason}")
                return {"action": action, "confidence": confidence, "reason": reason, "target_price": target}

            except Exception as e:
                logger.warning(f"[AI] Attempt {attempt}/{AI_RETRY_COUNT} gagal: {e}")
                time.sleep(2)

        return {"action": "SKIP", "confidence": 0.0, "reason": "AI gagal setelah retry", "target_price": 0.0}


# ─────────────────────────────────────────────
#  MAIN BOT
# ─────────────────────────────────────────────
class UmbraHunterV8:
    def __init__(self):
        if not PRIVATE_KEY_STRING:
            logger.fatal("PRIVATE_KEY_STRING kosong! Isi di bagian konfigurasi.")
            sys.exit(1)

        try:
            self.wallet = Keypair.from_bytes(base58.b58decode(PRIVATE_KEY_STRING))
            logger.info(f"[WALLET] {str(self.wallet.pubkey())[:8]}...{str(self.wallet.pubkey())[-6:]}")
        except Exception as e:
            logger.fatal(f"Private key tidak valid: {e}")
            sys.exit(1)

        self.solana_client    = Client(RPC_URL)
        self.prediction_engine = PredictionEngine(MODEL_NAME, OLLAMA_URL)
        self.stats            = DailyStats()

        # State posisi aktif
        self._reset_position()

    def _reset_position(self):
        self.current_token_address        = None
        self.entry_price                  = 0.0
        self.token_symbol                 = ""
        self.entry_time                   = None
        self.peak_price                   = 0.0
        self.trailing_stop_active         = False
        self.prediction_confidence_at_buy = 0.0
        self.target_price_from_ai         = 0.0

    # ── UTILITAS ──────────────────────────────────────────────────────────

    def get_sol_balance(self) -> float:
        try:
            resp = self.solana_client.get_balance(self.wallet.pubkey())
            return resp.value / 1e9
        except Exception as e:
            logger.error(f"[WALLET] Gagal cek saldo: {e}")
            return 0.0

    def _sign_and_send(self, swap_transaction_b64: str) -> Optional[str]:
        """
        [BUG FIX V9] Jupiter mengembalikan swapTransaction dalam BASE64, bukan base58.
        V8 salah decode (base58) → seharusnya base64.
        """
        try:
            raw_bytes = base64.b64decode(swap_transaction_b64)  # FIX: base64, bukan base58
            txn       = VersionedTransaction.from_bytes(raw_bytes)

            # Cara benar: signing menggunakan to_bytes_versioned
            msg_bytes  = to_bytes_versioned(txn.message)
            signature  = self.wallet.sign_message(msg_bytes)
            signed_txn = VersionedTransaction.populate(txn.message, [signature])

            result = self.solana_client.send_raw_transaction(
                bytes(signed_txn),
                opts=TxOpts(skip_preflight=False, preflight_commitment="confirmed"),
            )
            return str(result.value)
        except Exception as e:
            logger.error(f"[TX] Sign/Send gagal: {e}")
            return None

    def _send_and_confirm(self, signed_txn: VersionedTransaction, label: str = "TX") -> Optional[str]:
        """
        [V17] Send TX dan tunggu konfirmasi on-chain.
        Kalau TX tidak ditemukan di blockchain dalam 30 detik → return None.
        """
        try:
            result = self.solana_client.send_raw_transaction(
                bytes(signed_txn),
                opts=TxOpts(skip_preflight=False, preflight_commitment="processed"),
            )
            txid = str(result.value)
            logger.debug(f"[{label}] TX sent: {txid[:20]}... | menunggu konfirmasi...")

            # Tunggu konfirmasi max 30 detik
            from solana.rpc.commitment import Confirmed
            for attempt in range(6):
                time.sleep(5)
                try:
                    status = self.solana_client.get_transaction(
                        result.value,
                        max_supported_transaction_version=0,
                    )
                    if status.value is not None:
                        err = status.value.transaction.meta.err
                        if err:
                            logger.error(f"[{label}] TX on-chain GAGAL: {err}")
                            return None
                        logger.info(f"[{label}] TX CONFIRMED ✓")
                        return txid
                except Exception:
                    pass
                logger.debug(f"[{label}] Belum confirmed, coba lagi ({attempt+1}/6)...")

            logger.warning(f"[{label}] TX timeout — tidak terkonfirmasi dalam 30 detik")
            return None

        except Exception as e:
            logger.error(f"[{label}] Send gagal: {type(e).__name__}: {e}")
            return None

    @staticmethod
    @staticmethod
    def _is_pumpfun_token(mint: str) -> bool:
        """Token pump.fun selalu diakhiri 'pump'."""
        return mint.endswith("pump")

    def _buy_via_pumpportal(self, output_mint: str, amount_sol: float) -> Optional[str]:
        """
        [V17] Buy via PumpPortal + konfirmasi on-chain.
        """
        for pool in ["pump", "pump-amm"]:
            try:
                payload = {
                    "action"          : "buy",
                    "mint"            : output_mint,
                    "amount"          : amount_sol,
                    "denominatedInSol": "true",
                    "slippage"        : 10,
                    "priorityFee"     : 0.001,
                    "pool"            : pool,
                    "publicKey"       : str(self.wallet.pubkey()),
                }
                logger.debug(f"[PUMP] POST buy pool='{pool}' mint={output_mint}")
                r = requests.post(
                    "https://pumpportal.fun/api/trade-local",
                    json=payload,
                    timeout=15,
                )
                logger.debug(f"[PUMP] Buy HTTP {r.status_code} | len={len(r.content)} bytes")

                if r.status_code == 400:
                    logger.warning(f"[PUMP] 400 buy: {r.text[:200]}")
                    continue

                r.raise_for_status()

                tx_bytes   = r.content
                txn        = VersionedTransaction.from_bytes(tx_bytes)
                msg_bytes  = to_bytes_versioned(txn.message)
                signature  = self.wallet.sign_message(msg_bytes)
                signed_txn = VersionedTransaction.populate(txn.message, [signature])

                txid = self._send_and_confirm(signed_txn, label="BUY")
                if txid:
                    logger.info(f"[PUMP] Buy CONFIRMED pool='{pool}' | TX: {txid}")
                    return txid
                continue

            except Exception as e:
                logger.error(f"[PUMP] Buy gagal pool='{pool}': {type(e).__name__}: {e}")
                continue

        logger.error("[PUMP] Semua pool gagal untuk buy")
        return None

    def _sell_via_pumpportal(self, token_mint: str, amount_tokens: int) -> Optional[str]:
        """
        [V20 FIX] Jupiter-first sell untuk Token-2022.
        PumpPortal selalu build TX dengan program yang salah untuk Token-2022.
        Jupiter build TX yang benar berdasarkan on-chain state.
        """
        # === STRATEGI 1: Jupiter (paling reliable untuk Token-2022) ===
        logger.info(f"[SELL] Mencoba Jupiter sell...")
        quote = self._get_jupiter_quote(token_mint, SOL_MINT, amount_tokens)
        if quote:
            swap_tx = self._get_jupiter_swap_tx(quote)
            if swap_tx:
                try:
                    raw_bytes  = base64.b64decode(swap_tx)
                    txn        = VersionedTransaction.from_bytes(raw_bytes)
                    msg_bytes  = to_bytes_versioned(txn.message)
                    signature  = self.wallet.sign_message(msg_bytes)
                    signed_txn = VersionedTransaction.populate(txn.message, [signature])
                    txid = self._send_and_confirm(signed_txn, label="SELL-JUP")
                    if txid:
                        logger.info(f"[SELL] Jupiter CONFIRMED | TX: {txid}")
                        return txid
                except Exception as e:
                    logger.warning(f"[SELL] Jupiter error: {e}")

        # === STRATEGI 2: PumpPortal pump pool (token belum migrate) ===
        # === STRATEGI 3: PumpPortal pump-amm (token sudah migrate) ===
        logger.warning(f"[SELL] Jupiter gagal, coba PumpPortal...")
        # Cari bagian ini di fungsi _sell_via_pumpportal:
        for pool in ["pump", "pump-amm"]:
            try:
                payload = {
            "action"          : "sell",
            "mint"            : token_mint,
            "amount"          : "100%",  # <--- GANTI DI SINI (tambahkan tanda kutip)
            "denominatedInSol": "false",
            "slippage"        : 25,
            "priorityFee"     : 0.002,
            "pool"            : pool,
            "publicKey"       : str(self.wallet.pubkey()),
             }
                logger.debug(f"[PUMP] POST sell pool='{pool}' amount={amount_tokens}")
                r = requests.post(
                    "https://pumpportal.fun/api/trade-local",
                    json=payload, timeout=15,
                )
                logger.debug(f"[PUMP] Sell HTTP {r.status_code} | len={len(r.content)} bytes")

                if r.status_code != 200:
                    logger.warning(f"[PUMP] {r.status_code}: {r.text[:100]}")
                    continue

                tx_bytes   = r.content
                txn        = VersionedTransaction.from_bytes(tx_bytes)
                msg_bytes  = to_bytes_versioned(txn.message)
                signature  = self.wallet.sign_message(msg_bytes)
                signed_txn = VersionedTransaction.populate(txn.message, [signature])
                txid = self._send_and_confirm(signed_txn, label=f"SELL-{pool.upper()}")
                if txid:
                    logger.info(f"[PUMP] Sell CONFIRMED pool='{pool}' | TX: {txid}")
                    return txid

            except Exception as e:
                logger.error(f"[PUMP] Sell error pool='{pool}': {e}")
                continue

        logger.error("[SELL] Semua metode gagal")
        return None

    def _get_jupiter_quote(self, input_mint: str, output_mint: str, amount: int) -> Optional[dict]:
        """
        [V10] Primary: lite-api.jup.ag → Fallback: quote-api.jup.ag
        Untuk token pump.fun gunakan _buy_via_pumpportal() langsung.
        """
        endpoints = [
            "https://lite-api.jup.ag/v6/quote",
            "https://quote-api.jup.ag/v6/quote",
        ]
        params = (
            f"?inputMint={input_mint}&outputMint={output_mint}"
            f"&amount={amount}&slippageBps=300"
        )
        for base_url in endpoints:
            url = base_url + params
            try:
                r = requests.get(url, headers=HEADERS_BROWSER, timeout=12)
                if r.status_code in (404, 429, 530):
                    logger.warning(f"[JUP] {base_url} → HTTP {r.status_code}, skip...")
                    continue
                r.raise_for_status()
                quote = r.json()
                if "error" in quote:
                    logger.warning(f"[JUP] Quote error: {quote['error']}")
                    continue
                logger.debug(f"[JUP] Quote OK dari {base_url}")
                return quote
            except Exception as e:
                logger.warning(f"[JUP] Gagal dari {base_url}: {e}")
                continue

        logger.error("[JUP] Semua endpoint Jupiter gagal")
        return None

    def _get_jupiter_swap_tx(self, quote: dict) -> Optional[str]:
        """
        [V9 FIX] Primary: lite-api, fallback: quote-api
                 prioritizationFeeLamports dinaikkan agar tx tidak stuck.
        """
        endpoints = [
            "https://lite-api.jup.ag/v6/swap",
            "https://quote-api.jup.ag/v6/swap",
        ]
        payload = {
            "quoteResponse"             : quote,
            "userPublicKey"             : str(self.wallet.pubkey()),
            "wrapAndUnwrapSol"          : True,
            "dynamicComputeUnitLimit"   : True,
            "prioritizationFeeLamports" : 1000,  # hemat fee untuk token non-pump
        }
        for url in endpoints:
            try:
                r = requests.post(url, json=payload, headers=HEADERS_BROWSER, timeout=12)
                if r.status_code in (429, 530):
                    logger.warning(f"[JUP] {url} → HTTP {r.status_code}, coba endpoint berikutnya...")
                    continue
                r.raise_for_status()
                res = r.json()
                if "error" in res:
                    logger.warning(f"[JUP] Swap error dari {url}: {res['error']}")
                    continue
                swap_tx = res.get("swapTransaction")
                if swap_tx:
                    logger.debug(f"[JUP] Swap TX OK dari {url}")
                    return swap_tx
            except Exception as e:
                logger.warning(f"[JUP] Gagal swap dari {url}: {e}")
                continue

        logger.error("[JUP] Semua endpoint swap gagal")
        return None

    # ── SCAN PASAR ────────────────────────────────────────────────────────

    def scan_market(self):
        logger.info(f"[SCAN] Memindai pasar... ({datetime.now().strftime('%H:%M:%S')})")
        try:
            # [BUG FIX] Endpoint yang benar untuk boosted/trending tokens
            r = requests.get(
                "https://api.dexscreener.com/token-boosts/top/v1",
                headers=HEADERS_BROWSER,
                timeout=10,
            )
            r.raise_for_status()
            tokens_raw = r.json()

            if not isinstance(tokens_raw, list):
                tokens_raw = tokens_raw.get("data", [])

            candidates = []
            for item in tokens_raw[:30]:
                addr = item.get("tokenAddress")
                if not addr:
                    continue

                # Ambil detail pair
                try:
                    pair_res = requests.get(
                        f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                        headers=HEADERS_BROWSER,
                        timeout=6,
                    ).json()
                    pairs = pair_res.get("pairs")
                    if not pairs:
                        continue

                    pair = max(pairs, key=lambda p: float(p.get("liquidity", {}).get("usd", 0) or 0))
                    chain = pair.get("chainId", "")
                    if chain != "solana":
                        continue

                    liq     = float(pair.get("liquidity", {}).get("usd", 0) or 0)
                    vol_24h = float(pair.get("volume", {}).get("h24", 0) or 0)
                    price   = float(pair.get("priceUsd", 0) or 0)
                    sym     = pair.get("baseToken", {}).get("symbol", "UNKNOWN")

                    if liq >= MIN_LIQUIDITY and vol_24h >= MIN_VOLUME_24H and price > 0:
                        candidates.append({
                            "address"   : addr,
                            "price"     : price,
                            "symbol"    : sym,
                            "liquidity" : liq,
                            "volume_24h": vol_24h,
                        })
                except Exception:
                    continue

            # Sort by volume, ambil top 8
            candidates.sort(key=lambda x: x["volume_24h"], reverse=True)
            logger.info(f"[SCAN] {len(candidates)} kandidat ditemukan, menjalankan AI...")

            for token in candidates[:8]:
                pred = self.prediction_engine.predict(token["symbol"], token["address"])
                action = pred["action"]
                conf   = pred["confidence"]
                reason = pred["reason"]

                logger.info(
                    f"[AI] {token['symbol']:12s} → {action} | "
                    f"conf={conf:.2f} | {reason}"
                )

                if action == "BUY" and conf >= PREDICTION_CONFIDENCE_THRESHOLD:
                    return (
                        token["address"],
                        token["price"],
                        token["symbol"],
                        conf,
                        pred["target_price"],
                    )

        except Exception as e:
            logger.error(f"[SCAN] Error: {e}")

        return None, 0, None, 0, 0

    # ── EKSEKUSI BELI ─────────────────────────────────────────────────────

    def execute_buy(self, output_mint: str) -> bool:
        sol_balance = self.get_sol_balance()
        required    = BUY_AMOUNT_SOL + MIN_SOL_BALANCE

        if sol_balance < required:
            logger.warning(f"[BUY] Saldo tidak cukup: {sol_balance:.4f} SOL (butuh {required:.4f})")
            return False

        logger.info(f"[BUY] Membeli {BUY_AMOUNT_SOL} SOL → {output_mint}")
        amount_lamports = int(BUY_AMOUNT_SOL * 1e9)

        # [V10] Token pump.fun → langsung ke PumpPortal, skip Jupiter
        if self._is_pumpfun_token(output_mint):
            logger.info(f"[BUY] Terdeteksi token pump.fun → pakai PumpPortal")
            txid = self._buy_via_pumpportal(output_mint, BUY_AMOUNT_SOL)
            if txid:
                logger.info(f"[BUY ✓] TX: https://solscan.io/tx/{txid}")
                return True
            return False

        # Token biasa → Jupiter
        quote = self._get_jupiter_quote(SOL_MINT, output_mint, amount_lamports)
        if not quote:
            return False

        swap_tx = self._get_jupiter_swap_tx(quote)
        if not swap_tx:
            return False

        txid = self._sign_and_send(swap_tx)
        if txid:
            logger.info(f"[BUY ✓] TX: https://solscan.io/tx/{txid}")
            return True

        return False

    # ── EKSEKUSI JUAL ─────────────────────────────────────────────────────

    def execute_sell(self, reason: str = "") -> bool:
        logger.info(f"[SELL] Menjual {self.token_symbol} | Alasan: {reason}")
        try:
            amount = 0
            found_program = None

            # Cek Token-2022 DULU karena pump-amm selalu pakai Token-2022
            for program_id in [
                "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb",   # Token-2022 (prioritas)
                "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",   # SPL Token
            ]:
                payload = {
                    "jsonrpc": "2.0",
                    "id"     : 1,
                    "method" : "getTokenAccountsByOwner",
                    "params" : [
                        str(self.wallet.pubkey()),
                        {"mint": self.current_token_address},
                        {"encoding": "jsonParsed", "programId": program_id},
                    ],
                }
                res      = requests.post(RPC_URL, json=payload, timeout=10).json()
                accounts = res.get("result", {}).get("value", [])
                if accounts:
                    raw_amount = int(
                        accounts[0]["account"]["data"]["parsed"]["info"]["tokenAmount"]["amount"]
                    )
                    if raw_amount > 0:
                        amount        = raw_amount
                        found_program = program_id
                        logger.debug(f"[SELL] Token account ditemukan via {program_id[:8]}... | amount={amount}")
                        break

            if amount == 0:
                logger.warning("[SELL] Saldo token 0 di kedua program")
                return False

            # Token pump.fun → PumpPortal, token biasa → Jupiter
            if self._is_pumpfun_token(self.current_token_address):
                logger.info(f"[SELL] pump.fun token via PumpPortal | program={found_program[:8]}...")
                txid = self._sell_via_pumpportal(self.current_token_address, amount)
            else:
                quote = self._get_jupiter_quote(self.current_token_address, SOL_MINT, amount)
                if not quote:
                    return False
                swap_tx = self._get_jupiter_swap_tx(quote)
                if not swap_tx:
                    return False
                txid = self._sign_and_send(swap_tx)

            if txid:
                curr_price = self._get_current_price(self.current_token_address)
                if curr_price and self.entry_price:
                    profit_pct = (curr_price - self.entry_price) / self.entry_price * 100
                    pnl_sol    = BUY_AMOUNT_SOL * (profit_pct / 100)
                    self.stats.record_trade(pnl_sol)
                    emoji = "✅" if pnl_sol >= 0 else "❌"
                    logger.info(
                        f"[SELL {emoji}] TX: https://solscan.io/tx/{txid} | "
                        f"P&L: {profit_pct:+.2f}% (~{pnl_sol:+.4f} SOL)"
                    )
                self._reset_position()
                return True

        except Exception as e:
            logger.error(f"[SELL] Error: {e}")

        return False

    def _get_current_price(self, token_address: str) -> Optional[float]:
        try:
            r = requests.get(
                f"https://api.dexscreener.com/latest/dex/tokens/{token_address}",
                headers=HEADERS_BROWSER,
                timeout=6,
            )
            pairs = r.json().get("pairs")
            if pairs:
                return float(pairs[0].get("priceUsd", 0) or 0)
        except Exception:
            pass
        return None

    # ── LOOP MONITORING POSISI ────────────────────────────────────────────

    def monitor_position(self):
        curr_price = self._get_current_price(self.current_token_address)
        if not curr_price:
            logger.warning("[MON] Gagal ambil harga, akan coba jual...")
            self.execute_sell("Gagal ambil harga")
            return

        profit_pct = (curr_price - self.entry_price) / self.entry_price * 100
        hold_min   = (time.time() - self.entry_time) / 60

        # Update peak untuk trailing stop
        if curr_price > self.peak_price:
            self.peak_price = curr_price

        # Aktifkan trailing stop
        if profit_pct >= TRAILING_STOP_ACTIVATION and not self.trailing_stop_active:
            self.trailing_stop_active = True
            logger.info(f"[MON] Trailing stop aktif @ {curr_price:.8f}")

        drawdown_from_peak = (curr_price - self.peak_price) / self.peak_price * 100

        logger.info(
            f"[MON] {self.token_symbol} | "
            f"harga=${curr_price:.8f} | P&L={profit_pct:+.2f}% | "
            f"hold={hold_min:.1f}m | peak={self.peak_price:.8f}"
        )

        # Kondisi jual
        sell_reason = None

        if profit_pct >= PROFIT_TARGET_PCT:
            sell_reason = f"Profit target tercapai ({profit_pct:+.2f}%)"
        elif profit_pct <= STOP_LOSS_PCT:
            sell_reason = f"Stop loss ({profit_pct:+.2f}%)"
        elif self.trailing_stop_active and drawdown_from_peak <= -TRAILING_STOP_PCT:
            sell_reason = f"Trailing stop ({drawdown_from_peak:.2f}% dari puncak)"
        elif hold_min >= MAX_HOLD_TIME_MIN:
            sell_reason = f"Waktu hold max ({hold_min:.1f} menit)"
        elif (
            self.target_price_from_ai > 0
            and curr_price >= self.target_price_from_ai * 0.995
            and profit_pct > 0
        ):
            sell_reason = f"Target AI tercapai (${curr_price:.8f})"

        if sell_reason:
            self.execute_sell(sell_reason)

    # ── MAIN LOOP ─────────────────────────────────────────────────────────

    def run(self):
        logger.info("=" * 60)
        logger.info("  UMBRA HUNTER V20 — HELIUS EDITION")
        logger.info(f"  Log: {log_filename}")
        logger.info(f"  Wallet: {str(self.wallet.pubkey())}")
        logger.info(f"  Buy per trade: {BUY_AMOUNT_SOL} SOL")
        logger.info(f"  Target: +{PROFIT_TARGET_PCT}% | Stop: {STOP_LOSS_PCT}%")
        logger.info(f"  Daily loss limit: {MAX_DAILY_LOSS_SOL} SOL")
        logger.info("=" * 60)

        while True:
            try:
                self.stats.check_date_rollover()
                sol_bal = self.get_sol_balance()
                logger.debug(f"[WALLET] Saldo: {sol_bal:.4f} SOL")

                if not self.current_token_address:
                    # Cek apakah aman untuk trade
                    safe, reason = self.stats.is_safe_to_trade()
                    if not safe:
                        logger.info(f"[RISK] Trading dihentikan sementara: {reason}")
                        time.sleep(60)
                        continue

                    addr, price, sym, conf, target_p = self.scan_market()

                    if addr:
                        if self.execute_buy(addr):
                            self.current_token_address        = addr
                            self.entry_price                  = price
                            self.peak_price                   = price
                            self.token_symbol                 = sym
                            self.entry_time                   = time.time()
                            self.trailing_stop_active         = False
                            self.prediction_confidence_at_buy = conf
                            self.target_price_from_ai         = target_p
                            logger.info(f"[POS] Posisi dibuka: {sym} @ ${price:.8f}")
                        else:
                            logger.warning("[BUY] Transaksi gagal, scan ulang...")
                    else:
                        logger.info("[SCAN] Tidak ada sinyal BUY, menunggu...")

                    time.sleep(SCAN_INTERVAL_SEC)

                else:
                    self.monitor_position()
                    time.sleep(MONITOR_INTERVAL_SEC)

            except KeyboardInterrupt:
                logger.info("[EXIT] Bot dihentikan manual.")
                if self.current_token_address:
                    logger.info("[EXIT] Menutup posisi terbuka...")
                    self.execute_sell("Manual exit")
                break
            except Exception as e:
                logger.critical(f"[CRASH] Error utama: {e}", exc_info=True)
                time.sleep(30)


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    bot = UmbraHunterV8()
    bot.run()