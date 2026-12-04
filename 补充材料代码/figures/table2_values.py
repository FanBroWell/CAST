"""Table II of the paper, as printed: the data behind Figures 3 and 4.

RESULTS[method][market] = (FV, MDD, CR, ASR, SoR)
  FV  - final value ($, starting from 1000)
  MDD - maximum drawdown (lower is better)
  CR  - Calmar ratio
  ASR - annualised Sharpe ratio
  SoR - Sortino ratio
"""
from __future__ import annotations

DATASETS = ["NASDAQ", "CSI300", "TPX100", "Global30"]
METRICS = ["FV", "MDD", "CR", "ASR", "SoR"]
_METRIC_IDX = {m: i for i, m in enumerate(METRICS)}

# Method categories, in display order.
CATEGORIES = {
    "Transformer": ["Informer", "PatchTST", "iTransformer"],
    "Linear/MLP":  ["DLinear", "TiDE", "TimeMixer"],
    "Financial":   ["ALSTM", "RSR", "ESTIMATE", "THGNN"],
    "DSA":         ["DoubleAdapt", "DDG-DA", "Enhancer"],
    "SOTA":        ["MASTER", "StockMixer"],
    "Ours":        ["CKF", "CAST"],
}
OURS = {"CKF", "CAST"}

# RESULTS[method][dataset] = (FV, MDD, CR, ASR, SoR)
RESULTS = {
    "Informer":     {"NASDAQ": (1523, .271, .103, .308, .301),  "CSI300": (1350, .221, .093, .261, .256),  "TPX100": (2914, .215, .345, .701, .712),  "Global30": (6088, .362, .334, .743, .763)},
    "PatchTST":     {"NASDAQ": (802, .228, -.063, -.397, -.393), "CSI300": (1082, .283, .019, .105, .101),  "TPX100": (518, .546, -.079, -.332, -.314), "Global30": (906, .115, -.054, -.553, -.487)},
    "iTransformer": {"NASDAQ": (893, .172, -.043, -.169, -.163), "CSI300": (988, .032, -.026, -.092, -.076), "TPX100": (367, .686, -.094, -.558, -.542), "Global30": (1375, .098, .207, .451, .449)},
    "DLinear":      {"NASDAQ": (1262, .265, .058, .244, .239),   "CSI300": (1150, .061, .155, .356, .373),  "TPX100": (1119, .203, .037, .145, .140),  "Global30": (1950, .191, .226, .491, .523)},
    "TiDE":         {"NASDAQ": (982, .395, -.003, .067, .072),   "CSI300": (1409, .303, .078, .254, .241),  "TPX100": (1734, .266, .141, .356, .349),  "Global30": (948, .203, -.017, -.057, -.057)},
    "TimeMixer":    {"NASDAQ": (752, .294, -.063, -.348, -.339), "CSI300": (762, .419, -.044, -.085, -.080), "TPX100": (1658, .225, .153, .343, .343),  "Global30": (924, .111, -.045, -.227, -.225)},
    "ALSTM":        {"NASDAQ": (935, .119, -.037, -.117, -.113), "CSI300": (993, .021, -.022, -.092, -.057), "TPX100": (2669, .217, .312, .606, .612),  "Global30": (5161, .303, .361, .819, .817)},
    "RSR":          {"NASDAQ": (2196, .127, .416, .667, .698),   "CSI300": (820, .277, -.048, -.217, -.216), "TPX100": (504, .759, -.059, -.270, -.266), "Global30": (2256, .191, .276, .622, .608)},
    "ESTIMATE":     {"NASDAQ": (1012, .219, .003, .040, .037),   "CSI300": (999, .021, -.003, -.010, -.006), "TPX100": (720, .480, -.045, -.193, -.196), "Global30": (954, .052, -.058, -.641, -.455)},
    "THGNN":        {"NASDAQ": (208, .832, -.117, -.618, -.629), "CSI300": (983, .041, -.028, -.144, -.115), "TPX100": (2053, .380, .130, .381, .372),  "Global30": (1003, .153, .001, .026, .026)},
    "DoubleAdapt":  {"NASDAQ": (903, .105, -.063, -.502, -.462), "CSI300": (1006, .138, .003, .031, .035),  "TPX100": (368, .698, -.093, -.539, -.557), "Global30": (888, .233, -.032, -.257, -.249)},
    "DDG-DA":       {"NASDAQ": (2399, .248, .238, .465, .453),   "CSI300": (1200, .126, .098, .436, .459),  "TPX100": (382, .732, -.085, -.502, -.522), "Global30": (1351, .092, .209, .523, .394)},
    "Enhancer":     {"NASDAQ": (748, .301, -.063, -.370, -.337), "CSI300": (933, .123, -.038, -.206, -.196), "TPX100": (1144, .582, .016, .136, .142),  "Global30": (984, .183, -.005, -.003, -.003)},
    "MASTER":       {"NASDAQ": (1718, .239, .150, .324, .320),   "CSI300": (969, .044, -.048, -.166, -.141), "TPX100": (519, .663, -.065, -.389, -.396), "Global30": (1043, .105, .025, .107, .109)},
    "StockMixer":   {"NASDAQ": (1193, .272, .043, .162, .165),   "CSI300": (1090, .535, .011, .132, .124),  "TPX100": (1096, .359, .017, .111, .111),  "Global30": (3357, .263, .302, .785, .794)},
    "CKF":          {"NASDAQ": (1236, .103, .136, .339, .343),   "CSI300": (1117, .218, .034, .138, .131),  "TPX100": (1310, .150, .122, .384, .381),  "Global30": (1178, .107, .097, .331, .327)},
    "CAST":         {"NASDAQ": (1633, .114, .287, .523, .514),   "CSI300": (1272, .158, .104, .269, .257),  "TPX100": (1152, .134, .071, .228, .226),  "Global30": (1133, .031, .254, .516, .509)},
}

# Flat ordered list of all methods (category order).
ALL_METHODS = [m for methods in CATEGORIES.values() for m in methods]


def category_of(method: str) -> str:
    """Return the category name a method belongs to."""
    for cat, methods in CATEGORIES.items():
        if method in methods:
            return cat
    raise KeyError(f"unknown method: {method}")


def rows_for(dataset: str, metric: str) -> list[tuple[str, float, str]]:
    """Return ``[(method, value, category), ...]`` for one (dataset, metric).

    Rows are in CATEGORIES display order.
    """
    if dataset not in DATASETS:
        raise KeyError(f"unknown dataset: {dataset}")
    idx = _METRIC_IDX[metric]
    return [(m, RESULTS[m][dataset][idx], category_of(m)) for m in ALL_METHODS]
