# aicheck

Local AI-text checker on Open Pangram (EditLens, RoBERTa-large). Runs on your Mac, nothing uploaded.
Non-commercial use only (CC BY-NC-SA 4.0).

## Install (once, about 5 min)

    cd ~/Downloads/aicheck
    HF_TOKEN=hf_xxx bash install.sh

## Use

- Double-click "AI Check" on the Desktop: opens http://127.0.0.1:7860, paste text, Cmd+Enter.
- Terminal: `~/.local/bin/aicheck draft.md` or `pbpaste | ~/.local/bin/aicheck -`

## Self-host your own copy

1. Accept the terms on huggingface.co/pangram/editlens_roberta-large.
2. `HF_TOKEN=hf_... python export_onnx.py --push you/aicheck-editlens-int8` (private repo).
3. Render web service, Standard plan (2 GB): build `pip install -r requirements.txt`, start `python aicheck.py`, env `AICHECK_SERVER=1`, `HF_TOKEN`, `AICHECK_PASSWORD`, `AICHECK_ONNX_REPO=you/aicheck-editlens-int8`.
4. Chrome: load `extension/` unpacked, set server URL and password in its popup.

## Hosted (Render)

Start command `python aicheck.py` with env `AICHECK_SERVER=1`, `HF_TOKEN` (read access to rahulxc/aicheck-editlens-int8), `AICHECK_PASSWORD`. Uses the int8 ONNX export (corr 0.998 with fp32, 96% same band), about 950 MB RAM, so Render Standard (2 GB).

## Bands

Calibration: 200 human texts (60 Wikipedia from the 2022-03 dump, 60 Project Gutenberg, 80 Pangram test human) vs 44 current Claude texts (20 encyclopedia, 10 fiction, 10 plain-style notes, 4 chat replies).

| Score | Verdict | Human texts | AI texts |
|---|---|---|---|
| < 0.05 | likely human | 146/200 (73%) | 3/44 (7%) |
| 0.05 - 0.30 | can't tell | 53/200 (26%) | 13/44 (30%) |
| >= 0.30 | likely AI | 1/200 (0.5%) | 28/44 (64%) |

AUROC 0.94. By AI type: encyclopedia 0.985, modern fiction 1.00, plain notes 0.93, chat replies 0.89, period-style fiction 0.77. Under 75 words = too short.
