"""
╔══════════════════════════════════════════════════════════════════╗
║         UMBRA HUNTER V9 — SELF-LEARNING EDITION                  ║
║         Bot yang semakin pintar dari setiap trade                ║
╚══════════════════════════════════════════════════════════════════╝

PERUBAHAN DARI V8:
  [MEMORY] SQLite trade memory — bot ingat semua trade selamanya
  [MEMORY] Deteksi otomatis pola rugpull & dump dari histori
  [MEMORY] Konteks historis disisipkan ke prompt AI setiap scan
  [MEMORY] Token berbahaya di-blacklist otomatis
  [AI]     AI kini "tahu" kondisi apa yang biasanya bikin rugi
  [AI]     Semakin banyak trade = semakin akurat prediksi
"""

import os
import json
import requests
import time
import base58
import sys
import socket
import re
import logging
from datetime import datetime, timedelta
from typing import Optional, Tuple
from pathlib import Path

import urllib3
from solders.keypair import Keypair
from solders.transaction import VersionedTransaction
from solders.message import to_bytes_versioned
from solana.rpc.api import Client
from solana.rpc.types import TxOpts

# Import modul memory yang baru
from trade_memory import TradeMemory

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# ─────────────────────────────────────────────
#  KONFIGURASI
# ─────────────────────────────────────────────
PRIVATE_KEY_STRING = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"
RPC_URL            = "https://api.mainnet-beta.solana.com"
MODEL_NAME         = "Trading_AI:latest"
OLLAMA_URL         = "http://localhost:11434/api/generate"
SOL_MINT           = "So11111111111111111111111111111111111111112"

MIN_LIQUIDITY             = 10_000
MIN_VOLUME_24H            = 25_000
BUY_AMOUNT_SOL            = 0.05
MIN_SOL_BALANCE           = 0.02
PROFIT_TARGET_PCT         = 4.0
STOP_LOSS_PCT             = -5.0
TRAILING_STOP_ACTIVATION  = 2.0
TRAILING_STOP_PCT         = 1.5
PREDICTION_CONFIDENCE_THRESHOLD = 0.78
AI_RETRY_COUNT            = 2
AI_TIMEOUT_SEC            = 30
MAX_DAILY_LOSS_SOL        = 0.2
MAX_TRADES_PER_DAY        = 15
CONSECUTIVE_LOSS_LIMIT    = 3
COOLDOWN_AFTER_LOSS_MIN   = 30
SCAN_INTERVAL_SEC         = 12
MONITOR_INTERVAL_SEC      = 5
MAX_HOLD_TIME_MIN         = 20

# ─────────────────────────────────────────────
#  LOGGING
# ─────────────────────────────────────────────
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
log_filename = LOG_DIR / f"umbra_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

formatter = logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%H:%M:%S')
file_handler    = logging.FileHandler(log_filename, encoding='utf-8')
console_handler = logging.StreamHandler()
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

logger = logging.getLogger("UmbraV9")
logger.setLevel(logging.DEBUG)
logger.addHandler(file_handler)
logger.addHandler(console_handler)

HEADERS_BROWSER = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Origin": "https://jup.ag",
    "Referer": "https://jup.ag/",
}


# ─────────────────────────────────────────────
#  DNS BYPASS
# ─────────────────────────────────────────────
def resolve_jup_ip() -> str:
    try:
        r = requests.get("https://dns.google/resolve?name=quote-api.jup.ag&type=A", timeout=5)
        data = r.json()
        if "Answer" in data:
            return data["Answer"][0]["data"]
    except Exception:
        pass
    return "172.67.163.220"

DNS_MAP = {"quote-api.jup.ag": resolve_jup_ip()}
_orig = socket.getaddrinfo

def patched_dns(*args, **kwargs):
    if args[0] in DNS_MAP:
        return _orig(DNS_MAP[args[0]], *args[1:], **kwargs)
    return _orig(*args, **kwargs)

socket.getaddrinfo = patched_dns


# ─────────────────────────────────────────────
#  DAILY STATS
# ─────────────────────────────────────────────
class DailyStats:
    def __init__(self):
        self.reset()

    def reset(self):
        self.date             = datetime.now().date()
        self.total_trades     = 0
        self.winning_trades   = 0
        self.losing_trades    = 0
        self.total_pnl_sol    = 0.0
        self.consecutive_loss = 0
        self.cooldown_until   = None

    def check_date_rollover(self):
        if datetime.now().date() != self.date:
            logger.info(f"[DAILY] Trades:{self.total_trades} | W:{self.winning_trades} L:{self.losing_trades} | P&L:{self.total_pnl_sol:+.4f} SOL")
            self.reset()

    def record_trade(self, pnl_sol: float):
        self.total_trades  += 1
        self.total_pnl_sol += pnl_sol
        if pnl_sol >= 0:
            self.winning_trades    += 1
            self.consecutive_loss   = 0
        else:
            self.losing_trades    += 1
            self.consecutive_loss += 1
            if self.consecutive_loss >= CONSECUTIVE_LOSS_LIMIT:
                self.cooldown_until = datetime.now() + timedelta(minutes=COOLDOWN_AFTER_LOSS_MIN)
                logger.warning(f"[RISK] {self.consecutive_loss} loss berturut! Cooldown s/d {self.cooldown_until.strftime('%H:%M')}")

    def is_safe_to_trade(self) -> Tuple[bool, str]:
        self.check_date_rollover()
        if self.cooldown_until and datetime.now() < self.cooldown_until:
            sisa = int((self.cooldown_until - datetime.now()).seconds / 60)
            return False, f"Cooldown {sisa} menit lagi"
        if self.total_pnl_sol <= -MAX_DAILY_LOSS_SOL:
            return False, f"Daily loss limit ({self.total_pnl_sol:.4f} SOL)"
        if self.total_trades >= MAX_TRADES_PER_DAY:
            return False, f"Max trade/hari tercapai ({self.total_trades})"
        return True, "OK"


# ─────────────────────────────────────────────
#  AI PREDICTION ENGINE (dengan memory)
# ─────────────────────────────────────────────
class PredictionEngine:
    def __init__(self, model_name: str, ollama_url: str, memory: TradeMemory):
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.memory     = memory  # <-- koneksi ke memory
        logger.info(f"[AI] Engine siap | Model: {model_name}")

    def get_market_data(self, token_address: str) -> Optional[dict]:
        try:
            r = requests.get(
                f"https://api.dexscreener.com/latest/dex/tokens/{token_address}",
                headers=HEADERS_BROWSER, timeout=10
            )
            r.raise_for_status()
            pairs = r.json().get("pairs")
            if not pairs:
                return None

            pair = max(pairs, key=lambda p: float(p.get("liquidity", {}).get("usd", 0) or 0))
            price_change = pair.get("priceChange", {})

            price     = float(pair.get("priceUsd", 0) or 0)
            liquidity = float(pair.get("liquidity", {}).get("usd", 0) or 0)
            vol_m5    = float(pair.get("volume", {}).get("m5", 0) or 0)
            vol_h1    = float(pair.get("volume", {}).get("h1", 0) or 0)
            m5        = float(price_change.get("m5", 0) or 0)
            h1        = float(price_change.get("h1", 0) or 0)

            buy_m5  = pair.get("txns", {}).get("m5", {}).get("buys", 0)
            sell_m5 = pair.get("txns", {}).get("m5", {}).get("sells", 1)

            created_at = pair.get("pairCreatedAt")
            pair_age_h = (time.time() - created_at / 1000) / 3600 if created_at else 999.0

            return {
                "price"           : price,
                "liquidity"       : liquidity,
                "volume_m5"       : vol_m5,
                "volume_h1"       : vol_h1,
                "volume_h6"       : float(pair.get("volume", {}).get("h6", 0) or 0),
                "volume_24h"      : float(pair.get("volume", {}).get("h24", 0) or 0),
                "change_m5"       : m5,
                "change_h1"       : h1,
                "change_h6"       : float(price_change.get("h6", 0) or 0),
                "change_h24"      : float(price_change.get("h24", 0) or 0),
                "buy_sell_ratio"  : buy_m5 / max(sell_m5, 1),
                "vol_acceleration": (vol_m5 * 12) / max(vol_h1, 1),
                "pair_age_h"      : pair_age_h,
                "fdv"             : float(pair.get("fdv", 0) or 0),
                "market_cap"      : float(pair.get("marketCap", 0) or 0),
                "txns_m5_buy"     : buy_m5,
                "txns_m5_sell"    : sell_m5,
            }
        except Exception as e:
            logger.error(f"[AI] Gagal ambil market data: {e}")
            return None

    def predict(self, symbol: str, token_address: str) -> dict:
        SKIP = lambda reason: {"action": "SKIP", "confidence": 0.0, "reason": reason, "target_price": 0.0, "market_data": {}}

        # Cek blacklist memory dulu
        is_danger, danger_reason = self.memory.is_dangerous(token_address)
        if is_danger:
            logger.warning(f"[MEM] {symbol} di-BLACKLIST dari memori: {danger_reason}")
            return SKIP(f"Blacklisted: {danger_reason}")

        data = self.get_market_data(token_address)
        if not data:
            return SKIP("Gagal ambil data pasar")

        # Filter dini
        if data["pair_age_h"] < 1.0:
            return SKIP("Token < 1 jam")
        if data["liquidity"] < MIN_LIQUIDITY:
            return SKIP("Likuiditas terlalu rendah")
        if data["change_m5"] <= -8.0:
            return SKIP(f"Harga jatuh tajam 5m ({data['change_m5']:.1f}%)")

        # ✨ Ambil konteks memori untuk AI
        memory_context = self.memory.get_context_for_ai(token_address, data)

        prompt = self._build_prompt(symbol, data, memory_context)

        for attempt in range(1, AI_RETRY_COUNT + 1):
            try:
                payload = {
                    "model"  : self.model_name,
                    "prompt" : prompt,
                    "stream" : False,
                    "options": {"temperature": 0.05},
                }
                r = requests.post(self.ollama_url, json=payload, timeout=AI_TIMEOUT_SEC)
                r.raise_for_status()
                res_text = r.json().get("response", "")

                match = re.search(r'\{[^{}]+\}', res_text, re.DOTALL)
                if not match:
                    raise ValueError("JSON tidak ditemukan")

                d = json.loads(match.group(0))
                return {
                    "action"      : d.get("action", "SKIP").upper(),
                    "confidence"  : float(d.get("prediction_confidence", 0.0)),
                    "reason"      : d.get("reason", "N/A"),
                    "target_price": float(d.get("target_price_usd", 0.0)),
                    "market_data" : data,  # ← disimpan untuk memory nanti
                }
            except Exception as e:
                logger.warning(f"[AI] Attempt {attempt} gagal: {e}")
                time.sleep(2)

        return SKIP("AI gagal setelah retry")

    def _build_prompt(self, symbol: str, data: dict, memory_context: str) -> str:
        return (
            f"{memory_context}\n\n"
            f"Berdasarkan pengalamanmu di atas, analisis token Solana berikut:\n"
            f"Token     : {symbol}\n"
            f"Harga     : ${data['price']:.10f}\n"
            f"Likuiditas: ${data['liquidity']:,.0f}\n"
            f"Volume 5m/1h/6h/24h: "
            f"${data['volume_m5']:,.0f}/${data['volume_h1']:,.0f}/"
            f"${data['volume_h6']:,.0f}/${data['volume_24h']:,.0f}\n"
            f"Perubahan 5m/1h/6h/24h: "
            f"{data['change_m5']:+.2f}%/{data['change_h1']:+.2f}%/"
            f"{data['change_h6']:+.2f}%/{data['change_h24']:+.2f}%\n"
            f"Beli/Jual ratio 5m : {data['buy_sell_ratio']:.2f}\n"
            f"Akselerasi volume  : {data['vol_acceleration']:.2f}x\n"
            f"Usia pair          : {data['pair_age_h']:.1f} jam\n"
            f"FDV/Market Cap     : ${data['fdv']:,.0f} / ${data['market_cap']:,.0f}\n\n"
            f"Prediksi apakah harga naik >= {PROFIT_TARGET_PCT}% dalam 15 menit.\n"
            f"Gunakan pola dari memori untuk menghindari kesalahan masa lalu.\n"
            f"Balas HANYA JSON:\n"
            f'{{\"action\": \"BUY\" atau \"SKIP\", '
            f'\"prediction_confidence\": 0.00-1.00, '
            f'\"reason\": \"singkat\", '
            f'\"target_price_usd\": 0.0}}'
        )


# ─────────────────────────────────────────────
#  MAIN BOT
# ─────────────────────────────────────────────
class UmbraHunterV9:
    def __init__(self):
        if not PRIVATE_KEY_STRING:
            logger.fatal("PRIVATE_KEY_STRING kosong!")
            sys.exit(1)

        try:
            self.wallet = Keypair.from_bytes(base58.b58decode(PRIVATE_KEY_STRING))
            logger.info(f"[WALLET] {str(self.wallet.pubkey())[:8]}...{str(self.wallet.pubkey())[-6:]}")
        except Exception as e:
            logger.fatal(f"Private key tidak valid: {e}")
            sys.exit(1)

        self.solana_client     = Client(RPC_URL)
        self.memory            = TradeMemory()
        self.prediction_engine = PredictionEngine(MODEL_NAME, OLLAMA_URL, self.memory)
        self.stats             = DailyStats()

        # Tampilkan ringkasan memori saat start
        self.memory.print_summary()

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
        self.market_data_at_buy           = {}  # simpan untuk memory
        self.ai_reason_at_buy             = ""

    # ── UTILITAS ──────────────────────────────────────────────────────────

    def get_sol_balance(self) -> float:
        try:
            return self.solana_client.get_balance(self.wallet.pubkey()).value / 1e9
        except:
            return 0.0

    def _sign_and_send(self, swap_tx_b64: str) -> Optional[str]:
        try:
            raw  = base58.b58decode(swap_tx_b64)
            txn  = VersionedTransaction.from_bytes(raw)
            sig  = self.wallet.sign_message(to_bytes_versioned(txn.message))
            stxn = VersionedTransaction.populate(txn.message, [sig])
            result = self.solana_client.send_raw_transaction(
                bytes(stxn),
                opts=TxOpts(skip_preflight=False, preflight_commitment="confirmed")
            )
            return str(result.value)
        except Exception as e:
            logger.error(f"[TX] Gagal sign/send: {e}")
            return None

    def _jupiter_quote(self, in_mint: str, out_mint: str, amount: int) -> Optional[dict]:
        try:
            url = (f"https://quote-api.jup.ag/v6/quote"
                   f"?inputMint={in_mint}&outputMint={out_mint}"
                   f"&amount={amount}&slippageBps=250")
            r = requests.get(url, headers=HEADERS_BROWSER, timeout=12)
            q = r.json()
            return None if "error" in q else q
        except:
            return None

    def _jupiter_swap_tx(self, quote: dict) -> Optional[str]:
        try:
            r = requests.post(
                "https://quote-api.jup.ag/v6/swap",
                json={
                    "quoteResponse"             : quote,
                    "userPublicKey"             : str(self.wallet.pubkey()),
                    "wrapAndUnwrapSol"          : True,
                    "dynamicComputeUnitLimit"   : True,
                    "prioritizationFeeLamports" : 1000,
                },
                headers=HEADERS_BROWSER, timeout=12
            )
            res = r.json()
            return None if "error" in res else res.get("swapTransaction")
        except:
            return None

    def _get_price(self, token_address: str) -> Optional[float]:
        try:
            r = requests.get(
                f"https://api.dexscreener.com/latest/dex/tokens/{token_address}",
                headers=HEADERS_BROWSER, timeout=6
            )
            pairs = r.json().get("pairs")
            if pairs:
                return float(pairs[0].get("priceUsd", 0) or 0)
        except:
            pass
        return None

    # ── SCAN ──────────────────────────────────────────────────────────────

    def scan_market(self):
        logger.info(f"[SCAN] Memindai... {datetime.now().strftime('%H:%M:%S')}")
        try:
            r = requests.get(
                "https://api.dexscreener.com/token-boosts/top/v1",
                headers=HEADERS_BROWSER, timeout=10
            )
            tokens_raw = r.json()
            if not isinstance(tokens_raw, list):
                tokens_raw = tokens_raw.get("data", [])

            candidates = []
            for item in tokens_raw[:30]:
                addr = item.get("tokenAddress")
                if not addr:
                    continue
                try:
                    res = requests.get(
                        f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                        headers=HEADERS_BROWSER, timeout=6
                    ).json()
                    pairs = res.get("pairs")
                    if not pairs:
                        continue
                    pair = max(pairs, key=lambda p: float(p.get("liquidity", {}).get("usd", 0) or 0))
                    if pair.get("chainId") != "solana":
                        continue

                    liq    = float(pair.get("liquidity", {}).get("usd", 0) or 0)
                    vol24h = float(pair.get("volume", {}).get("h24", 0) or 0)
                    price  = float(pair.get("priceUsd", 0) or 0)
                    sym    = pair.get("baseToken", {}).get("symbol", "?")

                    if liq >= MIN_LIQUIDITY and vol24h >= MIN_VOLUME_24H and price > 0:
                        candidates.append({"address": addr, "price": price, "symbol": sym,
                                           "liquidity": liq, "volume_24h": vol24h})
                except:
                    continue

            candidates.sort(key=lambda x: x["volume_24h"], reverse=True)
            logger.info(f"[SCAN] {len(candidates)} kandidat, menjalankan AI + memory check...")

            for token in candidates[:8]:
                pred = self.prediction_engine.predict(token["symbol"], token["address"])

                logger.info(
                    f"[AI] {token['symbol']:12s} → {pred['action']} | "
                    f"conf={pred['confidence']:.2f} | {pred['reason']}"
                )

                if pred["action"] == "BUY" and pred["confidence"] >= PREDICTION_CONFIDENCE_THRESHOLD:
                    return (
                        token["address"], token["price"], token["symbol"],
                        pred["confidence"], pred["target_price"],
                        pred["market_data"], pred["reason"]
                    )

        except Exception as e:
            logger.error(f"[SCAN] Error: {e}")

        return None, 0, None, 0, 0, {}, ""

    # ── BUY ───────────────────────────────────────────────────────────────

    def execute_buy(self, output_mint: str) -> bool:
        bal = self.get_sol_balance()
        if bal < BUY_AMOUNT_SOL + MIN_SOL_BALANCE:
            logger.warning(f"[BUY] Saldo tidak cukup: {bal:.4f} SOL")
            return False

        quote = self._jupiter_quote(SOL_MINT, output_mint, int(BUY_AMOUNT_SOL * 1e9))
        if not quote:
            return False

        tx = self._jupiter_swap_tx(quote)
        if not tx:
            return False

        txid = self._sign_and_send(tx)
        if txid:
            logger.info(f"[BUY ✓] https://solscan.io/tx/{txid}")
            return True
        return False

    # ── SELL (dengan simpan ke memory) ────────────────────────────────────

    def execute_sell(self, exit_reason: str = "") -> bool:
        logger.info(f"[SELL] {self.token_symbol} | {exit_reason}")
        try:
            payload = {
                "jsonrpc": "2.0", "id": 1,
                "method" : "getTokenAccountsByOwner",
                "params" : [str(self.wallet.pubkey()),
                            {"mint": self.current_token_address},
                            {"encoding": "jsonParsed"}]
            }
            res      = requests.post(RPC_URL, json=payload, timeout=10).json()
            accounts = res.get("result", {}).get("value", [])

            if not accounts:
                logger.warning("[SELL] Tidak ada token account")
                return False

            amount = int(accounts[0]["account"]["data"]["parsed"]["info"]["tokenAmount"]["amount"])
            if amount == 0:
                return False

            quote = self._jupiter_quote(self.current_token_address, SOL_MINT, amount)
            if not quote:
                return False

            tx = self._jupiter_swap_tx(quote)
            if not tx:
                return False

            txid = self._sign_and_send(tx)
            if txid:
                exit_price   = self._get_price(self.current_token_address) or self.entry_price
                profit_pct   = (exit_price - self.entry_price) / self.entry_price * 100
                pnl_sol      = BUY_AMOUNT_SOL * (profit_pct / 100)
                hold_minutes = (time.time() - self.entry_time) / 60 if self.entry_time else 0

                emoji = "✅" if pnl_sol >= 0 else "❌"
                logger.info(
                    f"[SELL {emoji}] https://solscan.io/tx/{txid} | "
                    f"P&L: {profit_pct:+.2f}% | {pnl_sol:+.4f} SOL | hold: {hold_minutes:.1f}m"
                )

                # ✨ Simpan ke memory — inilah yang membuat bot belajar
                self.memory.record_trade(
                    token_address  = self.current_token_address,
                    token_symbol   = self.token_symbol,
                    entry_price    = self.entry_price,
                    exit_price     = exit_price,
                    hold_minutes   = hold_minutes,
                    exit_reason    = exit_reason,
                    ai_confidence  = self.prediction_confidence_at_buy,
                    ai_reason      = self.ai_reason_at_buy,
                    market_data    = self.market_data_at_buy,
                    pnl_sol        = pnl_sol,
                )

                self.stats.record_trade(pnl_sol)
                self._reset_position()
                return True

        except Exception as e:
            logger.error(f"[SELL] Error: {e}")
        return False

    # ── MONITOR ───────────────────────────────────────────────────────────

    def monitor_position(self):
        curr = self._get_price(self.current_token_address)
        if not curr:
            self.execute_sell("Gagal ambil harga")
            return

        profit_pct = (curr - self.entry_price) / self.entry_price * 100
        hold_min   = (time.time() - self.entry_time) / 60

        if curr > self.peak_price:
            self.peak_price = curr

        if profit_pct >= TRAILING_STOP_ACTIVATION and not self.trailing_stop_active:
            self.trailing_stop_active = True
            logger.info(f"[MON] Trailing stop aktif @ ${curr:.8f}")

        drawdown = (curr - self.peak_price) / self.peak_price * 100

        logger.info(
            f"[MON] {self.token_symbol} | ${curr:.8f} | "
            f"P&L={profit_pct:+.2f}% | hold={hold_min:.1f}m"
        )

        sell_reason = None
        if profit_pct >= PROFIT_TARGET_PCT:
            sell_reason = f"Profit target ({profit_pct:+.2f}%)"
        elif profit_pct <= STOP_LOSS_PCT:
            sell_reason = f"Stop loss ({profit_pct:+.2f}%)"
        elif self.trailing_stop_active and drawdown <= -TRAILING_STOP_PCT:
            sell_reason = f"Trailing stop ({drawdown:.2f}% dari peak)"
        elif hold_min >= MAX_HOLD_TIME_MIN:
            sell_reason = f"Max hold time ({hold_min:.1f}m)"
        elif self.target_price_from_ai > 0 and curr >= self.target_price_from_ai * 0.995 and profit_pct > 0:
            sell_reason = f"Target AI tercapai"

        if sell_reason:
            self.execute_sell(sell_reason)

    # ── MAIN LOOP ─────────────────────────────────────────────────────────

    def run(self):
        logger.info("=" * 60)
        logger.info("  UMBRA HUNTER V9 — SELF-LEARNING EDITION")
        logger.info(f"  Log: {log_filename}")
        logger.info(f"  Memory DB: memory/trade_memory.db")
        logger.info(f"  Wallet: {self.wallet.pubkey()}")
        logger.info("=" * 60)

        while True:
            try:
                self.stats.check_date_rollover()

                if not self.current_token_address:
                    safe, reason = self.stats.is_safe_to_trade()
                    if not safe:
                        logger.info(f"[RISK] Pause: {reason}")
                        time.sleep(60)
                        continue

                    addr, price, sym, conf, target_p, mdata, ai_reason = self.scan_market()

                    if addr and self.execute_buy(addr):
                        self.current_token_address        = addr
                        self.entry_price                  = price
                        self.peak_price                   = price
                        self.token_symbol                 = sym
                        self.entry_time                   = time.time()
                        self.trailing_stop_active         = False
                        self.prediction_confidence_at_buy = conf
                        self.target_price_from_ai         = target_p
                        self.market_data_at_buy           = mdata
                        self.ai_reason_at_buy             = ai_reason
                        logger.info(f"[POS] Posisi dibuka: {sym} @ ${price:.8f}")
                    else:
                        logger.info("[SCAN] Tidak ada sinyal, menunggu...")

                    time.sleep(SCAN_INTERVAL_SEC)

                else:
                    self.monitor_position()
                    time.sleep(MONITOR_INTERVAL_SEC)

            except KeyboardInterrupt:
                logger.info("[EXIT] Dihentikan manual.")
                if self.current_token_address:
                    self.execute_sell("Manual exit")
                break
            except Exception as e:
                logger.critical(f"[CRASH] {e}", exc_info=True)
                time.sleep(30)


# ─────────────────────────────────────────────
if __name__ == "__main__":
    bot = UmbraHunterV9()
    bot.run()
