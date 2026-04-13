# run_dex_arbitrage_scan
import asyncio
import json
import time
import base64
import websockets
import aiohttp

async def run_dex_arbitrage_scan():
    SOL_USDC = "8sS8CcUv9fB3YJvS697eU4fL8bS18YfH4Y3fH4Y3fH4" # Placeholder for Program Account
    SOL_BONK = "3999999999999999999999999999999999999999" # Placeholder for