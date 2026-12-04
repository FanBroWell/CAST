# Supplementary Code

Supplementary code for the parts of the paper beyond the main experiment: further experiments, such as the crisis evaluation and the ablation studies, and the figures. It currently covers **Table III** and **Figures 3–4**, and will be updated as more code is added.

This folder is optional. The main results need only `experiments/`, `src/`, `data/` and `requirements.txt` (see the [top-level README](../README.md)); the scripts here use `src/` and `data/raw/` without changing them, and write their results inside this folder.

## Contents

| File | Content |
| --- | --- |
| `table3_crisis.py` | Table III: the crisis windows, and the Market, BLSW, CSM, CKF and CAST rows |
| `figures/fig3_risk_return.py` | Figure 3 |
| `figures/fig4_mdd_bars.py` | Figure 4 |
| `figures/table2_values.py`, `figures/style.py` | Table II as printed (the data of Figures 3–4), and the plot style |
| `results/` | Output of `table3_crisis.py` |

## Run

```bash
pip install -r requirements.txt matplotlib   # once, from the repository root

# from this folder
python3 table3_crisis.py              # Table III, about 11 min on an 8-core laptop (one market: add its name, e.g. NASDAQ)
python3 figures/fig3_risk_return.py   # Figure 3, a few seconds
python3 figures/fig4_mdd_bars.py      # Figure 4, a few seconds
```
Everything runs on CPU and is deterministic. 