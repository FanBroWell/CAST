"""Table III: the crisis windows, and the maximum drawdown of Market, BLSW,
CSM, CKF and CAST inside them.

Run from this folder:

    python3 table3_crisis.py            # all four markets, in parallel
    python3 table3_crisis.py NASDAQ     # one market

Writes results/table3_windows.csv and results/table3_mdd.csv next to this
file, and checks the table against the values published in the paper.
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from src.backtest import backtest_cokf_raw, backtest_panel_raw  # noqa: E402
from src.filter.cokf import CrossAssetCollaborativeKF, estimate_rho_raw  # noqa: E402
from src.filter.single_ckf import CollaborativeKF, calibrate_sigma_raw  # noqa: E402
from src.metrics import max_drawdown  # noqa: E402
from src.mpc import PaperMPC  # noqa: E402

DATA_DIR = ROOT / "data" / "raw"
RESULTS_DIR = HERE / "results"

DATASETS = ("NASDAQ", "CSI300", "TPX100", "Global30")
METHODS = ("Market", "BLSW", "CSM", "CKF", "CAST")
CAL_END = "2010-01-01"   # the test window starts on the first trading day from this date
V_0 = 1000.0

# Calendar brackets. The window inside each one is found from the Market portfolio.
CRISES = {
    "COVID-19 (2020)": ("2020-01-01", "2020-12-31"),
    "Rate-hike (2022)": ("2022-01-01", "2023-12-31"),
}

# BLSW and CSM
LOOKBACK = 20    # ranking window (trading days)
CSM_SKIP = 5     # CSM leaves out the most recent 5 days
TOP_G = 5        # stocks in each leg
GROSS = 1.0      # long leg + short leg = equity

# CKF and CAST: the settings of experiments/m30_main_results.py
HORIZON_L = 7
ORDERS = (1, 2, 3)
B = 0.5
SIGMA_L_MULT = 1.5
NORMALISE_FOR_FILTERS = {"Global30"}   # cross-currency panel, normalised as in the main script
TABLE2_LAMBDA = {                      # the lambda of each method's row in Table II
    ("NASDAQ", "CKF"): 0.3, ("NASDAQ", "CAST"): 0.1,
    ("CSI300", "CKF"): 0.05, ("CSI300", "CAST"): 0.05,
    ("TPX100", "CKF"): 0.3, ("TPX100", "CAST"): 0.1,
    ("Global30", "CKF"): 0.05, ("Global30", "CAST"): 0.3,
}

# Table III as published: PAPER[method][crisis] = MDD for NASDAQ, CSI300, TPX100, Global30
PAPER = {
    "Market": {"COVID-19 (2020)": (0.340, 0.159, 0.250, 0.258),
               "Rate-hike (2022)": (0.252, 0.172, 0.150, 0.336)},
    "BLSW":   {"COVID-19 (2020)": (0.265, 0.043, 0.045, 0.148),
               "Rate-hike (2022)": (0.061, 0.071, 0.039, 0.066)},
    "CSM":    {"COVID-19 (2020)": (0.127, 0.042, 0.015, 0.031),
               "Rate-hike (2022)": (0.186, 0.065, 0.057, 0.166)},
    "CKF":    {"COVID-19 (2020)": (0.045, 0.057, 0.055, 0.009),
               "Rate-hike (2022)": (0.026, 0.086, 0.033, 0.018)},
    "CAST":   {"COVID-19 (2020)": (0.071, 0.035, 0.009, 0.010),
               "Rate-hike (2022)": (0.103, 0.077, 0.016, 0.017)},
}


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def load_prices(dataset: str) -> pd.DataFrame:
    panel = pd.read_parquet(DATA_DIR / f"{dataset}.parquet")
    return panel.ffill().bfill().dropna(how="any")


def test_start(panel: pd.DataFrame) -> int:
    return int(np.searchsorted(panel.index.values, pd.Timestamp(CAL_END).to_datetime64()))


# ---------------------------------------------------------------------------
# Market, BLSW and CSM: portfolios given by daily target weights
# ---------------------------------------------------------------------------

def nav_from_weights(weights: np.ndarray, prices: np.ndarray, ts: int) -> np.ndarray:
    """Portfolio value when weights[t] is held from the close of day t to the
    close of day t+1. No transaction costs."""
    T = prices.shape[0]
    w = weights.copy()
    w[:ts] = 0.0
    w[-1] = 0.0
    rets = np.zeros_like(prices)
    rets[1:] = prices[1:] / prices[:-1] - 1.0
    rets = np.nan_to_num(rets, nan=0.0, posinf=0.0, neginf=0.0)
    V = np.empty(T)
    V[0] = V_0
    for t in range(1, T):
        V[t] = max(V[t - 1] * (1.0 + float(w[t - 1] @ rets[t])), 1e-9)
    return V


def market_weights(prices: np.ndarray, ts: int) -> np.ndarray:
    """Equal amounts in every stock at the first test close, then held
    (no rebalancing), so the weights drift with prices."""
    T, M = prices.shape
    w = np.zeros((T, M))
    shares = (1.0 / M) / np.maximum(prices[ts], 1e-12)
    for t in range(ts, T):
        val = shares * prices[t]
        total = val.sum()
        if total > 0:
            w[t] = val / total
    return w


def _long_short(score: np.ndarray) -> np.ndarray:
    """Long the TOP_G highest scores and short the TOP_G lowest, equal weight
    within each leg, half of GROSS in each leg."""
    w = np.zeros(len(score))
    order = np.argsort(score)
    w[order[-TOP_G:]] = 0.5 * GROSS / TOP_G
    w[order[:TOP_G]] = -0.5 * GROSS / TOP_G
    return w


def _past_return(prices: np.ndarray, t: int, k: int, skip: int = 0) -> np.ndarray:
    end = t - skip
    start = end - k
    if start < 0:
        return np.zeros(prices.shape[1])
    return prices[end] / np.maximum(prices[start], 1e-12) - 1.0


def blsw_weights(prices: np.ndarray, ts: int) -> np.ndarray:
    """Mean reversion: long the past-20-day losers, short the winners."""
    T, M = prices.shape
    w = np.zeros((T, M))
    for t in range(ts, T):
        w[t] = _long_short(-_past_return(prices, t, LOOKBACK))
    return w


def csm_weights(prices: np.ndarray, ts: int) -> np.ndarray:
    """Cross-sectional momentum: long the past winners, short the losers,
    leaving out the most recent CSM_SKIP days."""
    T, M = prices.shape
    w = np.zeros((T, M))
    for t in range(ts, T):
        w[t] = _long_short(_past_return(prices, t, LOOKBACK, skip=CSM_SKIP))
    return w


# ---------------------------------------------------------------------------
# CKF and CAST: the backtest of experiments/m30_main_results.py
# ---------------------------------------------------------------------------

class PaperMPCFloored(PaperMPC):
    def __init__(self, *args, sigma_l_mult: float = SIGMA_L_MULT, **kwargs):
        super().__init__(*args, **kwargs)
        self.sigma_l_mult = sigma_l_mult

    def solve(self, u_current, price_pred, sigma_l_paper, capital):
        return super().solve(u_current, price_pred,
                             sigma_l_paper * self.sigma_l_mult, capital)


def filter_nav(dataset: str, method: str) -> np.ndarray:
    panel = load_prices(dataset)
    if dataset in NORMALISE_FOR_FILTERS:
        panel = panel / panel.iloc[0]
    raw = panel.values
    ts = test_start(panel)
    cal = panel.loc[panel.index < CAL_END]
    M = raw.shape[1]
    sigma_v, sigma_w = np.zeros(M), np.zeros(M)
    for j, col in enumerate(panel.columns):
        sigma_v[j], sigma_w[j] = calibrate_sigma_raw(cal[col].values, order=1)

    lam = TABLE2_LAMBDA[(dataset, method)]

    def mpc_factory():
        return PaperMPCFloored(horizon=HORIZON_L, lam=lam, b=B)

    if method == "CKF":
        res = backtest_panel_raw(
            predictor_factory=lambda i: CollaborativeKF(
                orders=ORDERS,
                sigma_v_list=tuple(float(sigma_v[i]) for _ in ORDERS),
                sigma_w=float(sigma_w[i]),
                horizon=HORIZON_L,
            ),
            mpc_factory=mpc_factory,
            raw_panel=raw, test_start_idx=ts, V_0_per_asset=V_0,
        )
    elif method == "CAST":
        cokf = CrossAssetCollaborativeKF(
            M=M, orders=ORDERS,
            sigma_v_per_order=tuple(sigma_v.copy() for _ in ORDERS),
            sigma_w=sigma_w, rho=estimate_rho_raw(raw, cal_end_idx=ts),
            horizon=HORIZON_L,
        )
        res = backtest_cokf_raw(
            cokf=cokf, mpc_factory=mpc_factory,
            raw_panel=raw, test_start_idx=ts, V_0_per_asset=V_0,
        )
    else:
        raise ValueError(method)
    return res["V_portfolio"]


# ---------------------------------------------------------------------------
# Crisis windows
# ---------------------------------------------------------------------------

def find_window(nav: np.ndarray, dates: np.ndarray, start: str, end: str):
    """Inside [start, end]: the trough is the day with the deepest drawdown
    from the highest value since `start`, and the peak is that highest value.
    Returns (peak index, trough index, drawdown at the trough)."""
    idx = np.where((dates >= pd.Timestamp(start).to_datetime64())
                   & (dates <= pd.Timestamp(end).to_datetime64()))[0]
    seg = nav[idx]
    dd = seg / np.maximum.accumulate(seg) - 1.0
    trough = int(dd.argmin())
    peak = int(seg[:trough + 1].argmax())
    return int(idx[peak]), int(idx[trough]), float(dd.min())


def run_dataset(dataset: str):
    t0 = time.time()
    panel = load_prices(dataset)
    prices, dates, ts = panel.values, panel.index.values, test_start(panel)
    navs = {
        "Market": nav_from_weights(market_weights(prices, ts), prices, ts),
        "BLSW": nav_from_weights(blsw_weights(prices, ts), prices, ts),
        "CSM": nav_from_weights(csm_weights(prices, ts), prices, ts),
        "CKF": filter_nav(dataset, "CKF"),
        "CAST": filter_nav(dataset, "CAST"),
    }
    windows, mdd = [], []
    for crisis, (start, end) in CRISES.items():
        p, tr, market_dd = find_window(navs["Market"], dates, start, end)
        windows.append({
            "dataset": dataset, "crisis": crisis,
            "bracket_start": start, "bracket_end": end,
            "peak_date": pd.Timestamp(dates[p]).date().isoformat(),
            "trough_date": pd.Timestamp(dates[tr]).date().isoformat(),
            "trading_days": tr - p,
            "market_drawdown": -market_dd,
        })
        for method in METHODS:
            mdd.append({"crisis": crisis, "dataset": dataset, "method": method,
                        "max_dd": float(max_drawdown(navs[method][p:tr + 1]))})
    print(f"[{dataset}] done in {time.time() - t0:.0f}s", flush=True)
    return windows, mdd


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Table III: crisis windows and maximum drawdowns")
    parser.add_argument("datasets", nargs="*", default=list(DATASETS),
                        help="markets to run (default: all four)")
    parser.add_argument("--jobs", type=int, default=4,
                        help="markets run in parallel (default: 4)")
    args = parser.parse_args()
    bad = [d for d in args.datasets if d not in DATASETS]
    if bad:
        parser.error(f"unknown market(s) {bad}; choose from {list(DATASETS)}")

    with ProcessPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        out = list(pool.map(run_dataset, args.datasets))
    windows = pd.DataFrame([w for ws, _ in out for w in ws])
    mdd = pd.DataFrame([m for _, ms in out for m in ms])

    RESULTS_DIR.mkdir(exist_ok=True)
    windows.to_csv(RESULTS_DIR / "table3_windows.csv", index=False)
    mdd.to_csv(RESULTS_DIR / "table3_mdd.csv", index=False)

    print("\nCrisis windows (Market portfolio, peak -> trough)")
    print(windows.to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    table = mdd.pivot_table(index="method", columns=["crisis", "dataset"], values="max_dd")
    cols = [(c, d) for c in CRISES for d in DATASETS if d in args.datasets]
    table = table.reindex(index=list(METHODS), columns=cols)
    print("\nMaximum drawdown inside each window")
    print(table.to_string(float_format=lambda x: f"{x:.3f}"))

    n_ok, n_all, misses = 0, 0, []
    for method in METHODS:
        for crisis in CRISES:
            for j, dataset in enumerate(DATASETS):
                if dataset not in args.datasets:
                    continue
                ours = table.loc[method, (crisis, dataset)]
                paper = PAPER[method][crisis][j]
                n_all += 1
                if abs(ours - paper) <= 0.0005 + 1e-12:
                    n_ok += 1
                else:
                    misses.append((method, crisis, dataset, round(ours, 4), paper))
    print(f"\nAgrees with the published Table III to 3 decimals: {n_ok}/{n_all}")
    for miss in misses:
        print("  differs:", miss)
    print("Results -> results/table3_windows.csv and results/table3_mdd.csv")
    return 0 if not misses else 1


if __name__ == "__main__":
    raise SystemExit(main())
