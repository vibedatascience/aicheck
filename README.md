# aicheck

Local AI-text checker on Open Pangram (EditLens, RoBERTa-large). Runs on your Mac, nothing uploaded.
Non-commercial use only (CC BY-NC-SA 4.0).

## Install (once, about 5 min)

    cd ~/Downloads/aicheck
    HF_TOKEN=hf_xxx bash install.sh

## Use

- Double-click "AI Check" on the Desktop: opens http://127.0.0.1:7860, paste text, Cmd+Enter.
- Terminal: `~/.local/bin/aicheck draft.md` or `pbpaste | ~/.local/bin/aicheck -`

## Hosted (Render)

Start command `python aicheck.py` with env `AICHECK_SERVER=1`, `HF_TOKEN` (read access to rahulxc/aicheck-editlens-int8), `AICHECK_PASSWORD`. Uses the int8 ONNX export (corr 0.998 with fp32, 96% same band), about 950 MB RAM, so Render Standard (2 GB).

## Bands (set on 240 held-out texts from pangram/editlens_iclr)

| Score | Verdict | Human | AI-edited | AI-generated |
|---|---|---|---|---|
| < 0.10 | human | 89% | 11% | 0% |
| 0.10 - 0.25 | unclear | 11% | 15% | 0% |
| 0.25 - 0.70 | AI-edited | 0% | 55% | 1% |
| >= 0.70 | AI-generated | 0% | 19% | 99% |

AUROC human vs AI-generated 1.00, human vs AI-edited 0.95. Under 75 words = too short.
