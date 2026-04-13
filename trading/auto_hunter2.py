import asyncio
import aiohttp
import base58
import logging
import sys
import socket
import json
import traceback
import time
import random
import websockets
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction
from solders.message import to_bytes_versioned
from solana.rpc.async_api import AsyncClient
from solana.rpc.types import TxOpts, TokenAccountOpts
from curl_cffi import requests as cffi_requests

# ─────────────────────────────────────────────
#  UMBRA MONOLITH V34 - THE FINAL GUERILLA
#  Status: FULL AUTONOMOUS SNIPER (NO AI DELAY)
# ─────────────────────────────────────────────
HELIUS_API_KEY = "02781f66-f63f-4846-a6bc-4f012c85e6d8"
RPC_URL        = f"https://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"
WS_URL         = f"wss://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"
PK_STR         = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"

RAYDIUM_AMM    = "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"

# --- PARAMETER SNIPER (MODAL 0.05 SOL) ---
BUY_AMT        = 0.01       # Eksekusi 0.01 SOL
PRIORITY_FEE   = 2000000    # 0.002 SOL agar transaksi tembus cepat
SLIPPAGE_BUY   = 2000       # 20% Slippage
SLIPPAGE_SELL  = 5000       # 50% Slippage (Paksa jual meski harga fluktuatif)
TP_TARGET      = 20         # Take Profit +20%
SL_TARGET      = -10        # Stop Loss -10%
RUGCHECK_LIMIT = 3000       # Toleransi skor (Skor 501 lolos)
MIN_LIQUIDITY  = 500        # Likuiditas minimal USD
# ------------------------------------------------------------

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger("UMBRA_SNIPER")

class UmbraMonolith:
    def __init__(self):
        self.wallet      = Keypair.from_bytes(base58.b58decode(PK_STR))
        self.pubkey      = str(self.wallet.pubkey())
        self.token       = None
        self.entry_price = 0.0
        self.blacklist   = set()
        self.ws_queue    = asyncio.Queue()  
        logger.info(f"⚡ GUERILLA SNIPER ONLINE. Wallet: {self.pubkey[:8]}...")

    async def fetch(self, session, url, method="GET", json_data=None, timeout=6):
        try:
            async with session.request(method, url, json=json_data, timeout=timeout) as r:
                if r.status in [200, 201]: return await r.json()
                return None
        except: return None

    # --- LISTENER ANTI STUCK ---
    async def ws_listener(self):
        subscribe_msg = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "logsSubscribe",
            "params": [{"mentions": [RAYDIUM_AMM]}, {"commitment": "processed"}]
        })
        while True:
            try:
                # FIX: ping_interval=None mematikan pemutusan paksa karena delay jaringan
                async with websockets.connect(WS_URL, ping_interval=None, ping_timeout=None) as ws:
                    await ws.send(subscribe_msg)
                    logger.info("🔌 [WS] Raydium listener aktif. Mendengarkan koin baru...")
                    async for msg in ws:
                        try:
                            data = json.loads(msg)
                            logs = data.get('params', {}).get('result', {}).get('value', {}).get('logs', [])
                            for log in logs:
                                if 'initialize2' in log or 'InitializeInstruction2' in log:
                                    sig = data['params']['result']['value'].get('signature', '')
                                    if sig:
                                        await self.ws_queue.put(('sig', sig))
                                        break
                        except: continue
            except Exception as e:
                logger.error(f"🔌 [WS ERROR] {e} | Reconnect dalam 5 detik...")
                await asyncio.sleep(5)

    async def resolve_mint_from_sig(self, session, sig):
        try:
            payload = {"jsonrpc": "2.0", "id": 1, "method": "getTransaction", "params": [sig, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0}]}
            res = await self.fetch(session, RPC_URL, "POST", payload, timeout=10)
            if not res or not res.get('result'): return None
            balances = res['result'].get('meta', {}).get('postTokenBalances', [])
            for b in balances:
                mint = b.get('mint', '')
                if mint and mint != 'So11111111111111111111111111111111111111112': return mint
            return None
        except: return None

    async def rug_check(self, session, mint):
        res = await self.fetch(session, f"https://api.rugcheck.xyz/v1/tokens/{mint}/report/summary")
        if not res: return False
        score = res.get('score', 99999)
        if score > RUGCHECK_LIMIT: 
            logger.warning(f"⚠️ [RUGCHECK] Skor {score} > {RUGCHECK_LIMIT}. Skip.")
            return False
        logger.info(f"✅ [RUGCHECK] Skor {score}. Lanjut.")
        return True

    # ── WAF BYPASS ENGINE (CLOUDFLARE KILLER) ──
    async def _swap(self, session, client, input_mint, output_mint, amount, slippage, label):
        def bypass_request():
            try:
                # Jitter bypass
                time.sleep(random.uniform(0.3, 1.0)) 
                q_url = f"https://quote-api.jup.ag/v6/quote?inputMint={input_mint}&outputMint={output_mint}&amount={amount}&slippageBps={slippage}"
                headers = {
                    "Origin": "https://jup.ag", 
                    "Referer": "https://jup.ag/", 
                    "Accept": "application/json",
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.3 Safari/605.1.15"
                }
                
                # Impersonate Safari 15.3 (Sering lebih aman dari Chrome)
                r = cffi_requests.get(q_url, impersonate="safari15_3", headers=headers, timeout=12)
                
                # Fallback V4 jika V6 di blok
                if r.status_code in [530, 403]:
                    logger.info(f"🔄 [{label}] WAF V6 Terdeteksi. Evakuasi ke V4...")
                    r = cffi_requests.get(q_url.replace("/v6/", "/v4/"), impersonate="safari15_3", headers=headers, timeout=12)

                if r.status_code != 200: 
                    return None, f"HTTP {r.status_code} | HTML: {r.text[:30]}..."
                
                try: 
                    q = r.json()
                except: 
                    return None, f"Bukan JSON (Kena WAF): {r.text[:30]}..."
                    
                if 'error' in q: 
                    return None, f"Jupiter: {q['error']}"

                payload = {
                    "quoteResponse": q, 
                    "userPublicKey": self.pubkey,
                    "wrapAndUnwrapSol": True, 
                    "dynamicComputeUnitLimit": True,
                    "prioritizationFeeLamports": PRIORITY_FEE
                }
                
                sr = cffi_requests.post("https://quote-api.jup.ag/v6/swap", json=payload, impersonate="safari15_3", headers=headers, timeout=15)
                
                if sr.status_code != 200: 
                    return None, f"Swap Error {sr.status_code}"
                return sr.json(), None
            except Exception as e: 
                return None, str(e)

        try:
            logger.info(f"🔄 [{label}] Menembus Jupiter WAF...")
            s, err = await asyncio.to_thread(bypass_request)
            
            if err:
                logger.warning(f"❌ [{label}] Gagal: {err}")
                return False
            if not s or 'swapTransaction' not in s: 
                return False

            txn = VersionedTransaction.from_bytes(base58.b58decode(s['swapTransaction']))
            signed = VersionedTransaction.populate(txn.message, [self.wallet.sign_message(to_bytes_versioned(txn.message))])
            res = await client.send_raw_transaction(bytes(signed), opts=TxOpts(skip_preflight=True))
            logger.info(f"✅ [{label} SUCCESS] TXID: https://solscan.io/tx/{res.value}")
            return True
        except Exception as e:
            logger.error(f"💀 [{label} FATAL] {e}")
            return False

    async def execute_buy(self, session, client, mint):
        logger.info(f"🛒 [EXECUTING BUY] {mint[:8]}... (Jumlah: {BUY_AMT} SOL)")
        return await self._swap(session, client, "So11111111111111111111111111111111111111112", mint, int(BUY_AMT * 1e9), SLIPPAGE_BUY, "BUY")

    async def execute_sell(self, session, client, mint):
        logger.info(f"🔪 [EXECUTING SELL] {mint[:8]}...")
        try:
            opts = TokenAccountOpts(mint=Pubkey.from_string(mint))
            bal = await client.get_token_accounts_by_owner(self.wallet.pubkey(), opts)
            if not bal.value: return False
            raw = bal.value[0].account.data.parsed['info']['tokenAmount']['amount']
            if int(raw) == 0: return False
            
            ok = await self._swap(session, client, mint, "So11111111111111111111111111111111111111112", raw, SLIPPAGE_SELL, "SELL")
            if ok:
                self.token = None
                self.entry_price = 0.0
            return ok
        except: return False

    async def process_candidate(self, session, client, mint):
        if mint in self.blacklist or self.token: return False
        
        logger.info(f"🔍 Kandidat: {mint[:8]}")
        
        # 1. RUGCHECK SUPER CEPAT
        if not await self.rug_check(session, mint):
            self.blacklist.add(mint)
            return False

        # 2. CEK LIKUIDITAS (TANPA AI)
        p_res = await self.fetch(session, f"https://api.dexscreener.com/latest/dex/tokens/{mint}")
        if not p_res or 'pairs' not in p_res or not p_res['pairs']:
            self.blacklist.add(mint)
            return False

        pair = p_res['pairs'][0]
        liq = float(pair.get('liquidity', {}).get('usd', 0))
        if liq < MIN_LIQUIDITY:
            logger.info(f"💧 [SKIP] Liq terlalu kecil: ${liq}")
            self.blacklist.add(mint)
            return False

        # 3. INSTANT BUY
        if await self.execute_buy(session, client, mint):
            self.token = mint
            self.entry_price = float(pair['priceUsd'])
            logger.info(f"📌 Entry Price: ${self.entry_price:.10f}")
            return True
        else:
            self.blacklist.add(mint)
            return False

    async def hunting_loop(self, session, client):
        while True:
            if self.token:
                await asyncio.sleep(1)
                continue
            try:
                item_type, item_val = await asyncio.wait_for(self.ws_queue.get(), timeout=3.0)
                if item_type == 'sig':
                    mint = await self.resolve_mint_from_sig(session, item_val)
                    if mint: await self.process_candidate(session, client, mint)
            except asyncio.TimeoutError: pass
            await asyncio.sleep(0.5)

    async def monitoring_loop(self, session, client):
        while True:
            if not self.token:
                await asyncio.sleep(1)
                continue
            try:
                p_res = await self.fetch(session, f"https://api.dexscreener.com/latest/dex/tokens/{self.token}")
                if p_res and 'pairs' in p_res and p_res['pairs']:
                    cp = float(p_res['pairs'][0]['priceUsd'])
                    pnl = ((cp - self.entry_price) / self.entry_price) * 100
                    logger.info(f"📊 HOLD {self.token[:6]} | PNL: {pnl:+.2f}%")

                    if pnl >= TP_TARGET:
                        logger.info(f"🟢 TP +{TP_TARGET}% TERCAPAI! JUAL!")
                        await self.execute_sell(session, client, self.token)
                    elif pnl <= SL_TARGET:
                        logger.info(f"🔴 SL {SL_TARGET}% TERCAPAI. CUT LOSS!")
                        await self.execute_sell(session, client, self.token)
            except: pass
            await asyncio.sleep(2)

    async def run(self):
        connector = aiohttp.TCPConnector(family=socket.AF_INET, ssl=False)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with AsyncClient(RPC_URL) as client:
                logger.info("📡 SISTEM GERILYA AKTIF. MENCARI TARGET...")
                await asyncio.gather(self.ws_listener(), self.hunting_loop(session, client), self.monitoring_loop(session, client))

if __name__ == "__main__":
    asyncio.run(UmbraMonolith().run())