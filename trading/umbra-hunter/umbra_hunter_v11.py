"""
╔══════════════════════════════════════════════════════════════════╗
║  UMBRA HUNTER V11 — DIAGNOSTIC FIX EDITION                      ║
╠══════════════════════════════════════════════════════════════════╣
║  ROOT CAUSE YANG DIPERBAIKI:                                     ║
║                                                                  ║
║  [BUG 1] Model Trading_AI:latest selalu SKIP                     ║
║    → Ditambah rule-based fallback scorer yang tidak bergantung   ║
║      pada model Ollama. AI tetap dipakai, tapi jika SKIP terus  ║
║      menerus (>= 5x berturut), bot bisa BUY via rule saja.      ║
║                                                                  ║
║  [BUG 2] Koin selalu sama — sumber tidak berotasi                ║
║    → Multi-source scanning: token-boosts + trending + search     ║
║      Setiap scan bergantian pakai sumber berbeda                 ║
║                                                                  ║
║  [BUG 3] NoneType di float() — field Dexscreener bisa null      ║
║    → Semua parsing diproteksi dengan safe_float()               ║
║                                                                  ║
║  [BUG 4] Memory context membingungkan model saat DB kosong       ║
║    → Memory context hanya disisipkan jika sudah ada >= 3 trade  ║
║                                                                  ║
║  [FITUR] Diagnostic mode — log alasan SKIP detail per koin      ║
║  [FITUR] Paper cycle bisa berjalan penuh tanpa modal             ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os, json, requests, time, base58, sys, socket, re, logging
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
#  KONFIGURASI
# ─────────────────────────────────────────────
PRIVATE_KEY_STRING = os.getenv("SOLANA_PRIVATE_KEY", "")
RPC_URL     = "https://api.mainnet-beta.solana.com"
SOL_MINT    = "So11111111111111111111111111111111111111112"
MODEL_NAME  = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")
OLLAMA_URL  = os.getenv("OLLAMA_URL",   "http://localhost:11434/api/generate")

MIN_LIQUIDITY   = 8_000    # diturunkan sedikit agar lebih banyak kandidat
MIN_VOLUME_24H  = 15_000   # diturunkan sedikit
BUY_AMOUNT_SOL  = 0.05
MIN_SOL_BALANCE = 0.02

PROFIT_TARGET_PCT        = 4.0
STOP_LOSS_PCT            = -5.0
TRAILING_STOP_ACTIVATION = 2.0
TRAILING_STOP_PCT        = 1.5

# ── Rule-based fallback (jika AI terus SKIP) ──
# Bot akan BUY jika semua syarat rule terpenuhi meski AI SKIP
RULE_BASED_FALLBACK    = True   # set False untuk matikan fallback
RULE_MIN_BUY_RATIO     = 2.0    # buy/sell ratio minimal
RULE_MIN_VOL_ACCEL     = 1.5    # volume 5m harus > 1.5x rata-rata
RULE_MIN_CHANGE_M5     = 0.5    # harga naik minimal 0.5% di 5m terakhir
RULE_MAX_CHANGE_M5     = 12.0   # tapi tidak lebih dari 12% (hindari pump)
RULE_MIN_CHANGE_H1     = -2.0   # tidak boleh turun lebih dari -2% per jam
RULE_MIN_PAIR_AGE_H    = 2.0    # minimal 2 jam biar tidak terlalu baru
RULE_MIN_CONFIDENCE_SKIP = 5    # berapa kali AI SKIP berturut sebelum fallback aktif

PAPER_HOLD_MINUTES = 15

PREDICTION_CONFIDENCE_THRESHOLD = 0.78
AI_RETRY_COUNT  = 2
AI_TIMEOUT_SEC  = 25

MAX_DAILY_LOSS_SOL      = 0.2
MAX_TRADES_PER_DAY      = 15
CONSECUTIVE_LOSS_LIMIT  = 3
COOLDOWN_AFTER_LOSS_MIN = 30

SCAN_INTERVAL_SEC    = 15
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
_fh.setFormatter(_fmt); _ch.setFormatter(_fmt)
logger = logging.getLogger("UmbraV11")
logger.setLevel(logging.DEBUG)
logger.addHandler(_fh); logger.addHandler(_ch)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Origin": "https://jup.ag",
    "Referer": "https://jup.ag/",
}

# ─────────────────────────────────────────────
#  SAFE FLOAT — fix NoneType warning
# ─────────────────────────────────────────────
def sf(val, default=0.0) -> float:
    """Safe float — tidak crash jika val adalah None atau string kosong."""
    try:
        return float(val) if val is not None else default
    except (ValueError, TypeError):
        return default

# ─────────────────────────────────────────────
#  DNS BYPASS
# ─────────────────────────────────────────────
def _resolve_jup() -> str:
    try:
        r = requests.get("https://dns.google/resolve?name=quote-api.jup.ag&type=A", timeout=5)
        ans = r.json().get("Answer")
        if ans: return ans[0]["data"]
    except: pass
    return "172.67.163.220"

_DNS = {"quote-api.jup.ag": _resolve_jup()}
_orig_dns = socket.getaddrinfo
def _patched(*a, **kw):
    return _orig_dns(_DNS.get(a[0], a[0]), *a[1:], **kw)
socket.getaddrinfo = _patched

# ─────────────────────────────────────────────
#  DAILY STATS
# ─────────────────────────────────────────────
class DailyStats:
    def __init__(self): self.reset()

    def reset(self):
        self.date             = datetime.now().date()
        self.total_trades     = 0
        self.winning_trades   = 0
        self.losing_trades    = 0
        self.total_pnl_sol    = 0.0
        self.consecutive_loss = 0
        self.cooldown_until   = None

    def rollover(self):
        if datetime.now().date() != self.date:
            logger.info(f"[DAILY] {self.date}: {self.total_trades} trade | "
                        f"W:{self.winning_trades} L:{self.losing_trades} | "
                        f"P&L:{self.total_pnl_sol:+.4f} SOL")
            self.reset()

    def record(self, pnl: float):
        self.total_trades  += 1; self.total_pnl_sol += pnl
        if pnl >= 0:
            self.winning_trades += 1; self.consecutive_loss = 0
        else:
            self.losing_trades += 1; self.consecutive_loss += 1
            if self.consecutive_loss >= CONSECUTIVE_LOSS_LIMIT:
                self.cooldown_until = datetime.now() + timedelta(minutes=COOLDOWN_AFTER_LOSS_MIN)
                logger.warning(f"[RISK] Cooldown s/d {self.cooldown_until.strftime('%H:%M')}")

    def is_safe(self) -> Tuple[bool, str]:
        self.rollover()
        if self.cooldown_until and datetime.now() < self.cooldown_until:
            return False, f"Cooldown {int((self.cooldown_until - datetime.now()).seconds/60)} menit"
        if self.total_pnl_sol <= -MAX_DAILY_LOSS_SOL:
            return False, "Daily loss limit"
        if self.total_trades  >= MAX_TRADES_PER_DAY:
            return False, "Max trade/hari"
        return True, "OK"

# ─────────────────────────────────────────────
#  PAPER POSITION
# ─────────────────────────────────────────────
class PaperPosition:
    def __init__(self, addr, sym, price, conf, reason, mdata, target, source):
        self.token_address = addr
        self.token_symbol  = sym
        self.entry_price   = price
        self.ai_confidence = conf
        self.ai_reason     = reason
        self.market_data   = mdata
        self.target_price  = target
        self.source        = source   # 'AI' atau 'RULE'
        self.entry_time    = time.time()
        self.peak_price    = price
        self.trailing_active = False

    @property
    def hold_minutes(self): return (time.time() - self.entry_time) / 60

    def update_peak(self, curr):
        if curr > self.peak_price: self.peak_price = curr

    def should_close(self, curr) -> Optional[str]:
        pct = (curr - self.entry_price) / self.entry_price * 100
        if not self.trailing_active and pct >= TRAILING_STOP_ACTIVATION:
            self.trailing_active = True
        drawdown = (curr - self.peak_price) / self.peak_price * 100

        if pct >= PROFIT_TARGET_PCT:
            return f"TARGET ({pct:+.2f}%)"
        if pct <= STOP_LOSS_PCT:
            return f"STOPLOSS ({pct:+.2f}%)"
        if self.trailing_active and drawdown <= -TRAILING_STOP_PCT:
            return f"TRAILING ({drawdown:.2f}%)"
        if self.hold_minutes >= PAPER_HOLD_MINUTES:
            return f"TIMEOUT ({self.hold_minutes:.1f}m)"
        if self.target_price > 0 and curr >= self.target_price * 0.995 and pct > 0:
            return "AI_TARGET"
        return None

# ─────────────────────────────────────────────
#  RULE-BASED SCORER — tidak bergantung model AI
# ─────────────────────────────────────────────
class RuleScorer:
    """
    Sistem scoring berbasis aturan teknikal murni.
    Dipakai sebagai fallback jika AI model terus SKIP.
    Score 0.0 - 1.0. BUY jika score >= 0.65.
    """
    def score(self, d: dict) -> Tuple[float, str]:
        reasons = []
        score   = 0.0

        # 1. Buy/Sell pressure (0-0.25)
        ratio = d.get("buy_sell_ratio", 1)
        if ratio >= 3.0:   score += 0.25; reasons.append(f"buy_ratio={ratio:.1f}🔥")
        elif ratio >= 2.0: score += 0.15; reasons.append(f"buy_ratio={ratio:.1f}✓")
        elif ratio >= 1.5: score += 0.08; reasons.append(f"buy_ratio={ratio:.1f}")
        else:              reasons.append(f"buy_ratio={ratio:.1f}✗")

        # 2. Volume acceleration (0-0.25)
        vacc = d.get("vol_acceleration", 1)
        if vacc >= 3.0:   score += 0.25; reasons.append(f"vol_acc={vacc:.1f}x🔥")
        elif vacc >= 2.0: score += 0.15; reasons.append(f"vol_acc={vacc:.1f}x✓")
        elif vacc >= 1.5: score += 0.08; reasons.append(f"vol_acc={vacc:.1f}x")
        else:             reasons.append(f"vol_acc={vacc:.1f}x✗")

        # 3. Price momentum 5m (0-0.20)
        m5 = d.get("change_m5", 0)
        if 2.0 <= m5 <= 8.0:   score += 0.20; reasons.append(f"m5={m5:+.1f}%✓")
        elif 0.5 <= m5 <= 12.0: score += 0.10; reasons.append(f"m5={m5:+.1f}%")
        elif m5 > 12.0:         reasons.append(f"m5={m5:+.1f}% TERLALU PUMP⚠️")
        else:                   reasons.append(f"m5={m5:+.1f}%✗")

        # 4. Hourly trend (0-0.15)
        h1 = d.get("change_h1", 0)
        if h1 >= 5.0:           score += 0.15; reasons.append(f"h1={h1:+.1f}%🔥")
        elif h1 >= 0.0:         score += 0.08; reasons.append(f"h1={h1:+.1f}%✓")
        else:                   reasons.append(f"h1={h1:+.1f}%✗")

        # 5. Pair age (0-0.15) — tidak terlalu baru, tidak terlalu tua
        age = d.get("pair_age_h", 0)
        if 3.0 <= age <= 48.0:  score += 0.15; reasons.append(f"age={age:.1f}h✓")
        elif age >= 2.0:        score += 0.08; reasons.append(f"age={age:.1f}h")
        elif age < 1.0:         score -= 0.10; reasons.append(f"age={age:.1f}h TOO_NEW⚠️")

        return round(score, 2), " | ".join(reasons)

# ─────────────────────────────────────────────
#  MULTI-SOURCE SCANNER
# ─────────────────────────────────────────────
class MarketScanner:
    """
    Bergantian menggunakan 3 sumber berbeda agar koin tidak selalu sama.
    Sumber: token-boosts, trending, search gainers
    """
    def __init__(self):
        self._source_idx = 0
        self._sources = [
            ("BOOSTS",   self._fetch_boosts),
            ("TRENDING", self._fetch_trending),
            ("GAINERS",  self._fetch_gainers),
        ]

    def _fetch_boosts(self):
        r = requests.get("https://api.dexscreener.com/token-boosts/top/v1",
                         headers=HEADERS, timeout=10)
        raw = r.json()
        if not isinstance(raw, list): raw = raw.get("data", [])
        return [item.get("tokenAddress") for item in raw[:40] if item.get("tokenAddress")]

    def _fetch_trending(self):
        r = requests.get("https://api.dexscreener.com/token-boosts/latest/v1",
                         headers=HEADERS, timeout=10)
        raw = r.json()
        if not isinstance(raw, list): raw = raw.get("data", [])
        return [item.get("tokenAddress") for item in raw[:40] if item.get("tokenAddress")]

    def _fetch_gainers(self):
        """Cari token Solana dengan volume tinggi dari search."""
        r = requests.get(
            "https://api.dexscreener.com/latest/dex/search?q=solana",
            headers=HEADERS, timeout=10
        )
        pairs = r.json().get("pairs", [])
        # Filter hanya Solana, sort by volume
        sol_pairs = [p for p in pairs if p.get("chainId") == "solana"]
        sol_pairs.sort(key=lambda p: sf(p.get("volume", {}).get("h24")), reverse=True)
        addrs = []
        for p in sol_pairs[:40]:
            addr = p.get("baseToken", {}).get("address")
            if addr: addrs.append(addr)
        return addrs

    def get_candidates(self) -> Tuple[str, list]:
        """Ambil kandidat dari sumber yang sedang aktif, lalu rotasi."""
        name, fn = self._sources[self._source_idx]
        self._source_idx = (self._source_idx + 1) % len(self._sources)

        try:
            addresses = fn()
        except Exception as e:
            logger.warning(f"[SCAN] Sumber {name} gagal: {e}, fallback ke BOOSTS")
            try:    addresses = self._fetch_boosts()
            except: return name, []

        candidates = []
        seen = set()
        for addr in addresses:
            if addr in seen: continue
            seen.add(addr)
            try:
                res = requests.get(
                    f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                    headers=HEADERS, timeout=6
                ).json()
                pairs = res.get("pairs")
                if not pairs: continue

                pair = max(pairs, key=lambda p: sf(p.get("liquidity", {}).get("usd")))
                if pair.get("chainId") != "solana": continue

                liq   = sf(pair.get("liquidity", {}).get("usd"))
                vol24 = sf(pair.get("volume",    {}).get("h24"))
                price = sf(pair.get("priceUsd"))
                sym   = pair.get("baseToken", {}).get("symbol", "?")

                if liq >= MIN_LIQUIDITY and vol24 >= MIN_VOLUME_24H and price > 0:
                    candidates.append({
                        "address": addr, "price": price,
                        "symbol": sym, "volume_24h": vol24
                    })
            except: continue

        candidates.sort(key=lambda x: x["volume_24h"], reverse=True)
        return name, candidates

# ─────────────────────────────────────────────
#  AI PREDICTION ENGINE
# ─────────────────────────────────────────────
class PredictionEngine:
    def __init__(self, model_name, ollama_url, memory: TradeMemory):
        self.model_name      = model_name
        self.ollama_url      = ollama_url
        self.memory          = memory
        self.consecutive_skips = 0   # counter berapa kali AI SKIP berturut
        self.rule_scorer     = RuleScorer()
        logger.info(f"[AI] Engine siap | Model: {model_name}")

    def get_market_data(self, token_address: str) -> Optional[dict]:
        try:
            r = requests.get(
                f"https://api.dexscreener.com/latest/dex/tokens/{token_address}",
                headers=HEADERS, timeout=10
            )
            r.raise_for_status()
            pairs = r.json().get("pairs")
            if not pairs: return None

            pair = max(pairs, key=lambda p: sf(p.get("liquidity", {}).get("usd")))
            pc   = pair.get("priceChange", {}) or {}
            vol  = pair.get("volume", {})      or {}
            txm5 = pair.get("txns", {}).get("m5", {}) or {}
            created = pair.get("pairCreatedAt")

            vol_m5 = sf(vol.get("m5"))
            vol_h1 = sf(vol.get("h1"))
            buy_m5 = sf(txm5.get("buys"),  0)
            sel_m5 = sf(txm5.get("sells"), 1)

            return {
                "price"           : sf(pair.get("priceUsd")),
                "liquidity"       : sf(pair.get("liquidity", {}).get("usd")),
                "volume_m5"       : vol_m5,
                "volume_h1"       : vol_h1,
                "volume_h6"       : sf(vol.get("h6")),
                "volume_24h"      : sf(vol.get("h24")),
                "change_m5"       : sf(pc.get("m5")),
                "change_h1"       : sf(pc.get("h1")),
                "change_h6"       : sf(pc.get("h6")),
                "change_h24"      : sf(pc.get("h24")),
                "buy_sell_ratio"  : buy_m5 / max(sel_m5, 1),
                "vol_acceleration": (vol_m5 * 12) / max(vol_h1, 0.001),
                "pair_age_h"      : (time.time() - created / 1000) / 3600 if created else 999.0,
                "fdv"             : sf(pair.get("fdv")),
                "market_cap"      : sf(pair.get("marketCap")),
                "txns_m5_buy"     : int(buy_m5),
                "txns_m5_sell"    : int(sel_m5),
            }
        except Exception as e:
            logger.error(f"[AI] market_data error: {e}")
            return None

    def predict(self, symbol: str, token_address: str) -> dict:
        SKIP = lambda r, src="AI": {
            "action": "SKIP", "confidence": 0.0, "reason": r,
            "target_price": 0.0, "market_data": {}, "source": src
        }

        # Blacklist check
        danger, why = self.memory.is_dangerous(token_address)
        if danger:
            return SKIP(f"Blacklisted: {why}")

        data = self.get_market_data(token_address)
        if not data:
            return SKIP("Gagal ambil data")

        # Filter keras — tidak perlu tanya AI
        if data["pair_age_h"] < 1.0:
            return SKIP("Token < 1 jam")
        if data["liquidity"]  < MIN_LIQUIDITY:
            return SKIP("Likuiditas rendah")
        if data["change_m5"]  <= -8.0:
            return SKIP(f"Jatuh tajam m5={data['change_m5']:.1f}%")

        # ── RULE-BASED SCORE dulu (selalu dihitung) ──
        rule_score, rule_detail = self.rule_scorer.score(data)
        logger.debug(f"[RULE] {symbol}: score={rule_score:.2f} | {rule_detail}")

        # ── AI PREDICT ────────────────────────────────
        ai_result = self._call_ai(symbol, token_address, data)

        if ai_result["action"] == "BUY":
            self.consecutive_skips = 0
            return {**ai_result, "source": "AI", "market_data": data}

        # AI SKIP — increment counter
        self.consecutive_skips += 1

        # ── FALLBACK: Pakai rule jika AI terus SKIP ──
        if (RULE_BASED_FALLBACK
                and self.consecutive_skips >= RULE_MIN_CONFIDENCE_SKIP
                and rule_score >= 0.65):

            logger.info(
                f"[RULE 🎯] {symbol}: AI sudah SKIP {self.consecutive_skips}x, "
                f"pakai rule score={rule_score:.2f}"
            )
            self.consecutive_skips = 0  # reset setelah fallback aktif
            return {
                "action"      : "BUY",
                "confidence"  : rule_score,
                "reason"      : f"Rule fallback: {rule_detail}",
                "target_price": data["price"] * (1 + PROFIT_TARGET_PCT / 100),
                "market_data" : data,
                "source"      : "RULE",
            }

        # Tetap SKIP, tapi log rule score-nya untuk transparansi
        return {
            **SKIP(ai_result["reason"]),
            "market_data": data,
            "rule_score" : rule_score,
        }

    def _call_ai(self, symbol: str, token_address: str, data: dict) -> dict:
        SKIP = lambda r: {"action": "SKIP", "confidence": 0.0, "reason": r, "target_price": 0.0}

        # Hanya sisipkan memory context jika sudah ada data yang cukup
        total_in_memory = self.memory.count_trades()
        mem_ctx = ""
        if total_in_memory >= 3:
            mem_ctx = self.memory.get_context_for_ai(token_address, data) + "\n\n"

        prompt = (
            f"{mem_ctx}"
            f"Kamu adalah analis crypto. Analisis token Solana:\n"
            f"Symbol: {symbol}\n"
            f"Price: ${data['price']:.10f} | Liquidity: ${data['liquidity']:,.0f}\n"
            f"Vol 5m/1h/24h: ${data['volume_m5']:,.0f}/${data['volume_h1']:,.0f}/${data['volume_24h']:,.0f}\n"
            f"Change 5m/1h/24h: {data['change_m5']:+.2f}%/{data['change_h1']:+.2f}%/{data['change_h24']:+.2f}%\n"
            f"Buy/Sell ratio 5m: {data['buy_sell_ratio']:.2f}\n"
            f"Volume acceleration: {data['vol_acceleration']:.2f}x\n"
            f"Pair age: {data['pair_age_h']:.1f} hours\n\n"
            f"Tugas: Prediksi apakah harga akan naik >= {PROFIT_TARGET_PCT}% dalam 15 menit?\n"
            f"Jawab HANYA dengan JSON ini (tidak ada teks lain sama sekali):\n"
            '{\"action\":\"BUY\",\"prediction_confidence\":0.85,\"reason\":\"alasan singkat\",\"target_price_usd\":0.0}'
            "\natau\n"
            '{\"action\":\"SKIP\",\"prediction_confidence\":0.90,\"reason\":\"alasan singkat\",\"target_price_usd\":0.0}'
        )

        for attempt in range(1, AI_RETRY_COUNT + 1):
            try:
                r = requests.post(
                    self.ollama_url,
                    json={"model": self.model_name, "prompt": prompt,
                          "stream": False, "options": {"temperature": 0.1}},
                    timeout=AI_TIMEOUT_SEC
                )
                r.raise_for_status()
                text = r.json().get("response", "")

                # Cari JSON di response
                m = re.search(r'\{[^{}]+\}', text, re.DOTALL)
                if not m: raise ValueError(f"JSON tidak ditemukan. Response: {text[:100]}")

                d = json.loads(m.group(0))
                return {
                    "action"      : str(d.get("action", "SKIP")).upper(),
                    "confidence"  : sf(d.get("prediction_confidence"), 0.0),
                    "reason"      : str(d.get("reason", "N/A")),
                    "target_price": sf(d.get("target_price_usd"), 0.0),
                }
            except Exception as e:
                logger.warning(f"[AI] attempt {attempt}/{AI_RETRY_COUNT}: {e}")
                time.sleep(2)

        return SKIP("AI timeout/error")

# ─────────────────────────────────────────────
#  MAIN BOT
# ─────────────────────────────────────────────
class UmbraHunterV11:
    def __init__(self):
        if not PRIVATE_KEY_STRING:
            logger.fatal(
                "PRIVATE_KEY_STRING kosong!\n"
                "Set: set SOLANA_PRIVATE_KEY=private_key_kamu  (Windows)\n"
                "     export SOLANA_PRIVATE_KEY=private_key_kamu  (Linux)"
            )
            sys.exit(1)
        try:
            self.wallet = Keypair.from_bytes(base58.b58decode(PRIVATE_KEY_STRING))
            logger.info(f"[WALLET] {str(self.wallet.pubkey())[:8]}...{str(self.wallet.pubkey())[-6:]}")
        except Exception as e:
            logger.fatal(f"Private key tidak valid: {e}"); sys.exit(1)

        self.solana_client = Client(RPC_URL)
        self.memory        = TradeMemory()
        self.engine        = PredictionEngine(MODEL_NAME, OLLAMA_URL, self.memory)
        self.scanner       = MarketScanner()
        self.stats         = DailyStats()
        self.paper_positions: list[PaperPosition] = []
        self._reset_real()
        self.memory.print_summary()

    def _reset_real(self):
        self.real_addr = self.real_symbol = self.real_reason = None
        self.real_price = self.real_peak = self.real_conf = self.real_target = 0.0
        self.real_time  = None
        self.real_trailing = False
        self.real_mdata = {}

    # ── UTILS ─────────────────────────────────────────────────────────────
    def get_sol_balance(self) -> float:
        try:    return self.solana_client.get_balance(self.wallet.pubkey()).value / 1e9
        except: return 0.0

    def can_real_trade(self) -> bool:
        return self.get_sol_balance() >= BUY_AMOUNT_SOL + MIN_SOL_BALANCE

    def _price(self, addr: str) -> Optional[float]:
        try:
            pairs = requests.get(
                f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                headers=HEADERS, timeout=6
            ).json().get("pairs")
            return sf(pairs[0].get("priceUsd")) if pairs else None
        except: return None

    def _sign_send(self, tx_b64: str) -> Optional[str]:
        try:
            raw  = base58.b58decode(tx_b64)
            txn  = VersionedTransaction.from_bytes(raw)
            sig  = self.wallet.sign_message(to_bytes_versioned(txn.message))
            stxn = VersionedTransaction.populate(txn.message, [sig])
            res  = self.solana_client.send_raw_transaction(
                bytes(stxn), opts=TxOpts(skip_preflight=False, preflight_commitment="confirmed"))
            return str(res.value)
        except Exception as e:
            logger.error(f"[TX] {e}"); return None

    def _quote(self, im, om, amt) -> Optional[dict]:
        try:
            q = requests.get(
                f"https://quote-api.jup.ag/v6/quote?inputMint={im}&outputMint={om}&amount={amt}&slippageBps=250",
                headers=HEADERS, timeout=12).json()
            return None if "error" in q else q
        except: return None

    def _swap_tx(self, q: dict) -> Optional[str]:
        try:
            res = requests.post("https://quote-api.jup.ag/v6/swap", json={
                "quoteResponse": q, "userPublicKey": str(self.wallet.pubkey()),
                "wrapAndUnwrapSol": True, "dynamicComputeUnitLimit": True,
                "prioritizationFeeLamports": 1000
            }, headers=HEADERS, timeout=12).json()
            return None if "error" in res else res.get("swapTransaction")
        except: return None

    # ── REAL BUY/SELL ─────────────────────────────────────────────────────
    def real_buy(self, addr: str) -> bool:
        q = self._quote(SOL_MINT, addr, int(BUY_AMOUNT_SOL * 1e9))
        tx = self._swap_tx(q) if q else None
        if not tx: return False
        txid = self._sign_send(tx)
        if txid: logger.info(f"[BUY ✓] https://solscan.io/tx/{txid}"); return True
        return False

    def real_sell(self, reason: str = "") -> bool:
        try:
            accounts = requests.post(RPC_URL, json={
                "jsonrpc": "2.0", "id": 1, "method": "getTokenAccountsByOwner",
                "params": [str(self.wallet.pubkey()), {"mint": self.real_addr}, {"encoding": "jsonParsed"}]
            }, timeout=10).json().get("result", {}).get("value", [])

            if not accounts: return False
            amount = int(accounts[0]["account"]["data"]["parsed"]["info"]["tokenAmount"]["amount"])
            if amount == 0: return False

            q  = self._quote(self.real_addr, SOL_MINT, amount)
            tx = self._swap_tx(q) if q else None
            if not tx: return False

            txid = self._sign_send(tx)
            if txid:
                exit_p = self._price(self.real_addr) or self.real_price
                pct    = (exit_p - self.real_price) / self.real_price * 100
                pnl    = BUY_AMOUNT_SOL * (pct / 100)
                hold   = (time.time() - self.real_time) / 60 if self.real_time else 0
                emoji  = "✅" if pnl >= 0 else "❌"
                logger.info(f"[SELL {emoji}] {self.real_symbol} | {pct:+.2f}% | {pnl:+.4f} SOL | {hold:.1f}m")
                logger.info(f"  TX: https://solscan.io/tx/{txid}")

                self.memory.record_trade(
                    token_address=self.real_addr, token_symbol=self.real_symbol,
                    entry_price=self.real_price, exit_price=exit_p,
                    hold_minutes=hold, exit_reason=reason,
                    ai_confidence=self.real_conf, ai_reason=self.real_reason,
                    market_data=self.real_mdata, pnl_sol=pnl
                )
                self.stats.record(pnl)
                self._reset_real()
                return True
        except Exception as e:
            logger.error(f"[SELL] {e}")
        return False

    # ── PAPER TRADE ───────────────────────────────────────────────────────
    def open_paper(self, addr, price, sym, conf, reason, mdata, target, source):
        pos = PaperPosition(addr, sym, price, conf, reason, mdata, target, source)
        self.paper_positions.append(pos)
        logger.info(
            f"[PAPER 📝] OPEN {sym} @ ${price:.8f} | "
            f"source={source} | conf={conf:.2f} | {reason}"
        )

    def monitor_paper(self):
        if not self.paper_positions:
            return
        closed = []
        for pos in self.paper_positions:
            curr = self._price(pos.token_address)
            if not curr:
                # Harga tidak bisa diambil — kemungkinan rugpull
                curr        = pos.entry_price * 0.4
                exit_reason = "PRICE_GONE (kemungkinan rugpull/delisted)"
            else:
                pos.update_peak(curr)
                exit_reason = pos.should_close(curr)

            if exit_reason:
                pct   = (curr - pos.entry_price) / pos.entry_price * 100
                pnl   = BUY_AMOUNT_SOL * (pct / 100)
                emoji = "📈" if pct >= 0 else "📉"
                logger.info(
                    f"[PAPER {emoji}] CLOSE {pos.token_symbol} | "
                    f"${pos.entry_price:.8f}→${curr:.8f} | "
                    f"{pct:+.2f}% | ~{pnl:+.4f} SOL | source={pos.source} | {exit_reason}"
                )
                self.memory.record_trade(
                    token_address=pos.token_address, token_symbol=pos.token_symbol,
                    entry_price=pos.entry_price, exit_price=curr,
                    hold_minutes=pos.hold_minutes, exit_reason="PAPER_"+exit_reason,
                    ai_confidence=pos.ai_confidence, ai_reason=pos.ai_reason,
                    market_data=pos.market_data, pnl_sol=pnl
                )
                closed.append(pos)

        for pos in closed:
            self.paper_positions.remove(pos)

    # ── REAL MONITOR ──────────────────────────────────────────────────────
    def monitor_real(self):
        curr = self._price(self.real_addr)
        if not curr:
            self.real_sell("Gagal ambil harga"); return

        pct  = (curr - self.real_price) / self.real_price * 100
        hold = (time.time() - self.real_time) / 60
        if curr > self.real_peak: self.real_peak = curr
        if pct >= TRAILING_STOP_ACTIVATION and not self.real_trailing:
            self.real_trailing = True
            logger.info(f"[MON] Trailing stop aktif @ ${curr:.8f}")
        drawdown = (curr - self.real_peak) / self.real_peak * 100

        logger.info(f"[MON] {self.real_symbol} | ${curr:.8f} | P&L={pct:+.2f}% | {hold:.1f}m")

        reason = None
        if pct >= PROFIT_TARGET_PCT:          reason = f"Profit target ({pct:+.2f}%)"
        elif pct <= STOP_LOSS_PCT:            reason = f"Stop loss ({pct:+.2f}%)"
        elif self.real_trailing and drawdown <= -TRAILING_STOP_PCT: reason = f"Trailing ({drawdown:.2f}%)"
        elif hold >= MAX_HOLD_TIME_MIN:       reason = f"Max hold ({hold:.1f}m)"
        elif self.real_target > 0 and curr >= self.real_target * 0.995 and pct > 0: reason = "AI target"
        if reason: self.real_sell(reason)

    # ── SCAN ──────────────────────────────────────────────────────────────
    def scan_and_decide(self):
        source_name, candidates = self.scanner.get_candidates()
        logger.info(f"[SCAN] Sumber: {source_name} | {len(candidates)} kandidat")

        if not candidates:
            logger.warning(f"[SCAN] Tidak ada kandidat dari {source_name}")
            return None

        for tk in candidates[:10]:  # cek top 10
            pred = self.engine.predict(tk["symbol"], tk["address"])

            rule_info = f" | rule={pred.get('rule_score', '?')}" if "rule_score" in pred else ""
            logger.info(
                f"[AI]  {tk['symbol']:12s} → {pred['action']:4s} | "
                f"conf={pred['confidence']:.2f} | src={pred.get('source','?')} | "
                f"{pred['reason']}{rule_info}"
            )

            if pred["action"] == "BUY" and pred["confidence"] >= (
                0.65 if pred.get("source") == "RULE" else PREDICTION_CONFIDENCE_THRESHOLD
            ):
                return (tk["address"], tk["price"], tk["symbol"],
                        pred["confidence"], pred["target_price"],
                        pred["market_data"], pred["reason"], pred.get("source", "AI"))

        return None

    # ── MAIN LOOP ─────────────────────────────────────────────────────────
    def run(self):
        logger.info("=" * 64)
        logger.info("  UMBRA HUNTER V11 — DIAGNOSTIC + RULE FALLBACK")
        logger.info(f"  Wallet  : {self.wallet.pubkey()}")
        logger.info(f"  Model   : {MODEL_NAME}")
        logger.info(f"  Log     : {log_filename}")
        logger.info(f"  Sumber  : BOOSTS → TRENDING → GAINERS (rotasi)")
        logger.info(f"  Fallback: Rule-based aktif setelah {RULE_MIN_CONFIDENCE_SKIP}x AI SKIP")
        logger.info("=" * 64)

        while True:
            try:
                self.stats.rollover()
                self.monitor_paper()   # selalu pantau paper positions

                bal       = self.get_sol_balance()
                real_mode = bal >= BUY_AMOUNT_SOL + MIN_SOL_BALANCE
                mode_str  = f"REAL ({bal:.4f} SOL)" if real_mode else f"PAPER ({bal:.4f} SOL)"
                logger.debug(f"[MODE] {mode_str} | paper_pos={len(self.paper_positions)} | ai_skips={self.engine.consecutive_skips}")

                # Monitor real position jika ada
                if self.real_addr:
                    self.monitor_real()
                    time.sleep(MONITOR_INTERVAL_SEC)
                    continue

                # Cek safety
                if real_mode:
                    safe, reason = self.stats.is_safe()
                    if not safe:
                        logger.info(f"[RISK] {reason}")
                        time.sleep(60)
                        continue

                # Batasi paper max 3 posisi aktif
                if not real_mode and len(self.paper_positions) >= 3:
                    logger.debug(f"[PAPER] Max 3 posisi aktif, tidak scan dulu")
                    time.sleep(SCAN_INTERVAL_SEC)
                    continue

                # Scan dan putuskan
                result = self.scan_and_decide()

                if result:
                    addr, price, sym, conf, target_p, mdata, ai_reason, source = result
                    if real_mode:
                        if self.real_buy(addr):
                            self.real_addr    = addr; self.real_price  = price
                            self.real_peak    = price; self.real_symbol = sym
                            self.real_time    = time.time(); self.real_conf = conf
                            self.real_target  = target_p; self.real_mdata = mdata
                            self.real_reason  = ai_reason; self.real_trailing = False
                            logger.info(f"[REAL] Posisi dibuka: {sym} @ ${price:.8f}")
                    else:
                        self.open_paper(addr, price, sym, conf, ai_reason, mdata, target_p, source)
                else:
                    logger.info(f"[SCAN] Tidak ada sinyal BUY | AI consecutive skips: {self.engine.consecutive_skips}")

                time.sleep(SCAN_INTERVAL_SEC)

            except KeyboardInterrupt:
                logger.info("[EXIT] Dihentikan manual.")
                if self.real_addr: self.real_sell("Manual exit")
                break
            except Exception as e:
                logger.critical(f"[CRASH] {e}", exc_info=True)
                time.sleep(30)


if __name__ == "__main__":
    bot = UmbraHunterV11()
    bot.run()