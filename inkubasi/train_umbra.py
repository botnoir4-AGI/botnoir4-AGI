from unsloth import FastLanguageModel
import torch
from datasets import load_dataset
from trl import SFTTrainer
from transformers import TrainingArguments

# 1. Load Model (Versi Llama-3 8B 4-bit adalah yang paling stabil di 8GB)
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/llama-3-8b-bnb-4bit", 
    max_seq_length = 512,
    load_in_4bit = True,
)

# 2. Tambahkan LoRA Adapters (Ini yang bikin dia 'Emergent')
model = FastLanguageModel.get_peft_model(
    model,
    r = 16, 
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_alpha = 16,
    lora_dropout = 0,
    bias = "none",
)

# 3. Load Dataset kamu
dataset = load_dataset("json", data_files="dataset.json", split="train")

# 4. Setup Training (Optimasi RAM 8GB)
trainer = SFTTrainer(
    model = model,
    train_dataset = dataset,
    dataset_text_field = "output", # Fokus pada hasil akhir
    max_seq_length = 512,
    args = TrainingArguments(
        per_device_train_batch_size = 1, # Paling kecil biar gak crash
        gradient_accumulation_steps = 4,
        max_steps = 60, # Biar cepet
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        logging_steps = 1,
        output_dir = "outputs",
    ),
)

# 5. EXECUTE TRAINING
trainer.train()

# 6. Save Model Hasil Training
model.save_pretrained_gguf("umbra_emergent_model", tokenizer, quantization_method = "q4_k_m")
print("[SUCCESS] Model Emergent tersimpan dalam format GGUF!")