# aicheck

Local AI-text checker on Open Pangram (EditLens, RoBERTa-large). Runs on your Mac, nothing uploaded.
Non-commercial use only (CC BY-NC-SA 4.0).

## Run it on your own computer (Mac, about 5 min once)

1. Accept the model terms on huggingface.co/pangram/editlens_roberta-large (auto-approved), then make a read token at huggingface.co/settings/tokens.
2. `git clone https://github.com/vibedatascience/aicheck && cd aicheck && bash install.sh` (asks for the token, downloads about 1.4 GB of weights).
3. Double-click "AI Check" on the Desktop. It serves http://127.0.0.1:7860 (paste text there, or use the extension). Keep it open while you browse.
4. Chrome: chrome://extensions > Developer mode > Load unpacked > `extension/`. It talks to 127.0.0.1:7860 by default, no password.

Terminal: `~/.local/bin/aicheck draft.md` or `pbpaste | ~/.local/bin/aicheck -`. Nothing leaves your computer. Uses Apple GPU (MPS) when available, about 1-2 s per post.

## Optional: a server instead

If you want it on a server, export int8 ONNX to a private HF repo (`HF_TOKEN=hf_... python export_onnx.py --push you/aicheck-editlens-int8`), then run `python aicheck.py` with env `AICHECK_SERVER=1`, `HF_TOKEN`, `AICHECK_PASSWORD`, `AICHECK_ONNX_REPO=you/aicheck-editlens-int8` on a box with 2 GB RAM. Set the server URL and password in the extension popup.

## Bands

Calibration: 200 human texts (60 Wikipedia from the 2022-03 dump, 60 Project Gutenberg, 80 Pangram test human) vs 44 current Claude texts (20 encyclopedia, 10 fiction, 10 plain-style notes, 4 chat replies).

| Score | Verdict | Human texts | AI texts |
|---|---|---|---|
| < 0.05 | likely human | 146/200 (73%) | 3/44 (7%) |
| 0.05 - 0.30 | can't tell | 53/200 (26%) | 13/44 (30%) |
| >= 0.30 | likely AI | 1/200 (0.5%) | 28/44 (64%) |

AUROC 0.94. By AI type: encyclopedia 0.985, modern fiction 1.00, plain notes 0.93, chat replies 0.89, period-style fiction 0.77. Under 75 words = too short.
