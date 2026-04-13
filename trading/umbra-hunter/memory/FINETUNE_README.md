# PANDUAN FINE-TUNE MODEL LOKAL

Data: memory/finetune_data.jsonl (84 sampel)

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
