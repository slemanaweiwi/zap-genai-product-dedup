# Quick Testing Guide

The pipeline always writes **one** file: **`output/deduped_products.csv`** (overwritten each run).

## 1) Rules-only (no AI)

Clears the API key for this session, then runs:

```powershell
Set-Location C:\Users\LENOVO\Desktop\zap
Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
python src/main.py --input data/edge_cases_products.csv --output output/deduped_products.csv
```

Open **`output/deduped_products.csv`** for results.

## 2) With AI (`.env` has `OPENAI_API_KEY`)

```powershell
Set-Location C:\Users\LENOVO\Desktop\zap
python src/main.py --input data/edge_cases_products.csv --output output/deduped_products.csv
```

Same output path; optional AI verification runs when the key is loaded from `.env`.

## 3) Default sample input

```powershell
Set-Location C:\Users\LENOVO\Desktop\zap
python src/main.py
```

Uses `data/input_products.csv` → **`output/deduped_products.csv`**.

## 4) Automated tests

```powershell
Set-Location C:\Users\LENOVO\Desktop\zap
python -m pytest tests -v
```

Tests do not use `output/deduped_products.csv` (they use temp files or fixtures).
