import asyncio, aiohttp, base58, logging, sys, socket, json, traceback, re
import websockets
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction
from solders.message import to_bytes_versioned
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts, TokenAccountOpts

# ─────────────────────────────────────────────
#  ARSITEKTUR FINALITAS: THE MONOLITH (V33)
#  Upgrade: Raydium WebSocket + Dual-Mode Hunting
# ─────────────────────────────────────────────
OLLAMA_URL     = "http://localhost:11434/v1/chat/completions"
HELIUS_API_KEY = "02781f66-f63f-4846-a6bc-4f012c85e6d8"
RPC_URL        = f"https://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"
WS_URL         = f"wss://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"
PK_STR         = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"

# Raydium & Pump.fun program IDs
RAYDIUM_AMM    = "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"
PUMPFUN        = "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ35MKDMgPXkNz"

BUY_AMT        = 0.05
PRIORITY_FEE   = 10000000   # 0.01 SOL
SLIPPAGE_BUY   = 2000       # 20%
SLIPPAGE_SELL  = 5000       # 50%
TP_TARGET      = 20         # +20%
SL_TARGET      = -10        # -10%
RUGCHECK_LIMIT = 1000       # FIX: naikkan dari 500 → 1000

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("UMBRA_V33")


class UmbraMonolith:
    def __init__(self):
        self.wallet      = Keypair.from_bytes(base58.b58decode(PK_STR))
        self.pubkey      = str(self.wallet.pubkey())
        self.token       = None
        self.entry_price = 0.0
        self.blacklist   = set()
        self.ws_queue    = asyncio.Queue()  # Antrean token dari WebSocket
        logger.info(f"⚡ V33 MONOLITH ONLINE. Wallet: {self.pubkey[:8]}...")

    # ── UTILS ─────────────────────────────────────────────────────────

    async def fetch(self, session, url, method="GET", json_data=None, timeout=6):
        try:
            async with session.request(method, url, json=json_data, timeout=timeout) as r:
                if r.status in [200, 201]:
                    return await r.json()
                return None
        except:
            return None

    # ── FASE 0: WEBSOCKET RAYDIUM (Deteksi Pool Baru Real-Time) ───────

    async def ws_listener(self):
        """
        Subscribe ke Solana logs secara real-time.
        Setiap pool baru Raydium/Pumpfun → masuk ws_queue.
        Ini JAUH lebih cepat dari polling DexScreener.
        """
        subscribe_msg = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "logsSubscribe",
            "params": [
                {"mentions": [RAYDIUM_AMM]},
                {"commitment": "processed"}
            ]
        })

        while True:
            try:
                async with websockets.connect(WS_URL, ping_interval=20) as ws:
                    await ws.send(subscribe_msg)
                    logger.info("🔌 [WS] Raydium listener aktif.")
                    async for msg in ws:
                        try:
                            data = json.loads(msg)
                            logs = data.get('params', {}).get('result', {}).get('value', {}).get('logs', [])
                            # Cari mint address dari log — biasanya ada di "initialize2" instruction
                            for log in logs:
                                if 'initialize2' in log or 'InitializeInstruction2' in log:
                                    # Ambil signature untuk di-parse lebih lanjut
                                    sig = data['params']['result']['value'].get('signature', '')
                                    if sig:
                                        await self.ws_queue.put(('sig', sig))
                                        break
                        except:
                            continue
            except Exception as e:
                logger.error(f"🔌 [WS ERROR] {e}. Reconnect dalam 5 detik...")
                await asyncio.sleep(5)

    async def resolve_mint_from_sig(self, session, sig):
        """Parse signature Raydium untuk ekstrak mint address token baru."""
        try:
            payload = {
                "jsonrpc": "2.0", "id": 1,
                "method": "getTransaction",
                "params": [sig, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0}]
            }
            res = await self.fetch(session, RPC_URL, "POST", payload, timeout=10)
            if not res or not res.get('result'):
                return None

            # Cari mint di postTokenBalances yang bukan SOL
            balances = res['result'].get('meta', {}).get('postTokenBalances', [])
            for b in balances:
                mint = b.get('mint', '')
                if mint and mint != 'So11111111111111111111111111111111111111112':
                    return mint
            return None
        except:
            return None

    # ── FASE 1: FORENSIK ON-CHAIN ─────────────────────────────────────

    async def rug_check(self, session, mint):
        res = await self.fetch(session, f"https://api.rugcheck.xyz/v1/tokens/{mint}/report/summary")
        if not res:
            return False
        score = res.get('score', 99999)
        if score > RUGCHECK_LIMIT:
            logger.warning(f"⚠️ [RUGCHECK] Skor {score} > {RUGCHECK_LIMIT}. Skip {mint[:6]}.")
            return False
        logger.info(f"✅ [RUGCHECK] Skor {score}. Lanjut.")
        return True

    async def analyze_whales(self, session, mint):
        try:
            payload = {
                "jsonrpc": "2.0", "id": 1,
                "method": "getTokenLargestAccounts",
                "params": [mint]
            }
            res = await self.fetch(session, RPC_URL, "POST", payload)
            if not res or 'result' not in res or not res['result']['value']:
                return False

            holders   = res['result']['value']
            top_3_amt = sum(h.get('uiAmount', 0) or 0 for h in holders[:3])

            if top_3_amt > 400_000_000:
                logger.warning(f"🐳 [WHALE] Top 3 pegang {top_3_amt:,.0f}. Skip.")
                return False
            return True
        except Exception as e:
            logger.error(f"💀 [WHALE ERROR] {e}")
            return False

    async def ask_ai(self, session, pair):
        try:
            prompt = (
                f"Koin: {pair['baseToken']['symbol']} | "
                f"Liq: ${pair.get('liquidity', {}).get('usd', 0)} | "
                f"Vol1h: ${pair.get('volume', {}).get('h1', 0)} | "
                f"Makers1h: {pair.get('makers', {}).get('h1', 0)}\n"
                "Short-term pump? Jawab HANYA JSON: {\"action\": \"BUY\"} atau {\"action\": \"SKIP\"}"
            )
            payload = {
                "model": "gemini-1.5-flash",
                "messages": [{"role": "user", "content": prompt}],
                "stream": False
            }
            res = await self.fetch(session, OLLAMA_URL, "POST", payload, timeout=8)
            if res and 'choices' in res:
                content = res['choices'][0]['message']['content']
                return "BUY" in content.upper()
            return False
        except Exception as e:
            logger.error(f"🧠 [AI ERROR] {e}")
            return False

    # ── FASE 2: EKSEKUSI ──────────────────────────────────────────────

    async def _swap(self, session, client, input_mint, output_mint, amount, slippage, label):
        """Helper swap universal (buy & sell)."""
        try:
            q_url = (
                f"https://quote-api.jup.ag/v6/quote"
                f"?inputMint={input_mint}"
                f"&outputMint={output_mint}"
                f"&amount={amount}"
                f"&slippageBps={slippage}"
            )
            q = await self.fetch(session, q_url)
            if not q or 'error' in q:
                logger.warning(f"❌ [{label}] Quote gagal.")
                return False

            s = await self.fetch(session, "https://quote-api.jup.ag/v6/swap", "POST", {
                "quoteResponse": q,
                "userPublicKey": self.pubkey,
                "prioritizationFeeLamports": PRIORITY_FEE,
                "dynamicComputeUnitLimit": True
            })
            if not s or 'swapTransaction' not in s:
                logger.warning(f"❌ [{label}] Swap payload gagal.")
                return False

            txn    = VersionedTransaction.from_bytes(base58.b58decode(s['swapTransaction']))
            signed = VersionedTransaction.populate(
                txn.message,
                [self.wallet.sign_message(to_bytes_versioned(txn.message))]
            )
            res = await client.send_raw_transaction(bytes(signed), opts=TxOpts(skip_preflight=True))
            logger.info(f"✅ [{label}] TX: https://solscan.io/tx/{res.value}")
            return True
        except Exception as e:
            logger.error(f"💀 [{label} CRASH] {e}")
            return False

    async def execute_buy(self, session, client, mint):
        logger.info(f"🛒 [BUY] {mint[:8]}...")
        SOL = "So11111111111111111111111111111111111111112"
        return await self._swap(session, client, SOL, mint, int(BUY_AMT * 1e9), SLIPPAGE_BUY, "BUY")

    async def execute_sell(self, session, client, mint):
        logger.info(f"🔪 [SELL] {mint[:8]}...")
        try:
            SOL  = "So11111111111111111111111111111111111111112"
            opts = TokenAccountOpts(mint=Pubkey.from_string(mint))
            bal  = await client.get_token_accounts_by_owner(self.wallet.pubkey(), opts)

            if not bal.value:
                logger.error("🛑 [SELL] Tidak ada akun token.")
                self.token = None
                return False

            raw = bal.value[0].account.data.parsed['info']['tokenAmount']['amount']
            if int(raw) == 0:
                logger.error("🛑 [SELL] Saldo 0.")
                self.token = None
                return False

            ok = await self._swap(session, client, mint, SOL, raw, SLIPPAGE_SELL, "SELL")
            if ok:
                self.token       = None
                self.entry_price = 0.0
            return ok
        except Exception as e:
            logger.error(f"💀 [SELL CRASH] {e}")
            return False

    # ── FASE 3: PIPELINE FORENSIK ─────────────────────────────────────

    async def process_candidate(self, session, client, mint):
        """Jalankan pipeline filter → buy jika lolos semua."""
        if mint in self.blacklist or self.token:
            return False

        logger.info(f"🔍 Kandidat: {mint[:8]}...")

        if not await self.rug_check(session, mint):
            self.blacklist.add(mint)
            return False

        if not await self.analyze_whales(session, mint):
            self.blacklist.add(mint)
            return False

        p_res = await self.fetch(session, f"https://api.dexscreener.com/latest/dex/tokens/{mint}")
        if not p_res or 'pairs' not in p_res or not p_res['pairs']:
            return False

        pair = p_res['pairs'][0]
        liq  = float(pair.get('liquidity', {}).get('usd', 0))
        if liq < 500:
            logger.info(f"💧 [SKIP] Liq terlalu kecil: ${liq}")
            return False

        if not await self.ask_ai(session, pair):
            return False

        if await self.execute_buy(session, client, mint):
            self.token       = mint
            self.entry_price = float(pair['priceUsd'])
            logger.info(f"📌 Entry: {self.entry_price:.10f}")
            return True

        return False

    # ── FASE 4: MESIN UTAMA ───────────────────────────────────────────

    async def hunting_loop(self, session, client):
        """Dual-mode: WebSocket (cepat) + DexScreener polling (fallback)."""
        ws_timeout = 3.0

        while True:
            if self.token:
                await asyncio.sleep(1)
                continue

            # Mode 1: Coba ambil dari WebSocket queue dulu
            try:
                item_type, item_val = await asyncio.wait_for(
                    self.ws_queue.get(), timeout=ws_timeout
                )
                if item_type == 'sig':
                    mint = await self.resolve_mint_from_sig(session, item_val)
                    if mint:
                        await self.process_candidate(session, client, mint)
                continue
            except asyncio.TimeoutError:
                pass  # Queue kosong → fallback ke DexScreener

            # Mode 2: Fallback DexScreener polling
            data = await self.fetch(session, "https://api.dexscreener.com/token-boosts/latest/v1")
            if data:
                for item in data[:5]:
                    mint = item.get('tokenAddress')
                    if mint and await self.process_candidate(session, client, mint):
                        break

            await asyncio.sleep(1.5)

    async def monitoring_loop(self, session, client):
        """Monitor posisi aktif dan trigger TP/SL."""
        while True:
            if not self.token:
                await asyncio.sleep(1)
                continue

            try:
                p_res = await self.fetch(
                    session,
                    f"https://api.dexscreener.com/latest/dex/tokens/{self.token}"
                )
                if p_res and 'pairs' in p_res and p_res['pairs']:
                    cp  = float(p_res['pairs'][0]['priceUsd'])
                    pnl = ((cp - self.entry_price) / self.entry_price) * 100
                    logger.info(f"📊 HOLD {self.token[:6]}... | PNL: {pnl:+.2f}%")

                    if pnl >= TP_TARGET:
                        logger.info(f"🟢 TP +{TP_TARGET}% triggered.")
                        await self.execute_sell(session, client, self.token)
                    elif pnl <= SL_TARGET:
                        logger.info(f"🔴 SL {SL_TARGET}% triggered.")
                        await self.execute_sell(session, client, self.token)
            except Exception as e:
                logger.error(f"⚠️ [MONITOR ERROR] {e}")

            await asyncio.sleep(2)

    async def run(self):
        connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with AsyncClient(RPC_URL) as client:
                logger.info("📡 Sistem aktif. Dual-mode hunting...")
                await asyncio.gather(
                    self.ws_listener(),           # WebSocket Raydium real-time
                    self.hunting_loop(session, client),   # Proses kandidat
                    self.monitoring_loop(session, client) # Monitor posisi
                )


if __name__ == "__main__":
    asyncio.run(UmbraMonolith().run())