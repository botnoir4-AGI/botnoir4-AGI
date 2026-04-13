"""
╔══════════════════════════════════════════════════════════════════╗
║  UMBRA HUNTER V12 — FULL LEARNING EDITION                        ║
╠══════════════════════════════════════════════════════════════════╣
║  FIX dari V11:                                                   ║
║  [BS1] Context AI difix — LOSS = HINDARI, WIN = acuan BUY        ║
║  [BS2] Token repeat loss langsung blacklist setelah 3x           ║
║  [BS3] GAINERS endpoint diganti ke pair search yang valid        ║
║  [BS4] AI_TARGET hanya trigger jika profit >= 2% (bukan 0.3%)   ║
║  [NEW] Auto-export fine-tune data setiap 50 trade                ║
║  [NEW] Session report saat bot dihentikan                        ║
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
RPC_URL    = "https://api.mainnet-beta.solana.com"
SOL_MINT   = "So11111111111111111111111111111111111111112"
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")
OLLAMA_URL = os.getenv("OLLAMA_URL",   "http://localhost:11434/api/generate")

MIN_LIQUIDITY   = 8_000
MIN_VOLUME_24H  = 15_000
BUY_AMOUNT_SOL  = 0.05
MIN_SOL_BALANCE = 0.02

PROFIT_TARGET_PCT        = 4.0
STOP_LOSS_PCT            = -5.0
TRAILING_STOP_ACTIVATION = 2.0
TRAILING_STOP_PCT        = 1.5

# [FIX BS4] AI_TARGET hanya jika profit sudah cukup berarti
AI_TARGET_MIN_PROFIT_PCT = 2.0

PAPER_HOLD_MINUTES = 15

PREDICTION_CONFIDENCE_THRESHOLD = 0.78
AI_RETRY_COUNT  = 2
AI_TIMEOUT_SEC  = 25

RULE_BASED_FALLBACK      = True
RULE_SCORE_THRESHOLD     = 0.65
RULE_SKIP_THRESHOLD      = 5

MAX_DAILY_LOSS_SOL       = 0.2
MAX_TRADES_PER_DAY       = 15
CONSECUTIVE_LOSS_LIMIT   = 3
COOLDOWN_AFTER_LOSS_MIN  = 30

SCAN_INTERVAL_SEC        = 15
MONITOR_INTERVAL_SEC     = 5
MAX_HOLD_TIME_MIN        = 20

# Auto-export fine-tune data setiap N trade
FINETUNE_EXPORT_EVERY    = 50

# ─────────────────────────────────────────────
#  LOGGING
# ─────────────────────────────────────────────
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
log_file = LOG_DIR / f"umbra_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

_fmt = logging.Formatter('%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%H:%M:%S')
_fh  = logging.FileHandler(log_file, encoding='utf-8')
_ch  = logging.StreamHandler()
_fh.setFormatter(_fmt); _ch.setFormatter(_fmt)

logger = logging.getLogger("UmbraV12")
logger.setLevel(logging.DEBUG)
logger.addHandler(_fh); logger.addHandler(_ch)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Origin": "https://jup.ag", "Referer": "https://jup.ag/",
}

def sf(v, d=0.0):
    try:    return float(v) if v is not None else d
    except: return d

# ─────────────────────────────────────────────
#  DNS BYPASS
# ─────────────────────────────────────────────
def _jup_ip():
    try:
        r = requests.get("https://dns.google/resolve?name=quote-api.jup.ag&type=A", timeout=5)
        a = r.json().get("Answer")
        if a: return a[0]["data"]
    except: pass
    return "172.67.163.220"

_DNS = {"quote-api.jup.ag": _jup_ip()}
_orig = socket.getaddrinfo
def _dns(*a, **k): return _orig(_DNS.get(a[0], a[0]), *a[1:], **k)
socket.getaddrinfo = _dns

# ─────────────────────────────────────────────
#  DAILY STATS
# ─────────────────────────────────────────────
class DailyStats:
    def __init__(self): self.reset()

    def reset(self):
        self.date   = datetime.now().date()
        self.trades = self.wins = self.losses = 0
        self.pnl    = 0.0
        self.cons_loss = 0
        self.cooldown  = None

    def rollover(self):
        if datetime.now().date() != self.date:
            logger.info(f"[DAILY] {self.date}: {self.trades}T W{self.wins} L{self.losses} P&L{self.pnl:+.4f}SOL")
            self.reset()

    def record(self, pnl):
        self.trades += 1; self.pnl += pnl
        if pnl >= 0: self.wins += 1; self.cons_loss = 0
        else:
            self.losses += 1; self.cons_loss += 1
            if self.cons_loss >= CONSECUTIVE_LOSS_LIMIT:
                self.cooldown = datetime.now() + timedelta(minutes=COOLDOWN_AFTER_LOSS_MIN)
                logger.warning(f"[RISK] Cooldown s/d {self.cooldown.strftime('%H:%M')}")

    def is_safe(self):
        self.rollover()
        if self.cooldown and datetime.now() < self.cooldown:
            return False, f"Cooldown {int((self.cooldown-datetime.now()).seconds/60)}m"
        if self.pnl <= -MAX_DAILY_LOSS_SOL: return False, "Daily loss limit"
        if self.trades >= MAX_TRADES_PER_DAY: return False, "Max trade/hari"
        return True, "OK"

# ─────────────────────────────────────────────
#  PAPER POSITION
# ─────────────────────────────────────────────
class PaperPos:
    def __init__(self, addr, sym, price, conf, reason, mdata, target, source):
        self.token_address = addr
        self.token_symbol  = sym
        self.entry_price   = price
        self.ai_confidence = conf
        self.ai_reason     = reason
        self.market_data   = mdata
        self.target_price  = target
        self.source        = source
        self.t0            = time.time()
        self.peak          = price
        self.trailing_on   = False

    @property
    def hold_min(self): return (time.time() - self.t0) / 60

    def update_peak(self, p):
        if p > self.peak: self.peak = p

    def should_close(self, curr):
        pct = (curr - self.entry_price) / self.entry_price * 100
        if not self.trailing_on and pct >= TRAILING_STOP_ACTIVATION:
            self.trailing_on = True
        dd = (curr - self.peak) / self.peak * 100
        if pct >= PROFIT_TARGET_PCT: return f"TARGET ({pct:+.2f}%)"
        if pct <= STOP_LOSS_PCT:     return f"STOPLOSS ({pct:+.2f}%)"
        if self.trailing_on and dd <= -TRAILING_STOP_PCT: return f"TRAILING ({dd:.2f}%)"
        if self.hold_min >= PAPER_HOLD_MINUTES: return f"TIMEOUT ({self.hold_min:.1f}m)"
        # [FIX BS4] AI_TARGET hanya jika profit sudah >= 2%
        if (self.target_price > 0 and curr >= self.target_price * 0.995
                and pct >= AI_TARGET_MIN_PROFIT_PCT):
            return "AI_TARGET"
        return None

# ─────────────────────────────────────────────
#  RULE SCORER
# ─────────────────────────────────────────────
class RuleScorer:
    def score(self, d) -> Tuple[float, str]:
        s, r = 0.0, []
        ratio = d.get("buy_sell_ratio", 1)
        if ratio >= 3.0:   s += 0.25; r.append(f"ratio={ratio:.1f}🔥")
        elif ratio >= 2.0: s += 0.15; r.append(f"ratio={ratio:.1f}✓")
        elif ratio >= 1.5: s += 0.08; r.append(f"ratio={ratio:.1f}")
        else:              r.append(f"ratio={ratio:.1f}✗")

        vacc = d.get("vol_acceleration", 1)
        if vacc >= 3.0:   s += 0.25; r.append(f"vacc={vacc:.1f}x🔥")
        elif vacc >= 2.0: s += 0.15; r.append(f"vacc={vacc:.1f}x✓")
        elif vacc >= 1.5: s += 0.08; r.append(f"vacc={vacc:.1f}x")
        else:             r.append(f"vacc={vacc:.1f}x✗")

        m5 = d.get("change_m5", 0)
        if 2.0 <= m5 <= 8.0:    s += 0.20; r.append(f"m5={m5:+.1f}%✓")
        elif 0.5 <= m5 <= 12.0: s += 0.10; r.append(f"m5={m5:+.1f}%")
        elif m5 > 12.0:          r.append(f"m5={m5:+.1f}% PUMP⚠️")
        else:                    r.append(f"m5={m5:+.1f}%✗")

        h1 = d.get("change_h1", 0)
        if h1 >= 5.0:    s += 0.15; r.append(f"h1={h1:+.1f}%🔥")
        elif h1 >= 0.0:  s += 0.08; r.append(f"h1={h1:+.1f}%✓")
        else:            r.append(f"h1={h1:+.1f}%✗")

        age = d.get("pair_age_h", 0)
        if 3.0 <= age <= 48.0:  s += 0.15; r.append(f"age={age:.1f}h✓")
        elif age >= 2.0:        s += 0.08; r.append(f"age={age:.1f}h")
        elif age < 1.0:         s -= 0.10; r.append(f"age={age:.1f}h⚠️")

        return round(s, 2), " | ".join(r)

# ─────────────────────────────────────────────
#  MULTI-SOURCE SCANNER
# ─────────────────────────────────────────────
class MarketScanner:
    def __init__(self):
        self._idx = 0
        self._sources = [
            ("BOOSTS",   self._boosts),
            ("TRENDING", self._trending),
            ("NEW_PAIRS",self._new_pairs),   # [FIX BS3] ganti GAINERS dengan new pairs
        ]

    def _boosts(self):
        r = requests.get("https://api.dexscreener.com/token-boosts/top/v1",
                         headers=HEADERS, timeout=10)
        raw = r.json()
        if not isinstance(raw, list): raw = raw.get("data", [])
        return [x.get("tokenAddress") for x in raw[:40] if x.get("tokenAddress")]

    def _trending(self):
        r = requests.get("https://api.dexscreener.com/token-boosts/latest/v1",
                         headers=HEADERS, timeout=10)
        raw = r.json()
        if not isinstance(raw, list): raw = raw.get("data", [])
        return [x.get("tokenAddress") for x in raw[:40] if x.get("tokenAddress")]

    def _new_pairs(self):
        """
        [FIX BS3] Pair Solana yang baru listing — sumber token segar.
        Endpoint ini mengembalikan pair terbaru, bukan search umum.
        """
        addrs = []
        for query in ["SOL", "USDC"]:
            try:
                r = requests.get(
                    f"https://api.dexscreener.com/latest/dex/search?q={query}",
                    headers=HEADERS, timeout=8
                )
                pairs = r.json().get("pairs", [])
                sol   = [p for p in pairs if p.get("chainId") == "solana"]
                # Sort by volume 24h — ambil yang aktif
                sol.sort(key=lambda p: sf(p.get("volume", {}).get("h24")), reverse=True)
                for p in sol[:20]:
                    a = p.get("baseToken", {}).get("address")
                    if a and a not in addrs: addrs.append(a)
            except: pass
        return addrs[:40]

    def get_candidates(self):
        name, fn = self._sources[self._idx]
        self._idx = (self._idx + 1) % len(self._sources)
        try:
            addresses = fn()
        except Exception as e:
            logger.warning(f"[SCAN] Sumber {name} gagal: {e}")
            try: addresses = self._boosts()
            except: return name, []

        candidates = []
        seen       = set()
        for addr in addresses:
            if addr in seen: continue
            seen.add(addr)
            try:
                pairs = requests.get(
                    f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                    headers=HEADERS, timeout=6
                ).json().get("pairs")
                if not pairs: continue
                pair = max(pairs, key=lambda p: sf(p.get("liquidity", {}).get("usd")))
                if pair.get("chainId") != "solana": continue
                liq  = sf(pair.get("liquidity", {}).get("usd"))
                vol  = sf(pair.get("volume",    {}).get("h24"))
                px   = sf(pair.get("priceUsd"))
                sym  = pair.get("baseToken", {}).get("symbol", "?")
                if liq >= MIN_LIQUIDITY and vol >= MIN_VOLUME_24H and px > 0:
                    candidates.append({"address": addr, "price": px,
                                       "symbol": sym, "volume_24h": vol})
            except: continue

        candidates.sort(key=lambda x: x["volume_24h"], reverse=True)
        return name, candidates

# ─────────────────────────────────────────────
#  PREDICTION ENGINE
# ─────────────────────────────────────────────
class PredictionEngine:
    def __init__(self, model_name, ollama_url, memory: TradeMemory):
        self.model_name  = model_name
        self.ollama_url  = ollama_url
        self.memory      = memory
        self.cons_skips  = 0
        self.rule        = RuleScorer()
        logger.info(f"[AI] Engine siap | {model_name}")

    def get_market_data(self, addr):
        try:
            r = requests.get(f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                              headers=HEADERS, timeout=10)
            r.raise_for_status()
            pairs = r.json().get("pairs")
            if not pairs: return None

            pair   = max(pairs, key=lambda p: sf(p.get("liquidity", {}).get("usd")))
            pc     = pair.get("priceChange", {}) or {}
            vol    = pair.get("volume",      {}) or {}
            txm5   = pair.get("txns", {}).get("m5", {}) or {}
            created = pair.get("pairCreatedAt")
            vm5 = sf(vol.get("m5")); vh1 = sf(vol.get("h1"))
            bm5 = sf(txm5.get("buys"), 0); sm5 = sf(txm5.get("sells"), 1)

            return {
                "price"           : sf(pair.get("priceUsd")),
                "liquidity"       : sf(pair.get("liquidity", {}).get("usd")),
                "volume_m5"       : vm5,
                "volume_h1"       : vh1,
                "volume_h6"       : sf(vol.get("h6")),
                "volume_24h"      : sf(vol.get("h24")),
                "change_m5"       : sf(pc.get("m5")),
                "change_h1"       : sf(pc.get("h1")),
                "change_h6"       : sf(pc.get("h6")),
                "change_h24"      : sf(pc.get("h24")),
                "buy_sell_ratio"  : bm5 / max(sm5, 1),
                "vol_acceleration": (vm5 * 12) / max(vh1, 0.001),
                "pair_age_h"      : (time.time() - created/1000)/3600 if created else 999.0,
                "fdv"             : sf(pair.get("fdv")),
                "market_cap"      : sf(pair.get("marketCap")),
                "txns_m5_buy"     : int(bm5),
                "txns_m5_sell"    : int(sm5),
            }
        except Exception as e:
            logger.error(f"[AI] market_data: {e}")
            return None

    def predict(self, sym, addr):
        SKIP = lambda r: {"action":"SKIP","confidence":0.0,"reason":r,
                          "target_price":0.0,"market_data":{},"source":"AI"}

        danger, why = self.memory.is_dangerous(addr)
        if danger: return SKIP(f"Blacklisted: {why}")

        data = self.get_market_data(addr)
        if not data:       return SKIP("Gagal ambil data")
        if data["pair_age_h"] < 1.0:  return SKIP("Token < 1 jam")
        if data["liquidity"] < MIN_LIQUIDITY: return SKIP("Likuiditas rendah")
        if data["change_m5"] <= -8.0: return SKIP(f"Jatuh tajam m5={data['change_m5']:.1f}%")

        rule_score, rule_detail = self.rule.score(data)
        logger.debug(f"[RULE] {sym}: {rule_score:.2f} | {rule_detail}")

        ai = self._call_ai(sym, addr, data)

        if ai["action"] == "BUY":
            self.cons_skips = 0
            return {**ai, "source": "AI", "market_data": data}

        self.cons_skips += 1

        # Fallback rule setelah N skip berturut
        if RULE_BASED_FALLBACK and self.cons_skips >= RULE_SKIP_THRESHOLD and rule_score >= RULE_SCORE_THRESHOLD:
            logger.info(f"[RULE 🎯] {sym}: {self.cons_skips}x AI SKIP → rule {rule_score:.2f}")
            self.cons_skips = 0
            return {
                "action": "BUY", "confidence": rule_score,
                "reason": f"Rule fallback: {rule_detail}",
                "target_price": data["price"] * (1 + PROFIT_TARGET_PCT/100),
                "market_data": data, "source": "RULE",
            }

        return {**SKIP(ai["reason"]), "market_data": data, "rule_score": rule_score}

    def _call_ai(self, sym, addr, data):
        SKIP = lambda r: {"action":"SKIP","confidence":0.0,"reason":r,"target_price":0.0}

        total = self.memory.count_trades()
        mem   = self.memory.get_context_for_ai(addr, data) + "\n\n" if total >= 5 else ""

        prompt = (
            f"{mem}"
            f"Analisis token Solana {sym}:\n"
            f"Price: ${data['price']:.10f} | Liq: ${data['liquidity']:,.0f}\n"
            f"Vol 5m/1h/24h: ${data['volume_m5']:,.0f}/${data['volume_h1']:,.0f}/${data['volume_24h']:,.0f}\n"
            f"Change 5m/1h/24h: {data['change_m5']:+.2f}%/{data['change_h1']:+.2f}%/{data['change_h24']:+.2f}%\n"
            f"Buy/Sell ratio: {data['buy_sell_ratio']:.2f} | Vol accel: {data['vol_acceleration']:.2f}x\n"
            f"Pair age: {data['pair_age_h']:.1f} jam\n\n"
            f"INSTRUKSI PENTING:\n"
            f"- Jika ada KONDISI YANG TERBUKTI PROFIT di atas dan kondisi saat ini cocok → BUY\n"
            f"- Jika ada KONDISI YANG TERBUKTI RUGI di atas dan kondisi saat ini mirip → SKIP\n"
            f"- Jika tidak ada data historis → gunakan analisis teknikal (momentum, volume)\n"
            f"Prediksi naik >= {PROFIT_TARGET_PCT}% dalam 15 menit?\n"
            f"Jawab HANYA JSON:\n"
            '{"action":"BUY","prediction_confidence":0.85,"reason":"singkat","target_price_usd":0.0}\n'
            'atau\n'
            '{"action":"SKIP","prediction_confidence":0.90,"reason":"singkat","target_price_usd":0.0}'
        )

        for attempt in range(1, AI_RETRY_COUNT + 1):
            try:
                r = requests.post(self.ollama_url, json={
                    "model": self.model_name, "prompt": prompt,
                    "stream": False, "options": {"temperature": 0.1}
                }, timeout=AI_TIMEOUT_SEC)
                r.raise_for_status()
                text = r.json().get("response", "")
                m    = re.search(r'\{[^{}]+\}', text, re.DOTALL)
                if not m: raise ValueError(f"No JSON: {text[:80]}")
                d = json.loads(m.group(0))
                return {
                    "action"      : str(d.get("action","SKIP")).upper(),
                    "confidence"  : sf(d.get("prediction_confidence"), 0.0),
                    "reason"      : str(d.get("reason","N/A")),
                    "target_price": sf(d.get("target_price_usd"), 0.0),
                }
            except Exception as e:
                logger.warning(f"[AI] attempt {attempt}: {e}")
                time.sleep(2)

        return SKIP("AI timeout")

# ─────────────────────────────────────────────
#  MAIN BOT
# ─────────────────────────────────────────────
class UmbraHunterV12:
    def __init__(self):
        if not PRIVATE_KEY_STRING:
            logger.fatal("Set: set SOLANA_PRIVATE_KEY=key  (Windows)\n"
                         "     export SOLANA_PRIVATE_KEY=key  (Linux)")
            sys.exit(1)
        try:
            self.wallet = Keypair.from_bytes(base58.b58decode(PRIVATE_KEY_STRING))
            logger.info(f"[WALLET] {str(self.wallet.pubkey())[:8]}...{str(self.wallet.pubkey())[-6:]}")
        except Exception as e:
            logger.fatal(f"Private key tidak valid: {e}"); sys.exit(1)

        self.client   = Client(RPC_URL)
        self.memory   = TradeMemory()
        self.engine   = PredictionEngine(MODEL_NAME, OLLAMA_URL, self.memory)
        self.scanner  = MarketScanner()
        self.stats    = DailyStats()
        self.papers   : list[PaperPos] = []
        self._next_export = FINETUNE_EXPORT_EVERY
        self._session_start = time.time()
        self._session_trades = 0
        self._reset_real()
        self.memory.print_summary()

    def _reset_real(self):
        self.r_addr = self.r_sym = self.r_reason = None
        self.r_price = self.r_peak = self.r_conf = self.r_target = 0.0
        self.r_time  = None; self.r_trail = False; self.r_mdata = {}

    # ─── UTILS ───────────────────────────────────────────────────────────

    def sol_bal(self):
        try:    return self.client.get_balance(self.wallet.pubkey()).value / 1e9
        except: return 0.0

    def _price(self, addr):
        try:
            p = requests.get(f"https://api.dexscreener.com/latest/dex/tokens/{addr}",
                              headers=HEADERS, timeout=6).json().get("pairs")
            return sf(p[0].get("priceUsd")) if p else None
        except: return None

    def _sign(self, tx64):
        try:
            raw  = base58.b58decode(tx64)
            txn  = VersionedTransaction.from_bytes(raw)
            sig  = self.wallet.sign_message(to_bytes_versioned(txn.message))
            stxn = VersionedTransaction.populate(txn.message, [sig])
            return str(self.client.send_raw_transaction(
                bytes(stxn), opts=TxOpts(skip_preflight=False, preflight_commitment="confirmed")
            ).value)
        except Exception as e: logger.error(f"[TX] {e}"); return None

    def _quote(self, im, om, amt):
        try:
            q = requests.get(
                f"https://quote-api.jup.ag/v6/quote?inputMint={im}&outputMint={om}&amount={amt}&slippageBps=250",
                headers=HEADERS, timeout=12).json()
            return None if "error" in q else q
        except: return None

    def _swap(self, q):
        try:
            r = requests.post("https://quote-api.jup.ag/v6/swap", json={
                "quoteResponse": q, "userPublicKey": str(self.wallet.pubkey()),
                "wrapAndUnwrapSol": True, "dynamicComputeUnitLimit": True,
                "prioritizationFeeLamports": 1000
            }, headers=HEADERS, timeout=12).json()
            return None if "error" in r else r.get("swapTransaction")
        except: return None

    # ─── REAL BUY/SELL ───────────────────────────────────────────────────

    def real_buy(self, addr):
        q  = self._quote(SOL_MINT, addr, int(BUY_AMOUNT_SOL * 1e9))
        tx = self._swap(q) if q else None
        if not tx: return False
        txid = self._sign(tx)
        if txid: logger.info(f"[BUY ✓] https://solscan.io/tx/{txid}"); return True
        return False

    def real_sell(self, reason=""):
        try:
            accs = requests.post(RPC_URL, json={
                "jsonrpc":"2.0","id":1,"method":"getTokenAccountsByOwner",
                "params":[str(self.wallet.pubkey()),{"mint":self.r_addr},{"encoding":"jsonParsed"}]
            }, timeout=10).json().get("result",{}).get("value",[])
            if not accs: return False
            amt = int(accs[0]["account"]["data"]["parsed"]["info"]["tokenAmount"]["amount"])
            if not amt: return False
            q  = self._quote(self.r_addr, SOL_MINT, amt)
            tx = self._swap(q) if q else None
            if not tx: return False
            txid = self._sign(tx)
            if txid:
                ep   = self._price(self.r_addr) or self.r_price
                pct  = (ep - self.r_price) / self.r_price * 100
                pnl  = BUY_AMOUNT_SOL * (pct/100)
                hold = (time.time() - self.r_time) / 60 if self.r_time else 0
                e    = "✅" if pnl >= 0 else "❌"
                logger.info(f"[SELL {e}] {self.r_sym} | {pct:+.2f}% | {pnl:+.4f}SOL | {hold:.1f}m")
                logger.info(f"  https://solscan.io/tx/{txid}")
                self.memory.record_trade(
                    self.r_addr, self.r_sym, self.r_price, ep, hold, reason,
                    self.r_conf, self.r_reason, self.r_mdata, pnl, is_paper=False
                )
                self.stats.record(pnl); self._session_trades += 1
                self._reset_real(); self._check_export()
                return True
        except Exception as e: logger.error(f"[SELL] {e}")
        return False

    # ─── PAPER TRADING ───────────────────────────────────────────────────

    def open_paper(self, addr, price, sym, conf, reason, mdata, target, source):
        pos = PaperPos(addr, sym, price, conf, reason, mdata, target, source)
        self.papers.append(pos)
        logger.info(f"[PAPER 📝] OPEN {sym} @ ${price:.8f} | {source} | conf={conf:.2f} | {reason}")

    def monitor_papers(self):
        closed = []
        for pos in self.papers:
            curr = self._price(pos.token_address)
            if not curr:
                curr   = pos.entry_price * 0.4
                reason = "PRICE_GONE (rugpull/delisted)"
            else:
                pos.update_peak(curr)
                reason = pos.should_close(curr)

            if reason:
                pct  = (curr - pos.entry_price) / pos.entry_price * 100
                pnl  = BUY_AMOUNT_SOL * (pct/100)
                e    = "📈" if pct >= 0 else "📉"
                logger.info(
                    f"[PAPER {e}] CLOSE {pos.token_symbol} | "
                    f"${pos.entry_price:.8f}→${curr:.8f} | {pct:+.2f}% | "
                    f"~{pnl:+.4f}SOL | {pos.source} | {reason}"
                )
                self.memory.record_trade(
                    pos.token_address, pos.token_symbol,
                    pos.entry_price, curr, pos.hold_min,
                    "PAPER_"+reason, pos.ai_confidence, pos.ai_reason,
                    pos.market_data, pnl, is_paper=True
                )
                self._session_trades += 1
                closed.append(pos)

        for pos in closed: self.papers.remove(pos)
        if closed: self._check_export()

    def _check_export(self):
        """Auto-export fine-tune data setiap N trade."""
        total = self.memory.count_trades()
        if total >= self._next_export:
            logger.info(f"[FINETUNE] Auto-export dipicu ({total} trade)...")
            n = self.memory.export_finetune_data(min_trades=20)
            if n: logger.info(f"[FINETUNE] ✅ {n} sampel tersimpan di memory/finetune_data.jsonl")
            self._next_export = total + FINETUNE_EXPORT_EVERY

    # ─── REAL MONITOR ────────────────────────────────────────────────────

    def monitor_real(self):
        curr = self._price(self.r_addr)
        if not curr: self.real_sell("Gagal ambil harga"); return
        pct  = (curr - self.r_price) / self.r_price * 100
        hold = (time.time() - self.r_time) / 60
        if curr > self.r_peak: self.r_peak = curr
        if pct >= TRAILING_STOP_ACTIVATION and not self.r_trail:
            self.r_trail = True
        dd = (curr - self.r_peak) / self.r_peak * 100
        logger.info(f"[MON] {self.r_sym} | ${curr:.8f} | {pct:+.2f}% | {hold:.1f}m")
        reason = None
        if pct >= PROFIT_TARGET_PCT: reason = f"Target ({pct:+.2f}%)"
        elif pct <= STOP_LOSS_PCT:   reason = f"StopLoss ({pct:+.2f}%)"
        elif self.r_trail and dd <= -TRAILING_STOP_PCT: reason = f"Trailing ({dd:.2f}%)"
        elif hold >= MAX_HOLD_TIME_MIN: reason = f"MaxHold ({hold:.1f}m)"
        elif (self.r_target > 0 and curr >= self.r_target*0.995
              and pct >= AI_TARGET_MIN_PROFIT_PCT): reason = "AI_TARGET"
        if reason: self.real_sell(reason)

    # ─── SCAN ────────────────────────────────────────────────────────────

    def scan(self):
        src, candidates = self.scanner.get_candidates()
        logger.info(f"[SCAN] {src} | {len(candidates)} kandidat")
        if not candidates:
            logger.warning(f"[SCAN] Tidak ada kandidat dari {src}")
            return None

        for tk in candidates[:10]:
            pred = self.engine.predict(tk["symbol"], tk["address"])
            ri   = f" | rule={pred.get('rule_score','?')}" if "rule_score" in pred else ""
            logger.info(
                f"[AI]  {tk['symbol']:12s} → {pred['action']:4s} | "
                f"conf={pred['confidence']:.2f} | {pred.get('source','?')} | "
                f"{pred['reason']}{ri}"
            )
            thr = 0.65 if pred.get("source") == "RULE" else PREDICTION_CONFIDENCE_THRESHOLD
            if pred["action"] == "BUY" and pred["confidence"] >= thr:
                return (tk["address"], tk["price"], tk["symbol"],
                        pred["confidence"], pred["target_price"],
                        pred["market_data"], pred["reason"], pred.get("source","AI"))
        return None

    # ─── SESSION REPORT ──────────────────────────────────────────────────

    def _session_report(self):
        dur = (time.time() - self._session_start) / 3600
        logger.info("╔══════════════════════════════════════════╗")
        logger.info("║          SESSION REPORT                  ║")
        logger.info(f"║  Durasi        : {dur:.1f} jam{'':>20}║")
        logger.info(f"║  Trade sesi ini: {self._session_trades:<26}║")
        logger.info(f"║  Paper pos aktif: {len(self.papers):<25}║")
        logger.info("╚══════════════════════════════════════════╝")
        self.memory.print_summary()
        # Export final saat keluar
        n = self.memory.export_finetune_data(min_trades=10)
        if n: logger.info(f"[FINETUNE] Data tersimpan: memory/finetune_data.jsonl ({n} sampel)")

    # ─── MAIN LOOP ───────────────────────────────────────────────────────

    def run(self):
        logger.info("=" * 66)
        logger.info("  UMBRA HUNTER V12 — FULL LEARNING EDITION")
        logger.info(f"  Wallet : {self.wallet.pubkey()}")
        logger.info(f"  Model  : {MODEL_NAME}")
        logger.info(f"  Log    : {log_file}")
        logger.info(f"  Memory : memory/trade_memory.db")
        logger.info(f"  Export : setiap {FINETUNE_EXPORT_EVERY} trade → memory/finetune_data.jsonl")
        logger.info("=" * 66)

        while True:
            try:
                self.stats.rollover()
                self.monitor_papers()

                bal       = self.sol_bal()
                real_mode = bal >= BUY_AMOUNT_SOL + MIN_SOL_BALANCE
                logger.debug(
                    f"[MODE] {'REAL' if real_mode else 'PAPER'} ({bal:.4f}SOL) | "
                    f"papers={len(self.papers)} | skips={self.engine.cons_skips}"
                )

                if self.r_addr:
                    self.monitor_real()
                    time.sleep(MONITOR_INTERVAL_SEC)
                    continue

                if real_mode:
                    safe, reason = self.stats.is_safe()
                    if not safe:
                        logger.info(f"[RISK] {reason}"); time.sleep(60); continue

                if not real_mode and len(self.papers) >= 3:
                    time.sleep(SCAN_INTERVAL_SEC); continue

                result = self.scan()
                if result:
                    addr, price, sym, conf, tgt, mdata, reason, src = result
                    if real_mode:
                        if self.real_buy(addr):
                            self.r_addr = addr; self.r_price = price
                            self.r_peak = price; self.r_sym   = sym
                            self.r_time = time.time(); self.r_conf = conf
                            self.r_target = tgt; self.r_mdata = mdata
                            self.r_reason = reason; self.r_trail = False
                            logger.info(f"[REAL] Posisi: {sym} @ ${price:.8f}")
                    else:
                        self.open_paper(addr, price, sym, conf, reason, mdata, tgt, src)
                else:
                    logger.info(f"[SCAN] Tidak ada sinyal | skips={self.engine.cons_skips}")

                time.sleep(SCAN_INTERVAL_SEC)

            except KeyboardInterrupt:
                logger.info("[EXIT] Dihentikan.")
                if self.r_addr: self.real_sell("Manual exit")
                self._session_report()
                break
            except Exception as e:
                logger.critical(f"[CRASH] {e}", exc_info=True)
                time.sleep(30)


if __name__ == "__main__":
    UmbraHunterV12().run()
