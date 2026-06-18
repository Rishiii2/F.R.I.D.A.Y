import os
os.environ["WANDB_DISABLED"] = "true" # Disable W&B login prompt
import torch
for attr in ["int1", "int2", "int3", "int4", "int5", "int6", "int7", "uint1", "uint2", "uint3", "uint4", "uint5", "uint6", "uint7"]:
    if not hasattr(torch, attr):
        setattr(torch, attr, torch.int8) # Temporary patch for PyTorch 2.5.1 compatibility
from unsloth import FastLanguageModel
import torch
from datasets import load_dataset
from trl import SFTTrainer
from transformers import TrainingArguments

# 1. Configuration
max_seq_length = 2048 # Adjust based on VRAM (2048 is safe for 8GB VRAM)
dtype = None # Auto detection
load_in_4bit = True # Use 4bit quantization to reduce memory usage

print("🚀 Step 1: Loading Base Model (Mistral 7B)...")
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/mistral-7b-instruct-v0.2-bnb-4bit",
    max_seq_length = max_seq_length,
    dtype = dtype,
    load_in_4bit = load_in_4bit,
)

print("🧠 Step 2: Attaching LoRA Adapters (Making the brain trainable)...")
model = FastLanguageModel.get_peft_model(
    model,
    r = 16, # Choose any number > 0 ! Suggested 8, 16, 32, 64, 128
    target_modules = ["q_proj", "k_proj", "v_proj", "o_proj",
                      "gate_proj", "up_proj", "down_proj",],
    lora_alpha = 16,
    lora_dropout = 0, # Supports any, but = 0 is optimized
    bias = "none",    # Supports any, but = "none" is optimized
    use_gradient_checkpointing = "unsloth", # True or "unsloth" for very long context
    random_state = 3407,
    use_rslora = False,
    loftq_config = None,
)

print("📚 Step 3: Loading Dataset (Teaching it logic & instructions)...")
alpaca_prompt = """Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{}

### Input:
{}

### Response:
{}"""

EOS_TOKEN = tokenizer.eos_token
def formatting_prompts_func(examples):
    instructions = examples["instruction"]
    inputs       = examples["input"]
    outputs      = examples["output"]
    texts = []
    for instruction, input, output in zip(instructions, inputs, outputs):
        text = alpaca_prompt.format(instruction, input, output) + EOS_TOKEN
        texts.append(text)
    return { "text" : texts, }

# We use the Alpaca-cleaned dataset which has 51k high-quality reasoning/instruction pairs
dataset = load_dataset("yahma/alpaca-cleaned", split = "train")
dataset = dataset.map(formatting_prompts_func, batched = True,)

print("🔥 Step 4: Starting the Training Engine...")
trainer = SFTTrainer(
    model = model,
    tokenizer = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "text",
    max_seq_length = max_seq_length,
    dataset_num_proc = 2,
    packing = False, # Can make training 5x faster for short sequences
    args = TrainingArguments(
        per_device_train_batch_size = 2,
        gradient_accumulation_steps = 4,
        warmup_steps = 5,
        max_steps = 60, # Change this to 0 and set num_train_epochs = 1 for a full run (takes hours)
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 1,
        optim = "adamw_8bit",
        weight_decay = 0.01,
        lr_scheduler_type = "linear",
        seed = 3407,
        output_dir = "outputs",
    ),
)

print("⚡ TRAINING COMMENCING... (Your GPU fans are going to spin up!)")
trainer_stats = trainer.train()

print("💾 Step 5: Exporting custom model for F.R.I.D.A.Y to use...")
# Save locally first
model.save_pretrained("friday_lora_model") 
tokenizer.save_pretrained("friday_lora_model")

# Export to GGUF format (Q4_K_M is the standard balanced 4-bit format)
print("📦 Packaging into GGUF format (this takes a few minutes)...")
model.save_pretrained_gguf("friday-v2", tokenizer, quantization_method = "q4_k_m")

print("✅ Training Complete! The model is saved in the 'friday-v2' folder.")
print("Next step: Import it into Ollama!")
