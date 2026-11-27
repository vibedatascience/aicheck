#!/usr/bin/env python3
"""Export Open Pangram (EditLens RoBERTa-large) to int8 ONNX for cheap CPU hosting.

1. Accept the terms at https://huggingface.co/pangram/editlens_roberta-large (auto-approved).
2. pip install torch transformers onnx onnxruntime huggingface_hub
3. HF_TOKEN=hf_... python export_onnx.py [--push your-name/aicheck-editlens-int8]

Writes onnx/model_int8.onnx (~357 MB) and onnx/tokenizer.json. With --push it uploads both to a
PRIVATE Hugging Face repo, which is what the server downloads at startup (AICHECK_ONNX_REPO).
Keep that repo private: the weights are CC BY-NC-SA 4.0, non-commercial.

On 240 held-out texts the int8 model correlates 0.998 with full precision and lands 96% of
texts in the same band.
"""
import argparse
import os

import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--push", help="private HF repo id to upload to, e.g. you/aicheck-editlens-int8")
args = ap.parse_args()

os.makedirs("onnx", exist_ok=True)
model = AutoModelForSequenceClassification.from_pretrained("pangram/editlens_roberta-large").eval()
tok = AutoTokenizer.from_pretrained("FacebookAI/roberta-large")
tok.save_pretrained("onnx")
enc = tok(["hello world"] * 2, return_tensors="pt", padding=True)
torch.onnx.export(model, (enc["input_ids"], enc["attention_mask"]), "onnx/model_fp32.onnx",
                  input_names=["input_ids", "attention_mask"], output_names=["logits"],
                  dynamic_axes={"input_ids": {0: "b", 1: "s"}, "attention_mask": {0: "b", 1: "s"}, "logits": {0: "b"}},
                  opset_version=17, dynamo=False)
quantize_dynamic("onnx/model_fp32.onnx", "onnx/model_int8.onnx", weight_type=QuantType.QInt8)
os.remove("onnx/model_fp32.onnx")
print("wrote onnx/model_int8.onnx", round(os.path.getsize("onnx/model_int8.onnx") / 1e6), "MB")

if args.push:
    from huggingface_hub import create_repo, upload_file
    create_repo(args.push, private=True, exist_ok=True)
    for f in ("model_int8.onnx", "tokenizer.json"):
        upload_file(path_or_fileobj=f"onnx/{f}", path_in_repo=f, repo_id=args.push)
    print("pushed to", args.push, "(private)")
