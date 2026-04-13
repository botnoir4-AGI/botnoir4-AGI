"""
╔══════════════════════════════════════════════════════════════════╗
║  TRADE MEMORY V2 — Umbra Hunter V12                              ║
║  Fix: Context builder yang benar (LOSS = HINDARI, bukan BUY)    ║
║  Fix: Token repeat tracking (BLOB dibeli 5x tetap loss)          ║
║  New: Export ke JSONL untuk fine-tuning model Ollama lokal       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import sqlite3, json, time, logging
from pathlib import Path
from datetime import datetime

logger  = logging.getLogger("UmbraV12.Memory")
DB_PATH = Path("memory/trade_memory.db")


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c    = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp        INTEGER,
            token_address    TEXT,
            token_symbol     TEXT,
            entry_price      REAL,
            exit_price       REAL,
            profit_pct       REAL,
            pnl_sol          REAL,
            hold_minutes     REAL,
            exit_reason      TEXT,
            ai_confidence    REAL,
            ai_reason        TEXT,
            liquidity_usd    REAL,
            volume_24h       REAL,
            change_m5        REAL,
            change_h1        REAL,
            change_h6        REAL,
            change_h24       REAL,
            buy_sell_ratio   REAL,
            vol_acceleration REAL,
            pair_age_h       REAL,
            outcome          TEXT,
            is_paper         INTEGER DEFAULT 1
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS danger_patterns (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            token_address TEXT UNIQUE,
            token_symbol  TEXT,
            danger_type   TEXT,
            detected_at   INTEGER,
            loss_count    INTEGER DEFAULT 1,
            notes         TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS token_stats (
            token_address  TEXT PRIMARY KEY,
            token_symbol   TEXT,
            total_trades   INTEGER DEFAULT 0,
            wins           INTEGER DEFAULT 0,
            losses         INTEGER DEFAULT 0,
            avg_profit_pct REAL DEFAULT 0,
            last_traded    INTEGER
        )
    """)

    # Pola kondisi yang TERBUKTI menghasilkan WIN
    c.execute("""
        CREATE TABLE IF NOT EXISTS winning_patterns (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp        INTEGER,
            token_symbol     TEXT,
            profit_pct       REAL,
            change_m5        REAL,
            change_h1        REAL,
            buy_sell_ratio   REAL,
            vol_acceleration REAL,
            pair_age_h       REAL,
            liquidity_usd    REAL
        )
    """)

    conn.commit()
    conn.close()
    logger.info(f"[MEMORY] DB siap: {DB_PATH}")


class TradeMemory:
    def __init__(self):
        init_db()

    def _conn(self):
        return sqlite3.connect(DB_PATH)

    # ─── SIMPAN TRADE ────────────────────────────────────────────────────

    def record_trade(self, token_address, token_symbol, entry_price, exit_price,
                     hold_minutes, exit_reason, ai_confidence, ai_reason,
                     market_data, pnl_sol, is_paper=True):

        pct     = (exit_price - entry_price) / entry_price * 100 if entry_price else 0
        outcome = "WIN" if pct > 1.0 else ("LOSS" if pct < -1.0 else "BREAK_EVEN")

        conn = self._conn()
        c    = conn.cursor()

        c.execute("""
            INSERT INTO trades (
                timestamp, token_address, token_symbol,
                entry_price, exit_price, profit_pct, pnl_sol,
                hold_minutes, exit_reason, ai_confidence, ai_reason,
                liquidity_usd, volume_24h, change_m5, change_h1,
                change_h6, change_h24, buy_sell_ratio, vol_acceleration,
                pair_age_h, outcome, is_paper
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            int(time.time()), token_address, token_symbol,
            entry_price, exit_price, pct, pnl_sol,
            hold_minutes, exit_reason, ai_confidence, ai_reason,
            market_data.get("liquidity",0), market_data.get("volume_24h",0),
            market_data.get("change_m5",0), market_data.get("change_h1",0),
            market_data.get("change_h6",0), market_data.get("change_h24",0),
            market_data.get("buy_sell_ratio",0), market_data.get("vol_acceleration",0),
            market_data.get("pair_age_h",0), outcome, 1 if is_paper else 0
        ))

        # Update statistik per token
        c.execute("""
            INSERT INTO token_stats (token_address, token_symbol, total_trades, wins, losses, avg_profit_pct, last_traded)
            VALUES (?,?,1,?,?,?,?)
            ON CONFLICT(token_address) DO UPDATE SET
                total_trades   = total_trades + 1,
                wins           = wins + ?,
                losses         = losses + ?,
                avg_profit_pct = (avg_profit_pct * total_trades + ?) / (total_trades + 1),
                last_traded    = ?
        """, (
            token_address, token_symbol,
            1 if outcome=="WIN" else 0, 1 if outcome=="LOSS" else 0,
            pct, int(time.time()),
            1 if outcome=="WIN" else 0, 1 if outcome=="LOSS" else 0,
            pct, int(time.time()),
        ))

        # Simpan pola WIN yang signifikan
        if outcome == "WIN" and pct >= 3.0:
            c.execute("""
                INSERT INTO winning_patterns
                    (timestamp, token_symbol, profit_pct, change_m5, change_h1,
                     buy_sell_ratio, vol_acceleration, pair_age_h, liquidity_usd)
                VALUES (?,?,?,?,?,?,?,?,?)
            """, (
                int(time.time()), token_symbol, pct,
                market_data.get("change_m5",0), market_data.get("change_h1",0),
                market_data.get("buy_sell_ratio",0), market_data.get("vol_acceleration",0),
                market_data.get("pair_age_h",0), market_data.get("liquidity",0),
            ))

        # Tandai bahaya
        if pct <= -8.0 and hold_minutes <= 5.0:
            self._flag(c, token_address, token_symbol, "RUGPULL",
                       f"Loss {pct:.1f}% dalam {hold_minutes:.1f} menit")
        elif pct <= -5.0 and market_data.get("change_m5", 0) <= -5.0:
            self._flag(c, token_address, token_symbol, "DUMP",
                       f"Dump m5={market_data.get('change_m5')}%")

        # [FIX] Tandai token yang loss >= 3x — meski bukan rugpull klasik
        c.execute("SELECT losses FROM token_stats WHERE token_address=?", (token_address,))
        row = c.fetchone()
        if row and row[0] >= 3 and outcome == "LOSS":
            self._flag(c, token_address, token_symbol, "REPEAT_LOSS",
                       f"Loss {row[0]}x — token tidak reliable")

        conn.commit()
        conn.close()
        logger.info(f"[MEMORY] {token_symbol} | {outcome} | {pct:+.2f}%")

    def _flag(self, cursor, addr, sym, dtype, notes):
        cursor.execute("""
            INSERT INTO danger_patterns (token_address, token_symbol, danger_type, detected_at, loss_count, notes)
            VALUES (?,?,?,?,1,?)
            ON CONFLICT(token_address) DO UPDATE SET
                loss_count  = loss_count + 1,
                danger_type = ?,
                notes       = ?
        """, (addr, sym, dtype, int(time.time()), notes, dtype, notes))
        logger.warning(f"[MEMORY] ⚠️  {sym} → {dtype}: {notes}")

    # ─── CEK BAHAYA ──────────────────────────────────────────────────────

    def is_dangerous(self, token_address: str):
        conn = self._conn()
        c    = conn.cursor()
        c.execute("SELECT danger_type, notes FROM danger_patterns WHERE token_address=?",
                  (token_address,))
        row = c.fetchone()
        conn.close()
        return (True, f"{row[0]}: {row[1]}") if row else (False, "")

    def count_trades(self) -> int:
        conn = self._conn()
        c    = conn.cursor()
        c.execute("SELECT COUNT(*) FROM trades")
        n = c.fetchone()[0]
        conn.close()
        return n or 0

    # ─── CONTEXT UNTUK AI — DIFIX TOTAL ──────────────────────────────────

    def get_context_for_ai(self, token_address: str, market_data: dict) -> str:
        """
        [FIX BLINDSPOT 1]
        WIN  → "kondisi ini LAYAK BUY"
        LOSS → "kondisi ini HARUS DIHINDARI"
        Dua bagian DIPISAH JELAS agar AI tidak bingung membaca loss sebagai sinyal BUY.
        """
        conn = self._conn()
        c    = conn.cursor()
        m5   = market_data.get("change_m5", 0)
        h1   = market_data.get("change_h1", 0)

        # Statistik global 7 hari
        c.execute("""
            SELECT COUNT(*),
                   SUM(CASE WHEN outcome='WIN' THEN 1 ELSE 0 END),
                   AVG(profit_pct),
                   AVG(CASE WHEN outcome='WIN'  THEN profit_pct END),
                   AVG(CASE WHEN outcome='LOSS' THEN profit_pct END)
            FROM trades WHERE timestamp > ?
        """, (int(time.time()) - 7*86400,))
        gs = c.fetchone()

        # WIN patterns mirip kondisi sekarang
        c.execute("""
            SELECT profit_pct, change_m5, change_h1, buy_sell_ratio, vol_acceleration
            FROM winning_patterns
            WHERE change_m5 BETWEEN ? AND ?
              AND change_h1 BETWEEN ? AND ?
            ORDER BY profit_pct DESC LIMIT 5
        """, (m5-4, m5+4, h1-10, h1+10))
        wins = c.fetchall()

        # LOSS patterns mirip kondisi sekarang
        c.execute("""
            SELECT profit_pct, change_m5, change_h1, buy_sell_ratio, exit_reason
            FROM trades
            WHERE outcome='LOSS'
              AND change_m5 BETWEEN ? AND ?
              AND change_h1 BETWEEN ? AND ?
            ORDER BY timestamp DESC LIMIT 5
        """, (m5-4, m5+4, h1-10, h1+10))
        losses = c.fetchall()

        # Riwayat token ini
        c.execute("""
            SELECT total_trades, wins, losses, avg_profit_pct
            FROM token_stats WHERE token_address=?
        """, (token_address,))
        tok = c.fetchone()

        conn.close()

        lines = ["=== PANDUAN MEMORI TRADING ==="]

        if gs and gs[0] > 0:
            t, w, avg, aw, al = gs
            wr = (w/t*100) if t else 0
            lines.append(
                f"📊 7 hari: {t} trade | win {wr:.0f}% | "
                f"avg {avg:+.2f}% (WIN avg {aw or 0:+.2f}%, LOSS avg {al or 0:+.2f}%)"
            )

        if tok and tok[0] > 0:
            tt, tw, tl, ta = tok
            lines.append(f"🪙 Token ini: {tt}x traded | {tw}W {tl}L | avg {ta:+.2f}%")
            if tl >= 2:
                lines.append(f"  ⚠️  Token ini loss {tl}x — PERTIMBANGKAN SKIP")

        # ── WIN patterns → acuan BUY ──
        if wins:
            lines.append("\n✅ KONDISI YANG TERBUKTI PROFIT (jadikan acuan BUY):")
            for w in wins:
                lines.append(
                    f"  + profit {w[0]:+.2f}% | "
                    f"m5={w[1]:+.1f}% h1={w[2]:+.1f}% ratio={w[3]:.1f} vacc={w[4]:.1f}x"
                )
        else:
            lines.append("\n✅ Belum ada WIN pattern serupa — berhati-hati")

        # ── LOSS patterns → harus dihindari ──
        if losses:
            lines.append("\n❌ KONDISI YANG TERBUKTI RUGI (JANGAN BUY jika kondisi mirip ini):")
            for l in losses:
                lines.append(
                    f"  - loss {l[0]:+.2f}% | "
                    f"m5={l[1]:+.1f}% h1={l[2]:+.1f}% ratio={l[3]:.1f} | {l[4]}"
                )
            lines.append("  → Jika data token saat ini menyerupai baris di atas, pilih SKIP!")
        else:
            lines.append("\n❌ Belum ada LOSS pattern serupa")

        lines.append("=" * 40)
        return "\n".join(lines)

    # ─── EXPORT FINE-TUNE ────────────────────────────────────────────────

    def export_finetune_data(self, output_path: str = "memory/finetune_data.jsonl",
                             min_trades: int = 20) -> int:
        """
        Export data trade ke JSONL untuk fine-tuning model Ollama.
        Setiap baris = 1 contoh training (prompt + response BENAR berdasarkan outcome nyata).
        """
        conn = self._conn()
        c    = conn.cursor()
        c.execute("""
            SELECT token_symbol, entry_price, exit_price, profit_pct,
                   change_m5, change_h1, change_h24, buy_sell_ratio,
                   vol_acceleration, pair_age_h, liquidity_usd, volume_24h,
                   outcome, exit_reason, hold_minutes
            FROM trades ORDER BY timestamp ASC
        """)
        rows = c.fetchall()
        conn.close()

        if len(rows) < min_trades:
            logger.warning(f"[FINETUNE] Butuh min {min_trades} trade, baru ada {len(rows)}")
            return 0

        Path(output_path).parent.mkdir(exist_ok=True)
        count = 0

        with open(output_path, "w", encoding="utf-8") as f:
            for r in rows:
                sym, entry, exit_p, pct, m5, h1, h24, ratio, vacc, age, liq, vol24, outcome, exit_r, hold = r

                prompt = (
                    f"Analisis token Solana {sym}:\n"
                    f"Liquidity: ${liq:,.0f} | Vol24h: ${vol24:,.0f}\n"
                    f"Change 5m/1h/24h: {m5:+.2f}%/{h1:+.2f}%/{h24:+.2f}%\n"
                    f"Buy/Sell ratio: {ratio:.2f} | Vol accel: {vacc:.2f}x\n"
                    f"Pair age: {age:.1f} jam\n"
                    f"Apakah harga naik >= 4% dalam 15 menit? Jawab JSON saja."
                )

                if outcome == "WIN":
                    conf   = min(0.95, 0.65 + pct/20)
                    reason = (
                        f"Momentum positif: m5={m5:+.1f}% h1={h1:+.1f}% "
                        f"ratio={ratio:.1f} vacc={vacc:.1f}x — "
                        f"terbukti profit {pct:+.2f}%"
                    )
                    resp = json.dumps({
                        "action": "BUY",
                        "prediction_confidence": round(conf, 2),
                        "reason": reason,
                        "target_price_usd": round(exit_p, 10)
                    })
                else:
                    conf   = min(0.95, 0.65 + abs(pct)/20)
                    if "RUGPULL" in exit_r or "PRICE_GONE" in exit_r:
                        reason = f"Token rugpull/hilang dalam {hold:.1f}m — loss {pct:+.2f}%. SKIP."
                    else:
                        reason = (
                            f"Kondisi tidak mendukung: m5={m5:+.1f}% h1={h1:+.1f}% "
                            f"ratio={ratio:.1f} — loss {pct:+.2f}%"
                        )
                    resp = json.dumps({
                        "action": "SKIP",
                        "prediction_confidence": round(conf, 2),
                        "reason": reason,
                        "target_price_usd": 0.0
                    })

                obj = {
                    "messages": [
                        {"role": "system",    "content": "Kamu adalah AI trading expert Solana meme coin. Analisis data pasar lalu jawab BUY atau SKIP dalam format JSON."},
                        {"role": "user",      "content": prompt},
                        {"role": "assistant", "content": resp}
                    ]
                }
                f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                count += 1

        self._write_readme(output_path, count)
        logger.info(f"[FINETUNE] ✅ {count} sampel → {output_path}")
        return count

    def _write_readme(self, jsonl_path: str, count: int):
        txt = f"""# PANDUAN FINE-TUNE MODEL LOKAL

Data: {jsonl_path} ({count} sampel)

## KAPAN FINE-TUNE?
Tunggu minimal 200+ sampel untuk hasil yang berarti.
Jalankan ulang export setiap ada 50 trade baru.

## CARA FINE-TUNE (Opsi termudah — Unsloth, butuh GPU/Colab)
```bash
pip install unsloth
# Lalu ikuti notebook: https://github.com/unslothai/unsloth
# Load model qwen2.5-coder:3b, fine-tune dengan file JSONL ini
```

## CARA PAKAI MODEL BARU DI SCRIPT
```bash
# Setelah fine-tune, export model ke GGUF lalu:
ollama create umbra-trader-v1 -f Modelfile
# Ganti MODEL_NAME="umbra-trader-v1" di umbra_hunter_v12.py
```

## EXPORT MANUAL
```python
from trade_memory import TradeMemory
TradeMemory().export_finetune_data()
```
"""
        Path("memory/FINETUNE_README.md").write_text(txt, encoding="utf-8")

    # ─── SUMMARY ─────────────────────────────────────────────────────────

    def print_summary(self):
        conn = self._conn()
        c    = conn.cursor()
        c.execute("""
            SELECT COUNT(*), SUM(CASE WHEN outcome='WIN' THEN 1 ELSE 0 END),
                   SUM(CASE WHEN outcome='LOSS' THEN 1 ELSE 0 END),
                   SUM(pnl_sol), AVG(profit_pct)
            FROM trades
        """)
        row = c.fetchone()
        c.execute("SELECT COUNT(*) FROM danger_patterns")
        d = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM winning_patterns")
        w = c.fetchone()[0]
        conn.close()

        if row and row[0]:
            t, wn, l, pnl, avg = row
            wr = (wn/t*100) if t else 0
            logger.info("╔══════════════════════════════════════════╗")
            logger.info("║        RINGKASAN MEMORY TOTAL            ║")
            logger.info(f"║  Trade total  : {t:<26}║")
            logger.info(f"║  WIN / LOSS   : {wn or 0} / {l or 0:<22}║")
            logger.info(f"║  Win rate     : {wr:<26.1f}║")
            logger.info(f"║  P&L (est)    : {pnl or 0:<+26.4f}║")
            logger.info(f"║  Blacklist    : {d:<26}║")
            logger.info(f"║  WIN patterns : {w:<26}║")
            logger.info("╚══════════════════════════════════════════╝")
        else:
            logger.info("[MEMORY] Belum ada data")
