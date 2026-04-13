"""
╔══════════════════════════════════════════════════════════════════╗
║         UMBRA HUNTER V10 — PAPER TRADING + LEARNING MODE         ║
╚══════════════════════════════════════════════════════════════════╝

PERUBAHAN DARI V9:
  [PAPER]  Mode paper trading otomatis aktif jika saldo tidak cukup
  [PAPER]  Simulasi hold 15 menit lalu cek harga nyata → simpan ke memory
  [LEARN]  AI belajar dari paper trade yang valid (ada harga masuk & keluar nyata)
  [LEARN]  Catat SEMUA sinyal AI (BUY/SKIP) untuk analisis akurasi prediksi
  [FIX]    Private key dibaca dari environment variable (JANGAN hardcode!)
  [FIX]    Logic run() diperbaiki — tidak lagi campur paper dan real trade
  
CARA PAKAI:
  1. Set private key via environment variable (AMAN):
       Windows : set SOLANA_PRIVATE_KEY=private_key_kamu
       Linux   : export SOLANA_PRIVATE_KEY=private_key_kamu
  2. Jalankan: python umbra_hunter_v10.py
  3. Bot otomatis masuk PAPER MODE jika saldo < BUY_AMOUNT_SOL
  4. Setelah ada modal, bot otomatis switch ke REAL MODE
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

from trade_memory import TradeMemory

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# ─────────────────────────────────────────────
#  KONFIGURASI — JANGAN hardcode private key!
#  Gunakan environment variable:
#    Windows: set SOLANA_PRIVATE_KEY=isi_private_key_disini
#    Linux  : export SOLANA_PRIVATE_KEY=isi_private_key_disini
# ─────────────────────────────────────────────
PRIVATE_KEY_STRING = os.getenv("SOLANA_PRIVATE_KEY", "")

RPC_URL   = "https://api.mainnet-beta.solana.com"
SOL_MINT  = "So11111111111111111111111111111111111111112"

# Ollama — sesuaikan dengan model yang kamu punya
MODEL_NAME = os.getenv("OLLAMA_MODEL", "Trading_AI:latest")
OLLAMA_URL = os.getenv("OLLAMA_URL",   "http://localhost:11434/api/generate")

# ── Filter Token ──────────────────────────────
MIN_LIQUIDITY  = 10_000
MIN_VOLUME_24H = 25_000

# ── Ukuran Trade ──────────────────────────────
BUY_AMOUNT_SOL  = 0.05
MIN_SOL_BALANCE = 0.02   # saldo minimal tersisa untuk gas

# ── Target & Stop Loss ───────────────────────
PROFIT_TARGET_PCT        = 4.0
STOP_LOSS_PCT            = -5.0
TRAILING_STOP_ACTIVATION = 2.0
TRAILING_STOP_PCT        = 1.5

# ── Paper Trading ─────────────────────────────
PAPER_HOLD_MINUTES = 15   # simulasi hold selama 15 menit lalu cek harga nyata

# ── AI ────────────────────────────────────────
PREDICTION_CONFIDENCE_THRESHOLD = 0.78
AI_RETRY_COUNT  = 2
AI_TIMEOUT_SEC  = 30

# ── Risk Management ───────────────────────────
MAX_DAILY_LOSS_SOL      = 0.2
MAX_TRADES_PER_DAY      = 15
CONSECUTIVE_LOSS_LIMIT  = 3
COOLDOWN_AFTER_LOSS_MIN = 30

# ── Timing ────────────────────────────────────
SCAN_INTERVAL_SEC    = 12
MONITOR_INTERVAL_SEC = 5
MAX_HOLD_TIME_MIN    = 20


# ─────────────────────────────────────────────
#  LOGGING
# ─────────────────────────────────────────────
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
log_filename = LOG_DIR / f"umbra_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

_fmt = logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%H:%M:%S')
_fh  = logging.FileHandler(log_filename, encoding='utf-8')
_ch  = logging.StreamHandler()
_fh.setFormatter(_fmt)
_ch.setFormatter(_fmt)

logger = logging.getLogger("UmbraV10")
logger.setLevel(logging.DEBUG)
logger.addHandler(_fh)
logger.addHandler(_ch)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept"    : "application/json",
    "Origin"    : "https://jup.ag",
    "Referer"   : "https://jup.ag/",
}


# ─────────────────────────────────────────────
#  DNS BYPASS
# ─────────────────────────────────────────────
def _resolve_jup() -> str:
    try:
        r = requests.get("https://dns.google/resolve?name=quote-api.jup.ag&type=A", timeout=5)
        ans = r.json().get("Answer")
        if ans:
            return ans[0]["data"]
    except Exception:
        pass
    return "172.67.163.220"

_DNS = {"quote-api.jup.ag": _resolve_jup()}
_orig_dns = socket.getaddrinfo

def _patched_dns(*a, **kw):
    return _orig_dns(_DNS.get(a[0], a[0]), *a[1:], **kw)

socket.getaddrinfo = _patched_dns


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

    def check_rollover(self):
        if datetime.now().date() != self.date:
            logger.info(
                f"[DAILY] {self.date} → Trade:{self.total_trades} "
                f"W:{self.winning_trades} L:{self.losing_trades} "
                f"P&L:{self.total_pnl_sol:+.4f} SOL"
            )
            self.reset()

    def record(self, pnl_sol: float):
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
                logger.warning(f"[RISK] Cooldown s/d {self.cooldown_until.strftime('%H:%M')}")

    def is_safe(self) -> Tuple[bool, str]:
        self.check_rollover()
        if self.cooldown_until and datetime.now() < self.cooldown_until:
            sisa = int((self.cooldown_until - datetime.now()).seconds / 60)
            return False, f"Cooldown {sisa} menit"
        if self.total_pnl_sol <= -MAX_DAILY_LOSS_SOL:
            return False, f"Daily loss limit ({self.total_pnl_sol:.4f} SOL)"
        if self.total_trades >= MAX_TRADES_PER_DAY:
            return False, f"Max {MAX_TRADES_PER_DAY} trade/hari"
        return True, "OK"


# ─────────────────────────────────────────────
#  PAPER POSITION — satu posisi simulasi
# ─────────────────────────────────────────────
class PaperPosition:
    """
    Merepresentasikan satu posisi paper trade yang sedang 'dipegang'.
    Bot tidak benar-benar beli — tapi memantau harga nyata selama
    PAPER_HOLD_MINUTES menit, lalu mencatat hasilnya ke memory.
    """
    def __init__(
        self,
        token_address : str,
        token_symbol  : str,
        entry_price   : float,
        ai_confidence : float,
        ai_reason     : str,
        market_data   : dict,
        target_price  : float,
    ):
        self.token_address  = token_address
        self.token_symbol   = token_symbol
        self.entry_price    = entry_price
        self.ai_confidence  = ai_confidence
        self.ai_reason      = ai_reason
        self.market_data    = market_data
        self.target_price   = target_price
        self.entry_time     = time.time()
        self.peak_price     = entry_price
        self.trailing_active = False

    @property
    def hold_minutes(self) -> float:
        return (time.time() - self.entry_time) / 60

    def is_expired(self) -> bool:
        return self.hold_minutes >= PAPER_HOLD_MINUTES

    def update_peak(self, curr: float):
        if curr > self.peak_price:
            self.peak_price = curr

    def should_close(self, curr: float) -> Optional[str]:
        """Cek kondisi exit — sama persis dengan real trade."""
        pct = (curr - self.entry_price) / self.entry_price * 100

        if not self.trailing_active and pct >= TRAILING_STOP_ACTIVATION:
            self.trailing_active = True

        drawdown = (curr - self.peak_price) / self.peak_price * 100

        if pct >= PROFIT_TARGET_PCT:
            return f"PAPER_PROFIT_TARGET ({pct:+.2f}%)"
        if pct <= STOP_LOSS_PCT:
            return f"PAPER_STOP_LOSS ({pct:+.2f}%)"
        if self.trailing_active and drawdown <= -TRAILING_STOP_PCT:
            return f"PAPER_TRAILING_STOP ({drawdown:.2f}% dari peak)"
        if self.is_expired():
            return f"PAPER_TIME_EXPIRED ({self.hold_minutes:.1f} menit)"
        if self.target_price > 0 and curr >= self.target_price * 0.995 and pct > 0:
            return "PAPER_AI_TARGET"
        return None


# ─────────────────────────────────────────────
#  AI PREDICTION ENGINE
# ─────────────────────────────────────────────
class PredictionEngine:
    def __init__(self, model_name: str, ollama_url: str, memory: TradeMemory):
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.memory     = memory
        logger.info(f"[AI] Engine siap | Model: {model_name}")

    def get_market_data(self, token_address: str) -> Optional[dict]:
        try:
            r = requests.get(
                f"https://api.dexscreener.com/latest/dex/tokens/{token_address}",
                headers=HEADERS, timeout=10
            )
            r.raise_for_status()
            pairs = r.json().get("pairs")
            if not pairs:
                return None

            pair     = max(pairs, key=lambda p: float(p.get("liquidity", {}).get("usd", 0) or 0))
            pc       = pair.get("priceChange", {})
            vol      = pair.get("volume", {})
            txns_m5  = pair.get("txns", {}).get("m5", {})
            created  = pair.get("pairCreatedAt")
            vol_m5   = float(vol.get("m5",  0) or 0)
            vol_h1   = float(vol.get("h1",  0) or 0)
            buy_m5   = txns_m5.get("buys",  0)
            sell_m5  = txns_m5.get("sells", 1)

            return {
                "price"           : float(pair.get("priceUsd", 0) or 0),
                "liquidity"       : float(pair.get("liquidity", {}).get("usd", 0) or 0),
                "volume_m5"       : vol_m5,
                "volume_h1"       : vol_h1,
                "volume_h6"       : float(vol.get("h6",  0) or 0),
                "volume_24h"      : float(vol.get("h24", 0) or 0),
                "change_m5"       : float(pc.get("m5",  0) or 0),
                "change_h1"       : float(pc.get("h1",  0) or 0),
                "change_h6"       : float(pc.get("h6",  0) or 0),
                "change_h24"      : float(pc.get("h24", 0) or 0),
                "buy_sell_ratio"  : buy_m5 / max(sell_m5, 1),
                "vol_acceleration": (vol_m5 * 12) / max(vol_h1, 1),
                "pair_age_h"      : (time.time() - created / 1000) / 3600 if created else 999.0,
                "fdv"             : float(pair.get("fdv", 0) or 0),
                "market_cap"      : float(pair.get("marketCap", 0) or 0),
                "txns_m5_buy"     : buy_m5,
                "txns_m5_sell"    : sell_m5,
            }
        except Exception as e:
            logger.error(f"[AI] market data gagal: {e}")
            return None

    def predict(self, symbol: str, token_address: str) -> dict:
        SKIP = lambda r: {"action": "SKIP", "confidence": 0.0, "reason": r,
                          "target_price": 0.0, "market_data": {}}

        # Cek blacklist
        danger, why = self.memory.is_dangerous(token_address)
        if danger:
            return SKIP(f"Blacklisted: {why}")

        data = self.get_market_data(token_address)
        if not data:
            return SKIP("Gagal ambil data")

        # Filter dini
        if data["pair_age_h"]  < 1.0   : return SKIP("Token < 1 jam")
        if data["liquidity"]   < MIN_LIQUIDITY: return SKIP("Likuiditas rendah")
        if data["change_m5"]   <= -8.0 : return SKIP(f"Jatuh tajam m5={data['change_m5']:.1f}%")

        # Konteks memory → disisipkan ke prompt
        mem_ctx = self.memory.get_context_for_ai(token_address, data)
        prompt  = self._build_prompt(symbol, data, mem_ctx)

        for attempt in range(1, AI_RETRY_COUNT + 1):
            try:
                r = requests.post(
                    self.ollama_url,
                    json={"model": self.model_name, "prompt": prompt,
                          "stream": False, "options": {"temperature": 0.05}},
                    timeout=AI_TIMEOUT_SEC
                )
                r.raise_for_status()
                text = r.json().get("response", "")
                m    = re.search(r'\{[^{}]+\}', text, re.DOTALL)
                if not m:
                    raise ValueError("JSON tidak ada")
                d = json.loads(m.group(0))
                return {
                    "action"      : d.get("action", "SKIP").upper(),
                    "confidence"  : float(d.get("prediction_confidence", 0.0)),
                    "reason"      : d.get("reason", "N/A"),
                    "target_price": float(d.get("target_price_usd", 0.0)),
                    "market_data" : data,
                }
            except Exception as e:
                logger.warning(f"[AI] attempt {attempt}: {e}")
                time.sleep(2)

        return SKIP("AI gagal setelah retry")

    def _build_prompt(self, symbol: str, d: dict, mem: str) -> str:
        return (
            f"{mem}\n\n"
            f"Analisis token Solana berdasarkan pengalamanmu:\n"
            f"Token : {symbol}\n"
            f"Harga : ${d['price']:.10f} | Liq: ${d['liquidity']:,.0f}\n"
            f"Vol 5m/1h/6h/24h: ${d['volume_m5']:,.0f}/${d['volume_h1']:,.0f}"
            f"/${d['volume_h6']:,.0f}/${d['volume_24h']:,.0f}\n"
            f"Δ 5m/1h/6h/24h: {d['change_m5']:+.2f}%/{d['change_h1']:+.2f}%"
            f"/{d['change_h6']:+.2f}%/{d['change_h24']:+.2f}%\n"
            f"Buy/Sell ratio: {d['buy_sell_ratio']:.2f} | "
            f"Vol accel: {d['vol_acceleration']:.2f}x | "
            f"Usia: {d['pair_age_h']:.1f}j\n\n"
            f"Prediksi naik >= {PROFIT_TARGET_PCT}% dalam 15 menit.\n"
            f"Hindari pola yang terbukti rugi dari memori.\n"
            f"Balas HANYA JSON:\n"
            f'{{\"action\":\"BUY\" atau \"SKIP\","prediction_confidence":0.00,'
            f'"reason":"singkat","target_price_usd":0.0}}'
        )


# ─────────────────────────────────────────────
#  MAIN BOT
# ─────────────────────────────────────────────
class UmbraHunterV10:
    def __init__(self):
        if not PRIVATE_KEY_STRING:
            logger.fatal(
                "PRIVATE_KEY_STRING kosong!\n"
                "Set via environment variable:\n"
                "  Windows: set SOLANA_PRIVATE_KEY=private_key_kamu\n"
                "  Linux  : export SOLANA_PRIVATE_KEY=private_key_kamu"
            )
            sys.exit(1)

        try:
            self.wallet = Keypair.from_bytes(base58.b58decode(PRIVATE_KEY_STRING))
            logger.info(f"[WALLET] {str(self.wallet.pubkey())[:8]}...{str(self.wallet.pubkey())[-6:]}")
        except Exception as e:
            logger.fatal(f"Private key tidak valid: {e}")
            sys.exit(1)

        self.solana_client     = Client(RPC_URL)
        self.memory            = TradeMemory()
        self.engine            = PredictionEngine(MODEL_NAME, OLLAMA_URL, self.memory)
        self.stats             = DailyStats()

        # Real position state
        self._reset_real()

        # Paper positions — bisa berjalan PARALEL dengan real
        # (list karena bisa ada beberapa paper position sekaligus untuk observasi)
        self.paper_positions: list[PaperPosition] = []

        self.memory.print_summary()

    def _reset_real(self):
        self.real_addr     = None
        self.real_price    = 0.0
        self.real_symbol   = ""
        self.real_time     = None
        self.real_peak     = 0.0
        self.real_trailing = False
        self.real_conf     = 0.0
        self.real_target   = 0.0
        self.real_mdata    = {}
        self.real_reason   = ""

    # ── CEK MODE ─────────────────────────────────────────────────────────

    def get_sol_balance(self) -> float:
        try:
            return self.solana_client.get_balance(self.wallet.pubkey()).value / 1e9
        except:
            return 0.0

    def can_real_trade(self) -> bool:
        return self.get_sol_balance() >= BUY_AMOUNT_SOL + MIN_SOL_BALANCE

    # ── JUPITER ──────────────────────────────────────────────────────────

    def _sign_send(self, tx_b64: str) -> Optional[str]:
        try:
            raw  = base58.b58decode(tx_b64)
            txn  = VersionedTransaction.from_bytes(raw)
            sig  = self.wallet.sign_message(to_bytes_versioned(txn.message))
            stxn = VersionedTransaction.populate(txn.message, [sig])
            res  = self.solana_client.send_raw_transaction(
                bytes(stxn), opts=TxOpts(skip_preflight=False, preflight_commitment="confirmed")
            )
            return str(res.value)
        except Exception as e:
            logger.error(f"[TX] {e}")
            return None

    def _quote(self, in_m: str, out_m: str, amount: int) -> Optional[dict]:
        try:
            url = (f"https://quote-api.jup.ag/v6/quote"
                   f"?inputMint={in_m}&outputMint={out_m}&amount={amount}&slippageBps=250")
            q = requests.get(url, headers=HEADERS, timeout=12).json()
            return None if "error" in q else q
        except:
            return None

    def _swap_tx(self, quote: dict) -> Optional[str]:
        try:
            res = requests.post(
                "https://quote-api.jup.ag/v6/swap",
                json={"quoteResponse": quote, "userPublicKey": str(self.wallet.pubkey()),
                      "wrapAndUnwrapSol": True, "dynamicComputeUnitLimit": True,
                      "prioritizationFeeLamports": 1000},
                headers=HEADERS, timeout=12
            ).json()
            return None if "error" in res else res.get("swapTransaction")
        except:
            return None

    def _price(self, addr: str) -> Optional[float]:
        try:
            pairs = requests.get(
                f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                headers=HEADERS, timeout=6
            ).json().get("pairs")
            return float(pairs[0].get("priceUsd", 0) or 0) if pairs else None
        except:
            return None

    # ── REAL BUY / SELL ───────────────────────────────────────────────────

    def real_buy(self, addr: str) -> bool:
        q  = self._quote(SOL_MINT, addr, int(BUY_AMOUNT_SOL * 1e9))
        tx = self._swap_tx(q) if q else None
        if not tx:
            return False
        txid = self._sign_send(tx)
        if txid:
            logger.info(f"[BUY ✓] https://solscan.io/tx/{txid}")
            return True
        return False

    def real_sell(self, reason: str = "") -> bool:
        try:
            payload = {"jsonrpc": "2.0", "id": 1, "method": "getTokenAccountsByOwner",
                       "params": [str(self.wallet.pubkey()),
                                  {"mint": self.real_addr}, {"encoding": "jsonParsed"}]}
            accounts = requests.post(RPC_URL, json=payload, timeout=10).json()\
                                .get("result", {}).get("value", [])
            if not accounts:
                return False

            amount = int(accounts[0]["account"]["data"]["parsed"]["info"]["tokenAmount"]["amount"])
            if amount == 0:
                return False

            q  = self._quote(self.real_addr, SOL_MINT, amount)
            tx = self._swap_tx(q) if q else None
            if not tx:
                return False

            txid = self._sign_send(tx)
            if txid:
                exit_p  = self._price(self.real_addr) or self.real_price
                pct     = (exit_p - self.real_price) / self.real_price * 100
                pnl_sol = BUY_AMOUNT_SOL * (pct / 100)
                hold    = (time.time() - self.real_time) / 60 if self.real_time else 0
                emoji   = "✅" if pnl_sol >= 0 else "❌"

                logger.info(
                    f"[SELL {emoji}] https://solscan.io/tx/{txid} | "
                    f"{pct:+.2f}% | {pnl_sol:+.4f} SOL | {hold:.1f} menit"
                )

                self.memory.record_trade(
                    token_address=self.real_addr, token_symbol=self.real_symbol,
                    entry_price=self.real_price, exit_price=exit_p,
                    hold_minutes=hold, exit_reason=reason,
                    ai_confidence=self.real_conf, ai_reason=self.real_reason,
                    market_data=self.real_mdata, pnl_sol=pnl_sol,
                )
                self.stats.record(pnl_sol)
                self._reset_real()
                return True
        except Exception as e:
            logger.error(f"[SELL] {e}")
        return False

    # ── PAPER TRADE ───────────────────────────────────────────────────────

    def open_paper(self, addr: str, price: float, sym: str,
                   conf: float, reason: str, mdata: dict, target: float):
        """
        Buka posisi paper — tidak ada transaksi nyata.
        Bot akan pantau harga selama PAPER_HOLD_MINUTES menit.
        """
        pos = PaperPosition(addr, sym, price, conf, reason, mdata, target)
        self.paper_positions.append(pos)
        logger.info(
            f"[PAPER 📝] Posisi dibuka: {sym} @ ${price:.8f} "
            f"(simulasi {PAPER_HOLD_MINUTES} menit)"
        )

    def monitor_paper_positions(self):
        """
        Pantau semua paper position.
        Saat kondisi exit terpenuhi, catat ke memory → AI belajar.
        """
        if not self.paper_positions:
            return

        closed = []
        for pos in self.paper_positions:
            curr = self._price(pos.token_address)
            if not curr:
                # Tidak bisa ambil harga, anggap rugpull
                curr       = pos.entry_price * 0.5
                exit_reason = "PAPER_PRICE_UNAVAILABLE (kemungkinan rugpull)"
            else:
                pos.update_peak(curr)
                exit_reason = pos.should_close(curr)

            if exit_reason:
                pct     = (curr - pos.entry_price) / pos.entry_price * 100
                pnl_est = BUY_AMOUNT_SOL * (pct / 100)  # estimasi P&L jika real
                emoji   = "📈" if pct >= 0 else "📉"

                logger.info(
                    f"[PAPER {emoji}] {pos.token_symbol} CLOSED | "
                    f"entry=${pos.entry_price:.8f} exit=${curr:.8f} | "
                    f"{pct:+.2f}% | estimasi {pnl_est:+.4f} SOL | {exit_reason}"
                )

                # ✨ Ini yang penting — simpan ke memory dengan harga NYATA
                # AI akan belajar dari sini meski tidak ada transaksi
                self.memory.record_trade(
                    token_address=pos.token_address,
                    token_symbol =pos.token_symbol,
                    entry_price  =pos.entry_price,
                    exit_price   =curr,                # harga nyata dari Dexscreener
                    hold_minutes =pos.hold_minutes,
                    exit_reason  =exit_reason,
                    ai_confidence=pos.ai_confidence,
                    ai_reason    =pos.ai_reason,
                    market_data  =pos.market_data,
                    pnl_sol      =pnl_est,
                )
                closed.append(pos)

        for pos in closed:
            self.paper_positions.remove(pos)

    # ── REAL MONITOR ──────────────────────────────────────────────────────

    def monitor_real(self):
        curr = self._price(self.real_addr)
        if not curr:
            self.real_sell("Gagal ambil harga")
            return

        pct  = (curr - self.real_price) / self.real_price * 100
        hold = (time.time() - self.real_time) / 60

        if curr > self.real_peak:
            self.real_peak = curr
        if pct >= TRAILING_STOP_ACTIVATION and not self.real_trailing:
            self.real_trailing = True

        drawdown = (curr - self.real_peak) / self.real_peak * 100

        logger.info(f"[MON] {self.real_symbol} | ${curr:.8f} | P&L={pct:+.2f}% | {hold:.1f}m")

        reason = None
        if pct >= PROFIT_TARGET_PCT:
            reason = f"Profit target ({pct:+.2f}%)"
        elif pct <= STOP_LOSS_PCT:
            reason = f"Stop loss ({pct:+.2f}%)"
        elif self.real_trailing and drawdown <= -TRAILING_STOP_PCT:
            reason = f"Trailing stop ({drawdown:.2f}% dari peak)"
        elif hold >= MAX_HOLD_TIME_MIN:
            reason = f"Max hold ({hold:.1f}m)"
        elif self.real_target > 0 and curr >= self.real_target * 0.995 and pct > 0:
            reason = "Target AI tercapai"

        if reason:
            self.real_sell(reason)

    # ── SCAN ──────────────────────────────────────────────────────────────

    def scan_market(self):
        logger.info(f"[SCAN] {datetime.now().strftime('%H:%M:%S')}")
        try:
            r = requests.get(
                "https://api.dexscreener.com/token-boosts/top/v1",
                headers=HEADERS, timeout=10
            )
            raw = r.json()
            if not isinstance(raw, list):
                raw = raw.get("data", [])

            candidates = []
            for item in raw[:30]:
                addr = item.get("tokenAddress")
                if not addr:
                    continue
                try:
                    pairs = requests.get(
                        f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                        headers=HEADERS, timeout=6
                    ).json().get("pairs")
                    if not pairs:
                        continue
                    pair = max(pairs, key=lambda p: float(p.get("liquidity", {}).get("usd", 0) or 0))
                    if pair.get("chainId") != "solana":
                        continue
                    liq  = float(pair.get("liquidity", {}).get("usd", 0) or 0)
                    vol  = float(pair.get("volume",    {}).get("h24", 0) or 0)
                    px   = float(pair.get("priceUsd", 0) or 0)
                    sym  = pair.get("baseToken", {}).get("symbol", "?")
                    if liq >= MIN_LIQUIDITY and vol >= MIN_VOLUME_24H and px > 0:
                        candidates.append({"address": addr, "price": px,
                                           "symbol": sym, "volume_24h": vol})
                except:
                    continue

            candidates.sort(key=lambda x: x["volume_24h"], reverse=True)
            logger.info(f"[SCAN] {len(candidates)} kandidat")

            for tk in candidates[:8]:
                pred = self.engine.predict(tk["symbol"], tk["address"])
                logger.info(
                    f"[AI]  {tk['symbol']:12s} → {pred['action']} | "
                    f"conf={pred['confidence']:.2f} | {pred['reason']}"
                )
                if pred["action"] == "BUY" and pred["confidence"] >= PREDICTION_CONFIDENCE_THRESHOLD:
                    return (tk["address"], tk["price"], tk["symbol"],
                            pred["confidence"], pred["target_price"],
                            pred["market_data"], pred["reason"])

        except Exception as e:
            logger.error(f"[SCAN] {e}")

        return None, 0, None, 0, 0, {}, ""

    # ── MAIN LOOP ─────────────────────────────────────────────────────────

    def run(self):
        logger.info("=" * 62)
        logger.info("  UMBRA HUNTER V10 — PAPER TRADING + LEARNING MODE")
        logger.info(f"  Wallet : {self.wallet.pubkey()}")
        logger.info(f"  Log    : {log_filename}")
        logger.info(f"  Memory : memory/trade_memory.db")
        logger.info("=" * 62)

        while True:
            try:
                self.stats.check_rollover()

                # Selalu pantau paper positions dulu (bisa berjalan bersamaan)
                self.monitor_paper_positions()

                # ── MODE PENENTUAN ─────────────────────────────────────────
                bal       = self.get_sol_balance()
                real_mode = bal >= BUY_AMOUNT_SOL + MIN_SOL_BALANCE

                mode_str = f"REAL (saldo {bal:.4f} SOL)" if real_mode else f"PAPER (saldo {bal:.4f} SOL)"
                logger.debug(f"[MODE] {mode_str}")

                # ── JIKA ADA POSISI REAL, PANTAU ──────────────────────────
                if self.real_addr:
                    self.monitor_real()
                    time.sleep(MONITOR_INTERVAL_SEC)
                    continue

                # ── TIDAK ADA POSISI REAL, SCAN ───────────────────────────
                safe, reason = self.stats.is_safe(
                ) if real_mode else (True, "Paper mode — risk bypass")

                if not safe:
                    logger.info(f"[RISK] {reason}")
                    time.sleep(60)
                    continue

                addr, price, sym, conf, target_p, mdata, ai_reason = self.scan_market()

                if addr:
                    if real_mode:
                        # ── REAL TRADE ──────────────────────────────────────
                        if self.real_buy(addr):
                            self.real_addr   = addr
                            self.real_price  = price
                            self.real_peak   = price
                            self.real_symbol = sym
                            self.real_time   = time.time()
                            self.real_conf   = conf
                            self.real_target = target_p
                            self.real_mdata  = mdata
                            self.real_reason = ai_reason
                            logger.info(f"[REAL] Posisi dibuka: {sym} @ ${price:.8f}")
                        else:
                            logger.warning(f"[REAL] Buy gagal untuk {sym}")

                    else:
                        # ── PAPER TRADE ─────────────────────────────────────
                        # Batasi max 3 paper position sekaligus agar tidak boros API
                        if len(self.paper_positions) < 3:
                            self.open_paper(addr, price, sym, conf, ai_reason, mdata, target_p)
                        else:
                            logger.debug(f"[PAPER] Max 3 posisi aktif, skip {sym}")

                else:
                    logger.info("[SCAN] Tidak ada sinyal BUY")

                time.sleep(SCAN_INTERVAL_SEC)

            except KeyboardInterrupt:
                logger.info("[EXIT] Dihentikan manual.")
                if self.real_addr:
                    self.real_sell("Manual exit")
                break
            except Exception as e:
                logger.critical(f"[CRASH] {e}", exc_info=True)
                time.sleep(30)


# ─────────────────────────────────────────────
if __name__ == "__main__":
    bot = UmbraHunterV10()
    bot.run()