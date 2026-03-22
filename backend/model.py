"""
model.py — MAXIMUM SPEED optimized for low-end CPU laptops.

Qwen2.5-Coder-0.5B-Instruct with INT8 quantization + greedy decoding.
"""

import re
import torch
import torch.quantization
from transformers import AutoModelForCausalLM, AutoTokenizer

# ─── Configuration ──────────────────────────────────────────────
MODEL_NAME = "Qwen/Qwen2.5-Coder-0.5B-Instruct"
MAX_NEW_TOKENS = 256  # Shorter = faster

# ─── Model Loading (CPU + INT8 Quantized) ──────────────────────
print(f"[model.py] Loading model: {MODEL_NAME} (CPU + INT8 quantized) ...")

_tokenizer = None
_model = None

try:
    _tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        trust_remote_code=True,
        local_files_only=True,
    )

    _model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float32,
        device_map="cpu",
        trust_remote_code=True,
        local_files_only=True,
    )
    _model.eval()

    # ── INT8 Dynamic Quantization (2-3x faster on CPU) ──
    _model = torch.quantization.quantize_dynamic(
        _model,
        {torch.nn.Linear},  # Quantize all linear layers
        dtype=torch.qint8,
    )

    print("[model.py] ✅ Model loaded + quantized to INT8! (FAST MODE)")

except Exception as exc:
    _tokenizer = None
    _model = None
    print(f"[model.py] ❌ Model failed to load: {exc}")


# ─── Helpers ────────────────────────────────────────────────────
def _strip_fences(text: str) -> str:
    text = re.sub(r"^```[a-zA-Z]*\n?", "", text.strip())
    text = re.sub(r"\n?```\s*$", "", text.strip())
    return text.strip()


# ─── Public API ─────────────────────────────────────────────────
def generate_code(prompt: str, language: str, explain: bool) -> str:
    if _model is None or _tokenizer is None:
        return "// Error: Model not loaded."

    # Short system prompts = faster tokenization
    if explain:
        system = "Write working code, then briefly explain it."
    else:
        system = "Reply with ONLY raw code. No explanations. No markdown."

    user_msg = f"{language}: {prompt}"

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user_msg},
    ]

    try:
        input_text = _tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = _tokenizer(input_text, return_tensors="pt")

        # inference_mode is faster than no_grad
        with torch.inference_mode():
            output_ids = _model.generate(
                **inputs,
                max_new_tokens=MAX_NEW_TOKENS,
                do_sample=False,          # Greedy = fastest
                repetition_penalty=1.1,
            )

        generated_ids = output_ids[0][inputs["input_ids"].shape[-1]:]
        result = _tokenizer.decode(generated_ids, skip_special_tokens=True).strip()

        if not explain:
            result = _strip_fences(result)

        return result

    except Exception as exc:
        return f"// Error: {exc}"
