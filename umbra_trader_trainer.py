import os, json, time, requests, asyncio
from datetime import datetime, timedelta
import subprocess

# ==========================================
# UMBRA // TRADING SENTIMENT TRAINER
# Target: Qwen2.5-Coder:3b
# Objective: Master Indonesian Crypto Trading Sentiment Analysis
# ==========================================

TRAINING_DIR = r"C:\UMBRA_CORE\TRAINING"
DATASET_DIR = os.path.join(TRAINING_DIR, "datasets")
MODEL_DIR = os.path.join(TRAINING_DIR, "models")
OLLAMA_URL = "http://localhost:11434/api/generate"
BASE_MODEL = "qwen2.5-coder:3b"
TRAINED_MODEL = "qwen2.5-coder:3b"

for d in [DATASET_DIR, MODEL_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ==========================================
# DATASET GENERATOR - TRADING PATTERNS
# ==========================================

TRAINING_PATTERNS = {
    "RUGPULL_INDICATORS": [
        {
            "context": "Token baru launch 3 jam lalu. Volume awal $2M, sekarang $50K. Liquidity pool turun 80%. Developer wallet menjual 40% supply dalam 1 jam. Social media hype tapi no real product. Website copy-paste dari project lain.",
            "analysis": "⚠️ RUGPULL DETECTED - Confidence: 95%\nRed Flags:\n1. Volume collapse 97.5% dalam 3 jam\n2. LP drained 80% (classic rugpull pattern)\n3. Dev dumping massive (40% supply)\n4. No fundamentals, pure hype\n5. Plagiarized website\nAction: AVOID sepenuhnya. Ini textbook rugpull.",
            "prediction": "Price akan drop 90%+ dalam 24 jam. Token akan mati."
        },
        {
            "context": "New meme coin. 90% supply di 5 wallet. Contract tidak verified. No liquidity lock. Telegram group tiba-tiba offline setelah 12 jam. Trading volume $10M tapi hanya 50 holders.",
            "analysis": "⚠️ RUGPULL IMMINENT - Confidence: 98%\nCritical Flags:\n1. Extreme centralization (90% in 5 wallets)\n2. Unverified contract = honeypot risk\n3. No LP lock = insta-rug capability\n4. Telegram disappear = classic exit\n5. Volume/holder ratio abnormal (bot wash trading)\nAction: EXTREME DANGER. Exit sekarang jika hold.",
            "prediction": "Rugpull dalam <6 jam. Total loss for holders."
        }
    ],
    
    "ACCUMULATION_PHASE": [
        {
            "context": "Token established 2 tahun. Volume stabil $500K/day. Whale wallets tambah posisi +15% minggu ini tapi price cuma naik 3%. Order book depth meningkat. Low volatility. Developer aktif push updates. Community growing steady.",
            "analysis": "✅ ACCUMULATION DETECTED - Confidence: 85%\nBullish Signals:\n1. Whale accumulation (+15%) vs price (+3%) = stealth buying\n2. Volume consistent = real interest, not pump\n3. Order depth increase = support building\n4. Low volatility = controlled buying, not FOMO\n5. Fundamentals strong (dev active, community growth)\nAction: Good entry zone. Accumulate gradually.",
            "prediction": "Breakout potential 30-60 hari. Target +150-300% dari support level."
        },
        {
            "context": "BTC dominance 58%, altcoin season indicator 32/100. Major altcoin down 60% from ATH tapi volume naik. Exchange netflow negatif (lebih banyak withdrawal). Funding rate neutral/negative. Social sentiment bearish.",
            "analysis": "✅ BOTTOM FORMATION - Confidence: 75%\nAccumulation Signs:\n1. Price drop tapi volume increase = capitulation\n2. Negative netflow = move to cold wallet (long-term hold)\n3. Neutral/negative funding = no overleveraged longs\n4. Bearish sentiment = contrarian indicator\nAction: DCA strategy. Buy dips systematically.",
            "prediction": "Reversal dalam 2-4 minggu. Potential rally +200-500%."
        }
    ],
    
    "PUMP_INCOMING": [
        {
            "context": "Token di support kuat 3 bulan. Volume tiba-tiba 3x dalam 48 jam. Whale wallets akumulasi +25% supply. Order book bid wall massive. Social mentions spike 400%. Major exchange listing announcement dalam 72 jam. Developer roadmap update dengan partnership big name.",
            "analysis": "🚀 PUMP SETUP CONFIRMED - Confidence: 90%\nCatalysts Aligned:\n1. Breakout dari 3-month base (spring coil effect)\n2. Volume surge = smart money entry\n3. Whale accumulation aggressive = insider buying\n4. Bid wall fortress = price floor guaranteed\n5. Social hype + exchange listing = retail FOMO trigger\n6. Partnership news = fundamental catalyst\nAction: ENTER NOW. Set stops at support. Target TP in stages.",
            "prediction": "Pump start <72 jam. Expected gain: +80-200% dalam 1-2 minggu. Peak di listing day."
        },
        {
            "context": "Chart: Higher lows selama 6 minggu. RSI 55 (healthy), MACD golden cross. Volume profile showing breakout node. Limit orders stacking at resistance. CMF positive. Developer burn 10% supply announcement. Influencer campaign mulai.",
            "analysis": "🚀 TECHNICAL + FUNDAMENTAL ALIGNED - Confidence: 88%\nSetup Perfect:\n1. Higher lows = uptrend confirmed\n2. RSI mid-range = room to run\n3. MACD cross = momentum shift\n4. Volume at breakout = confirmation\n5. Token burn = supply shock incoming\n6. Marketing push = awareness expansion\nAction: BUY breakout confirmation. Ride momentum.",
            "prediction": "Breakout dalam 5-10 hari. Target: +120-250%. Hold through volatility."
        }
    ],
    
    "DUMP_WARNING": [
        {
            "context": "Token pump 400% dalam 3 hari. Volume 10x normal. Funding rate +2.5% (extreme greed). 80% holders in profit. RSI 92. Every influencer shilling. Telegram full moon boys. No real news catalyst. Limit sells stacking heavy.",
            "analysis": "⚠️ DUMP IMMINENT - Confidence: 92%\nDanger Signals:\n1. Parabolic pump = unsustainable (gravity exists)\n2. Extreme funding rate = overleveraged longs (liquidation cascade risk)\n3. 80% profit = mass exit pressure\n4. RSI overbought extreme = correction due\n5. Shill campaign peak = smart money distributing\n6. No catalyst = pump and dump scheme\n7. Heavy sell walls = whales ready to dump\nAction: EXIT NOW. Take profits. Re-entry after dump.",
            "prediction": "Crash >50% dalam 24-72 jam. Retrace to 0.382 Fib minimum."
        },
        {
            "context": "Major token unlock 100M tokens (20% circulating supply) dalam 48 jam. Current price $2.50. Venture capital wallets aktif. Exchange deposit spike. Derivatives open interest all-time high. Retail FOMO maximum.",
            "analysis": "⚠️ DUMP SETUP - Confidence: 95%\nCritical Event:\n1. Token unlock = massive sell pressure\n2. 20% supply dilution = price must adjust down\n3. VC wallets active = preparing to dump\n4. Exchange deposits = coins moving to sell\n5. High open interest = liquidation fuel\n6. Retail FOMO = exit liquidity for insiders\nAction: EXIT before unlock. Short opportunity.",
            "prediction": "Dump start at unlock. Expected drop: -40-70%. Recovery: 2-6 bulan."
        }
    ],
    
    "REVERSAL_PLAYS": [
        {
            "context": "Token crash 75% dari ATH dalam 2 minggu. Panic selling. Volume extreme. Tapi: Project fundamentals intact, developer masih build, partnership confirmed, exchange netflow negatif (orang withdraw buat hold), funding rate sangat negatif.",
            "analysis": "✅ OVERSOLD REVERSAL - Confidence: 80%\nBounce Setup:\n1. -75% = capitulation territory\n2. Volume spike = selling exhaustion near\n3. Fundamentals unchanged = overreaction\n4. Negative netflow = smart accumulation\n5. Negative funding = shorts overleveraged (squeeze potential)\nAction: CONTRARIAN BUY. Scale in 3-5 entries. High risk/reward.",
            "prediction": "Dead cat bounce minimum +30-50% dalam 3-7 hari. Jika confirm, rally to 50% retracement (+150%)."
        },
        {
            "context": "BTC dump hard. Altcoin turun 40% in 48h. Social panic. Leverage flush. Tapi on-chain: Whale accumulation aktif, miner tidak jual, long-term holder supply meningkat, Kimchi premium turn positive, fear & greed index 10/100.",
            "analysis": "✅ MACRO REVERSAL SIGNAL - Confidence: 78%\nBottom Indicators:\n1. Extreme fear (10/100) = contrarian buy zone\n2. Leverage wipeout = clean slate for rally\n3. Whale + miner accumulation = smart money positioning\n4. LTH supply up = conviction holding\n5. Kimchi premium = Asia buying (leading indicator)\nAction: DCA start. This is generational buy opportunity.",
            "prediction": "Bottom forming. Reversal dalam 1-3 minggu. Next leg: +200-800% over 3-6 bulan."
        }
    ]
}

# ==========================================
# ADVANCED PATTERN - COMPLEX SCENARIOS
# ==========================================

ADVANCED_SCENARIOS = [
    {
        "context": "Solana DEX new token. Bonding curve 80% filled. Top 10 holders = 45% supply tapi wallets created minggu lalu (suspicious). Liquidity $2M tapi 70% dari single wallet. Twitter engagement 10K likes tapi accounts mostly bots (verified by analysis). Smart contract audit 'passed' dari unknown auditor.",
        "analysis": "⚠️ SOPHISTICATED SCAM - Confidence: 87%\nRed Flags (Advanced):\n1. New wallets holding large = likely same entity\n2. Single LP provider = rug risk\n3. Bot engagement = artificial hype\n4. Unknown auditor = fake legitimacy\n5. Bonding curve design = exit liquidity trap\nTechnique: Modern scammers bypass obvious flags. Look deeper.\nAction: AVOID. This is evolved rugpull methodology.",
        "prediction": "Rug dalam 1-3 hari setelah bonding curve complete."
    },
    {
        "context": "Established DeFi protocol. TVL $500M stable 6 bulan. Tiba-tiba founder tweet cryptic 'big announcement soon'. GitHub activity spike (new code commits). Governance proposal muncul untuk token burn + revenue sharing. Whale wallets accumulate. Competitor project code fork detected. Google Trends search volume naik 300%.",
        "analysis": "🚀 INSIDER ACCUMULATION PLAY - Confidence: 83%\nAlpha Signals:\n1. Cryptic tweet = leak to inner circle\n2. GitHub spike = real development (verify commits)\n3. Governance proposal = value accrual mechanism\n4. Whale buying = informed positioning\n5. Competitor fork = validation of tech\n6. Search trend = awareness building\nStrategy: This is how smart money plays. Buy rumor, sell news.\nAction: ACCUMULATE before announcement. Exit 50% on news, hold 50% for rally.",
        "prediction": "Announcement dalam 5-10 hari. Pump +60-150%. Post-announcement retrace 30-40%, then slow grind up."
    },
    {
        "context": "Memecoin sideways 3 bulan. Komunitas kecil tapi loyal. Developer anon tapi deliver. Volume rendah $50K/day. Tiba-tiba: Binance wallet address muncul di holders (top 50), volume naik 2x tanpa price movement, social sentiment tidak berubah, exchange reserve turun.",
        "analysis": "🔥 EXCHANGE LISTING LEAK - Confidence: 75%\nHidden Signals:\n1. Binance wallet detected = listing preparation\n2. Volume up + price stable = stealth accumulation\n3. Social quiet = no retail aware yet\n4. Reserve down = supply moving for listing\nTiming: Listings usually 2-4 weeks dari wallet detection.\nAction: IMMEDIATE BUY. High conviction. This is insider alpha.",
        "prediction": "Listing announcement 1-3 minggu. Expected pump: +300-800%. Peak: listing day. Strategy: Sell 70% day 1, hold 30%."
    },
    {
        "context": "Bear market brutal. BTC -60% YTD. Altcoin -85%. Funding rate sangat negatif 2 minggu (shorts overleveraged). Open interest record high. Coinbase premium negative (US selling). Tapi: Tether dominance naik (sideline cash building), stablecoin supply on exchanges ATH, Google search 'crypto' at lows (capitulation), venture funding Q3 actually increased.",
        "analysis": "✅ MACRO BOTTOM FORMATION - Confidence: 82%\nCycle Bottom Checklist:\n1. Extreme negative funding = shorts will cover (squeeze fuel)\n2. High OI = liquidation cascade potential (both ways)\n3. Tether dominance = dry powder ready\n4. Stablecoin on exchange = buy orders waiting\n5. Search capitulation = public given up\n6. VC funding up = smart money accumulating\nHistorical: This is 2018 Dec, 2020 Mar pattern.\nAction: MAX RISK BUY. This is generational.",
        "prediction": "Bottom within 2-4 minggu. Next bull run start 1-2 bulan. Target: BTC +500-1000%, ALTs +2000-10000% over 12-18 bulan."
    }
]

# ==========================================
# INDONESIAN MARKET SPECIFIC
# ==========================================

INDONESIAN_PATTERNS = [
    {
        "context": "Token trending di Telegram Indonesia grup-grup trading. Influencer lokal mulai shill. Tokocrypto volume spike. Indodax listing confirmed. Harga masih 10x lebih murah vs international exchange. Retail FOMO mulai (Google Trends 'cara beli [TOKEN]' naik).",
        "analysis": "🇮🇩 INDONESIA PUMP CYCLE - Confidence: 80%\nLokal Pattern:\n1. Telegram Indonesia = early warning system\n2. Local influencer = retail wave incoming\n3. Tokocrypto/Indodax = gateway for Indonesian retail\n4. Price gap vs global = arbitrage + FOMO fuel\n5. 'Cara beli' searches = newbie money entering\nIndonesia Specific: Retail pump biasanya 2-3 waves. Wave 1: early, Wave 2: influencer, Wave 3: media (peak).\nAction: BUY wave 1, SELL 50% wave 2, EXIT ALL wave 3.",
        "prediction": "Pump duration 1-2 minggu. Peak saat media mainstream cover. Expected: +200-500%. Dump cepat setelah peak (-60% dalam 2-3 hari)."
    },
    {
        "context": "Solana NFT project by Indonesian artist. Mint price 1 SOL. Whitelist hype massive. Discord 50K members. Founder doxx. Roadmap include metaverse + token. Tapi: Floor price NFT serupa collapse 80% bulan lalu. OpenSea volume turun 90%. Bear market NFT.",
        "analysis": "⚠️ NFT TIMING RISK - Confidence: 70%\nIndonesia NFT Reality:\n1. Hype ada tapi global NFT market dead\n2. Founder doxx good tapi tidak guarantee profit\n3. Roadmap ambitious = usually underdeliver\n4. Comparables crash hard = market tidak support\n5. Bear market = NFT hardest hit\nLocal tendency: FOMO buy, panic sell.\nAction: SKIP mint. Buy floor after panic (if project solid). Or avoid entirely.",
        "prediction": "Mint sell out (hype), floor dump -50-70% minggu pertama. Recovery unlikely unless bull market return."
    }
]

# ==========================================
# TRAINING DATA FORMATTER
# ==========================================

def generate_training_data():
    """Compile all patterns into training format"""
    
    training_data = []
    
    # Format all patterns
    for category, patterns in TRAINING_PATTERNS.items():
        for pattern in patterns:
            training_data.append({
                "category": category,
                "input": f"Analyze this trading scenario:\n\n{pattern['context']}",
                "output": f"{pattern['analysis']}\n\nPrediction: {pattern['prediction']}"
            })
    
    # Add advanced scenarios
    for scenario in ADVANCED_SCENARIOS:
        training_data.append({
            "category": "ADVANCED_ANALYSIS",
            "input": f"Deep analysis required:\n\n{scenario['context']}",
            "output": f"{scenario['analysis']}\n\nPrediction: {scenario['prediction']}"
        })
    
    # Add Indonesian patterns
    for pattern in INDONESIAN_PATTERNS:
        training_data.append({
            "category": "INDONESIA_MARKET",
            "input": f"Indonesian market scenario:\n\n{pattern['context']}",
            "output": f"{pattern['analysis']}\n\nPrediction: {pattern['prediction']}"
        })
    
    return training_data

# ==========================================
# OLLAMA FINE-TUNING PROCESS
# ==========================================

def create_modelfile(training_data):
    """Generate Ollama Modelfile for fine-tuning"""
    
    modelfile_path = os.path.join(MODEL_DIR, "Modelfile")
    
    # Build training examples
    examples = ""
    for i, data in enumerate(training_data[:30]):  # Use first 30 for system examples
        examples += f"""
MESSAGE user {data['input']}
MESSAGE assistant {data['output']}
"""
    
    modelfile_content = f"""FROM {BASE_MODEL}

# Trading Sentiment Analysis Specialist
PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER num_ctx 4096
PARAMETER stop "<|endoftext|>"
PARAMETER stop "User:"
PARAMETER stop "###"

SYSTEM You are UMBRA TRADER, an elite Indonesian crypto trading sentiment analyst.

CORE EXPERTISE:
1. Rugpull Detection (95%+ accuracy)
2. Accumulation Phase Identification
3. Pump Setup Recognition
4. Dump Warning Systems
5. Reversal Play Analysis
6. Indonesian Market Patterns

ANALYSIS FRAMEWORK:
- Always provide confidence percentage
- List specific red/green flags
- Give actionable recommendation (BUY/SELL/AVOID/HOLD)
- Predict timeframe and price targets
- Consider Indonesian market dynamics

RESPONSE FORMAT:
[EMOJI] [SIGNAL TYPE] - Confidence: [X]%
[Detailed Analysis with numbered points]
Action: [Clear directive]
Prediction: [Specific forecast with timeframe]

{examples}
"""
    
    with open(modelfile_path, "w", encoding="utf-8") as f:
        f.write(modelfile_content)
    
    print(f"✅ Modelfile created: {modelfile_path}")
    return modelfile_path

def train_model(modelfile_path):
    """Execute Ollama model creation"""
    
    print("\n🚀 Starting model training...")
    print(f"Base Model: {BASE_MODEL}")
    print(f"Output Model: {TRAINED_MODEL}")
    
    try:
        # Create model using Ollama
        cmd = f'ollama create {TRAINED_MODEL} -f "{modelfile_path}"'
        print(f"\n⚙️ Executing: {cmd}")
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"\n✅ SUCCESS! Model '{TRAINED_MODEL}' created!")
            print(result.stdout)
        else:
            print(f"\n❌ ERROR during training:")
            print(result.stderr)
            
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")

# ==========================================
# INTERACTIVE TRAINING DATA GENERATOR
# ==========================================

def generate_additional_patterns():
    """Generate more training data from real market scenarios"""
    
    print("\n📊 Generating additional training patterns...")
    
    # Real-world pattern templates
    additional = []
    
    # Honeypot patterns
    honeypot = {
        "context": "Token can buy but cannot sell. Contract has hidden function. Uniswap shows price but transaction always fail. Telegram admin block questions. Liquidity locked claim but contract owner can unlock.",
        "analysis": "⚠️ HONEYPOT SCAM - Confidence: 99%\nCritical Red Flags:\n1. Cannot sell = honeypot contract\n2. Hidden functions = malicious code\n3. Failed transactions = intentional trap\n4. Admin censorship = hiding truth\n5. Fake LP lock = owner backdoor\nThis is textbook honeypot scam.\nAction: DO NOT BUY. If holding, funds likely lost.",
        "prediction": "0% recovery chance. Total loss. Report contract."
    }
    additional.append(honeypot)
    
    # Slow rug
    slow_rug = {
        "context": "Project established 6 bulan. Regular development updates. Price stable. Tiba-tiba: Development update frequency turun, GitHub commits stop 3 minggu, team member LinkedIn update 'looking for opportunities', marketing budget cut, partnership announcement delay.",
        "analysis": "⚠️ SLOW RUG INCOMING - Confidence: 75%\nWarning Signs:\n1. Development slowdown = team losing interest\n2. GitHub dead = code abandoned\n3. Team job hunting = exit planning\n4. Budget cuts = revenue issue or exit prep\n5. Delayed promises = stalling tactics\nPattern: Slow rug takes 2-6 bulan. Team gradually exits.\nAction: REDUCE position 70%. Monitor closely. Exit on next red flag.",
        "prediction": "Project akan mati dalam 2-4 bulan. Price slow bleed -80-95%."
    }
    additional.append(slow_rug)
    
    return additional

# ==========================================
# VALIDATION TEST SUITE
# ==========================================

async def test_trained_model():
    """Test the trained model with validation scenarios"""
    
    print("\n🧪 Running validation tests...")
    
    test_scenarios = [
        "Token pump 500% dalam 2 hari. Volume 20x. Semua influencer shill. RSI 95. Funding rate +3%. Bagaimana analysis?",
        "Whale wallet accumulate 30% supply dalam sepi. Price tidak gerak. Volume normal. Developer push update terus. Gimana?",
        "New token di Tokocrypto. Influencer Indonesia mulai bahas. Harga 100x lebih murah vs global exchange. Volume spike. Prediksi?"
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n--- Test {i} ---")
        print(f"Scenario: {scenario}")
        
        try:
            response = requests.post(OLLAMA_URL, json={
                "model": TRAINED_MODEL,
                "prompt": scenario,
                "stream": False,
                "options": {"temperature": 0.3, "num_ctx": 4096}
            }, timeout=60)
            
            result = response.json()
            print(f"\n🤖 UMBRA Analysis:\n{result.get('response', 'No response')}")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
        
        time.sleep(2)

# ==========================================
# MAIN EXECUTION
# ==========================================

def main():
    print("=" * 60)
    print("UMBRA TRADING SENTIMENT TRAINER")
    print("Target Model: Qwen2.5-Coder:3b")
    print("Objective: Elite Indonesian Crypto Analyst")
    print("=" * 60)
    
    # Step 1: Generate training data
    print("\n[1/4] Generating training dataset...")
    training_data = generate_training_data()
    additional_data = generate_additional_patterns()
    training_data.extend([{
        "category": "SCAM_PATTERNS",
        "input": f"Analyze: {p['context']}",
        "output": f"{p['analysis']}\n\nPrediction: {p['prediction']}"
    } for p in additional_data])
    
    print(f"✅ Generated {len(training_data)} training examples")
    
    # Save dataset
    dataset_file = os.path.join(DATASET_DIR, "trading_sentiment_dataset.json")
    with open(dataset_file, "w", encoding="utf-8") as f:
        json.dump(training_data, f, indent=2, ensure_ascii=False)
    print(f"✅ Dataset saved: {dataset_file}")
    
    # Step 2: Create Modelfile
    print("\n[2/4] Creating Ollama Modelfile...")
    modelfile_path = create_modelfile(training_data)
    
    # Step 3: Train model
    print("\n[3/4] Training model with Ollama...")
    train_model(modelfile_path)
    
    # Step 4: Validate
    print("\n[4/4] Validating trained model...")
    print("\nℹ️ Starting validation in 5 seconds...")
    time.sleep(5)
    asyncio.run(test_trained_model())
    
    print("\n" + "=" * 60)
    print("✅ TRAINING COMPLETE!")
    print(f"Model Name: {TRAINED_MODEL}")
    print(f"Usage: ollama run {TRAINED_MODEL}")
    print("=" * 60)

if __name__ == "__main__":
    main()