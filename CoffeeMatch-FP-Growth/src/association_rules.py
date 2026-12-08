"""
Modul Pembentukan dan Validasi Association Rules untuk Studi Kasus CoffeeMatch.

Menggunakan rumus:
- Support(A -> B)    = Count(A U B) / Total Transaksi
- Confidence(A -> B) = Support(A U B) / Support(A)
- Lift(A -> B)       = Confidence(A -> B) / Support(B)

Interpretasi Lift:
- Lift > 1 : Asosiasi positif (pembelian A meningkatkan peluang pembelian B).
- Lift = 1 : Tidak terdapat asosiasi khusus (A dan B saling independen).
- Lift < 1 : Asosiasi negatif (pembelian A justru menurunkan peluang pembelian B dibanding rata-rata).

Menampilkan aturan yang Lolos maupun Tidak Lolos Minimum Confidence serta memvalidasinya terhadap MLxtend.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path
from typing import Any, Dict, List, Tuple

import inspect
import pandas as pd
from mlxtend.frequent_patterns import association_rules


def interpret_lift(lift_value: float, eps: float = 1e-6) -> str:
    """Memberikan interpretasi hubungan asosiasi berdasarkan nilai Lift."""
    if abs(lift_value - 1.0) <= eps:
        return "Tidak Terdapat Asosiasi Khusus (Lift = 1)"
    if lift_value > 1.0:
        return "Asosiasi Positif (Lift > 1)"
    return "Asosiasi Negatif (Lift < 1)"


def generate_manual_association_rules(
    frequent_patterns: Dict[frozenset[str], int],
    total_transactions: int,
    min_confidence: float,
    global_item_order: List[str],
    precision: int = 4,
    output_csv_path: Path | None = None,
) -> pd.DataFrame:
    """
    Membentuk seluruh kandidat Association Rules dari setiap Frequent Itemset berukuran >= 2
    secara manual dan mengevaluasi status kelolosannya terhadap `min_confidence`.

    Menyimpan hasil ke `results/association_rules.csv` dengan kolom:
    | Antecedent | Consequent | Support | Confidence | Lift | Status | Interpretasi_Lift |
    """
    global_rank = {item: idx for idx, item in enumerate(global_item_order)}
    rows: List[Dict[str, Any]] = []

    for itemset, count_ab in frequent_patterns.items():
        if len(itemset) < 2:
            continue

        ordered_items = sorted(itemset, key=lambda x: (global_rank.get(x, 999), x))
        support_ab = count_ab / total_transactions

        for ant_size in range(1, len(ordered_items)):
            for ant_tuple in combinations(ordered_items, ant_size):
                ant_set = frozenset(ant_tuple)
                con_set = itemset - ant_set

                count_a = frequent_patterns[ant_set]
                count_b = frequent_patterns[con_set]

                support_a = count_a / total_transactions
                support_b = count_b / total_transactions

                confidence = support_ab / support_a
                lift = confidence / support_b

                passed = confidence + 1e-12 >= min_confidence
                status = "Lolos" if passed else "Tidak Lolos"

                ant_ordered = sorted(ant_set, key=lambda x: (global_rank.get(x, 999), x))
                con_ordered = sorted(con_set, key=lambda x: (global_rank.get(x, 999), x))

                rows.append(
                    {
                        "_passed_sort": 0 if passed else 1,
                        "_raw_lift": lift,
                        "_raw_conf": confidence,
                        "_raw_sup": support_ab,
                        "_ant_set": ant_set,
                        "_con_set": con_set,
                        "Antecedent": ", ".join(ant_ordered),
                        "Consequent": ", ".join(con_ordered),
                        "Support": round(support_ab, precision),
                        "Confidence": round(confidence, precision),
                        "Lift": round(lift, precision),
                        "Status": status,
                        "Interpretasi_Lift": interpret_lift(lift),
                    }
                )

    # Urutkan: aturan yang Lolos terlebih dahulu (Lift tertinggi -> Confidence tertinggi -> Support tertinggi),
    # diikuti aturan yang Tidak Lolos (Confidence tertinggi -> Lift tertinggi).
    rows.sort(
        key=lambda r: (
            r["_passed_sort"],
            -round(r["_raw_lift"], 6) if r["_passed_sort"] == 0 else -round(r["_raw_conf"], 6),
            -round(r["_raw_conf"], 6),
            -round(r["_raw_sup"], 6),
            r["Antecedent"],
            r["Consequent"],
        )
    )

    public_cols = [
        "Antecedent",
        "Consequent",
        "Support",
        "Confidence",
        "Lift",
        "Status",
        "Interpretasi_Lift",
    ]
    rules_df = pd.DataFrame([{c: r[c] for c in public_cols} for r in rows])

    if output_csv_path is not None:
        output_csv_path.parent.mkdir(parents=True, exist_ok=True)
        rules_df.to_csv(output_csv_path, index=False)

    return rules_df


def generate_mlxtend_association_rules(
    mlxtend_itemsets_df: pd.DataFrame,
    total_transactions: int,
    min_confidence: float,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Menghasilkan Association Rules menggunakan `mlxtend.frequent_patterns.association_rules`:
    1. `all_mlxtend_rules`: seluruh kandidat aturan (`min_threshold=0.0`) untuk validasi penuh.
    2. `filtered_mlxtend_rules`: aturan yang memenuhi `min_threshold=min_confidence`.
    """
    clean_itemsets = mlxtend_itemsets_df[["support", "itemsets"]].copy()
    sig = inspect.signature(association_rules)
    extra_kwargs: Dict[str, Any] = {}
    if "num_itemsets" in sig.parameters:
        extra_kwargs["num_itemsets"] = total_transactions

    all_rules = association_rules(
        clean_itemsets,
        metric="confidence",
        min_threshold=0.0,
        **extra_kwargs,
    )
    filtered_rules = association_rules(
        clean_itemsets,
        metric="confidence",
        min_threshold=min_confidence,
        **extra_kwargs,
    )
    return all_rules, filtered_rules


def validate_association_rules(
    manual_rules_df: pd.DataFrame,
    all_mlxtend_rules_df: pd.DataFrame,
    filtered_mlxtend_rules_df: pd.DataFrame,
    precision: int = 4,
    tolerance: float = 1e-4,
) -> Dict[str, Any]:
    """
    Membandingkan setiap Association Rule hasil perhitungan manual terhadap hasil MLxtend
    untuk metrik Support, Confidence, Lift, serta jumlah aturan yang Lolos Minimum Confidence.
    """
    mlxtend_lookup: Dict[Tuple[frozenset[str], frozenset[str]], Dict[str, float]] = {}
    for _, row in all_mlxtend_rules_df.iterrows():
        key = (frozenset(row["antecedents"]), frozenset(row["consequents"]))
        mlxtend_lookup[key] = {
            "support": float(row["support"]),
            "confidence": float(row["confidence"]),
            "lift": float(row["lift"]),
        }

    comparisons: List[Dict[str, Any]] = []
    all_metrics_match = len(manual_rules_df) == len(mlxtend_lookup)

    for _, row in manual_rules_df.iterrows():
        ant_set = frozenset(x.strip() for x in str(row["Antecedent"]).split(","))
        con_set = frozenset(x.strip() for x in str(row["Consequent"]).split(","))
        key = (ant_set, con_set)

        if key not in mlxtend_lookup:
            all_metrics_match = False
            comparisons.append(
                {
                    "rule": f"{{{row['Antecedent']}}} -> {{{row['Consequent']}}}",
                    "found_in_mlxtend": False,
                    "is_valid": False,
                }
            )
            continue

        mlx = mlxtend_lookup[key]
        sup_ok = abs(float(row["Support"]) - round(mlx["support"], precision)) <= tolerance
        conf_ok = abs(float(row["Confidence"]) - round(mlx["confidence"], precision)) <= tolerance
        lift_ok = abs(float(row["Lift"]) - round(mlx["lift"], precision)) <= tolerance
        valid = sup_ok and conf_ok and lift_ok
        if not valid:
            all_metrics_match = False

        comparisons.append(
            {
                "rule": f"{{{row['Antecedent']}}} -> {{{row['Consequent']}}}",
                "status": row["Status"],
                "manual_support": float(row["Support"]),
                "mlxtend_support": round(mlx["support"], precision),
                "manual_confidence": float(row["Confidence"]),
                "mlxtend_confidence": round(mlx["confidence"], precision),
                "manual_lift": float(row["Lift"]),
                "mlxtend_lift": round(mlx["lift"], precision),
                "is_valid": valid,
            }
        )

    manual_passed_count = int((manual_rules_df["Status"] == "Lolos").sum())
    mlxtend_passed_count = len(filtered_mlxtend_rules_df)
    passed_count_match = manual_passed_count == mlxtend_passed_count

    return {
        "total_manual_rules": len(manual_rules_df),
        "total_mlxtend_rules": len(all_mlxtend_rules_df),
        "manual_passed_rules_count": manual_passed_count,
        "mlxtend_passed_rules_count": mlxtend_passed_count,
        "passed_count_valid": passed_count_match,
        "all_rule_metrics_valid": all_metrics_match and passed_count_match,
        "rule_comparisons": comparisons,
    }
