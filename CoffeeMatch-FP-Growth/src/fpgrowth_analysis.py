"""
Modul Analisis FP-Growth CoffeeMatch (Perbandingan Manual vs Library MLxtend).

Mencakup:
1. One-Hot Encoding menggunakan `mlxtend.preprocessing.TransactionEncoder`.
2. Pencarian Frequent Itemset menggunakan `mlxtend.frequent_patterns.fpgrowth`.
3. Pengelompokan Frequent Itemset (1-itemset, 2-itemset, 3-itemset, k-itemset)
   dan penyimpanan ke `results/frequent_itemsets.csv`.
4. Validasi silang menyeluruh antara perhitungan manual, struktur FP-Tree, dan hasil MLxtend.
"""

from __future__ import annotations

from itertools import combinations
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd
from mlxtend.frequent_patterns import fpgrowth
from mlxtend.preprocessing import TransactionEncoder


def run_mlxtend_fpgrowth(
    transactions_list: List[Tuple[str, List[str]]],
    min_support: float,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Menjalankan algoritma FP-Growth menggunakan pustaka `mlxtend`.

    Langkah:
    1. Mengubah daftar transaksi menjadi matriks boolean One-Hot Encoding dengan `TransactionEncoder`.
    2. Menjalankan `mlxtend.frequent_patterns.fpgrowth` dengan batas `min_support`.
    """
    baskets = [items for _, items in transactions_list]
    tids = [tid for tid, _ in transactions_list]

    encoder = TransactionEncoder()
    encoded_array = encoder.fit(baskets).transform(baskets)
    ohe_df = pd.DataFrame(encoded_array, index=tids, columns=encoder.columns_)
    ohe_df.index.name = "Transaction_ID"

    total_tx = len(transactions_list)
    mlxtend_itemsets = fpgrowth(
        ohe_df,
        min_support=min_support,
        use_colnames=True,
    )
    mlxtend_itemsets["frequency"] = (
        (mlxtend_itemsets["support"] * total_tx).round().astype(int)
    )
    mlxtend_itemsets["k"] = mlxtend_itemsets["itemsets"].apply(len)

    return ohe_df, mlxtend_itemsets


def format_frequent_itemsets_table(
    manual_patterns: Dict[frozenset[str], int],
    total_transactions: int,
    global_item_order: List[str],
    precision: int = 4,
    output_csv_path: Path | None = None,
) -> pd.DataFrame:
    """
    Menyusun tabel Frequent Itemset yang dikelompokkan berdasarkan ukuran itemset
    (1-itemset, 2-itemset, 3-itemset, dst.) dan diurutkan berdasarkan frekuensi tertinggi.

    Menyimpan tabel ke `results/frequent_itemsets.csv` dengan kolom utama:
    | Frequent Itemset | Frequency | Support | Kategori |
    """
    global_rank = {item: idx for idx, item in enumerate(global_item_order)}

    rows: List[Dict[str, Any]] = []
    for itemset, freq in manual_patterns.items():
        ordered_items = sorted(itemset, key=lambda x: (global_rank.get(x, 999), x))
        support_val = round(freq / total_transactions, precision)
        k_size = len(ordered_items)
        rows.append(
            {
                "_k": k_size,
                "_rank_key": [global_rank.get(x, 999) for x in ordered_items],
                "Frequent Itemset": ", ".join(ordered_items),
                "Frequency": int(freq),
                "Support": support_val,
                "Kategori": f"{k_size}-itemset",
            }
        )

    rows.sort(key=lambda r: (r["_k"], -r["Frequency"], r["_rank_key"]))

    clean_rows = [
        {
            "Frequent Itemset": r["Frequent Itemset"],
            "Frequency": r["Frequency"],
            "Support": r["Support"],
            "Kategori": r["Kategori"],
        }
        for r in rows
    ]
    df = pd.DataFrame(clean_rows)

    if output_csv_path is not None:
        output_csv_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_csv_path, index=False)

    return df


def brute_force_frequent_itemsets(
    transactions_list: List[Tuple[str, List[str]]],
    min_support_count: int,
) -> Dict[frozenset[str], int]:
    """
    Menghitung seluruh frequent itemset secara langsung dari daftar transaksi mentah
    sebagai pembanding independen (ground-truth validation).
    """
    all_items = sorted({item for _, items in transactions_list for item in items})
    basket_sets = [set(items) for _, items in transactions_list]

    ground_truth: Dict[frozenset[str], int] = {}
    for k in range(1, len(all_items) + 1):
        found_at_k = False
        for comb in combinations(all_items, k):
            comb_set = frozenset(comb)
            cnt = sum(1 for b in basket_sets if comb_set.issubset(b))
            if cnt >= min_support_count:
                ground_truth[comb_set] = cnt
                found_at_k = True
        if not found_at_k:
            break
    return ground_truth


def validate_fpgrowth_results(
    transactions_list: List[Tuple[str, List[str]]],
    freq_df: pd.DataFrame,
    fp_tree: Any,
    manual_patterns: Dict[frozenset[str], int],
    mlxtend_itemsets_df: pd.DataFrame,
    min_support_count: int,
    tolerance: float = 1e-6,
) -> Dict[str, Any]:
    """
    Memvalidasi konsistensi menyeluruh antara:
    1. Frekuensi item manual vs penghitungan langsung dari transaksi vs Header Table FP-Tree.
    2. Nilai support manual vs MLxtend.
    3. Frequent Itemset hasil mining FP-Tree manual vs MLxtend vs brute-force ground truth.
    4. Struktur counter node FP-Tree vs daftar transaksi terurut.
    """
    total_tx = len(transactions_list)
    ground_truth = brute_force_frequent_itemsets(transactions_list, min_support_count)

    # 1. Validasi frekuensi & support 1-item
    basket_sets = [set(items) for _, items in transactions_list]
    item_freq_checks = []
    all_item_freq_match = True
    for _, row in freq_df.iterrows():
        item = row["Item"]
        rep_freq = int(row["Frekuensi"])
        rep_sup = float(row["Support"])
        direct_freq = sum(1 for b in basket_sets if item in b)
        direct_sup = round(direct_freq / total_tx, 4)
        header_freq = (
            fp_tree.header_table[item].total_count
            if item in fp_tree.header_table
            else None
        )
        node_chain_sum = (
            sum(n.count for n in fp_tree.header_table[item].iter_nodes())
            if item in fp_tree.header_table
            else None
        )

        freq_ok = (rep_freq == direct_freq) and (
            header_freq is None or (header_freq == direct_freq == node_chain_sum)
        )
        sup_ok = abs(rep_sup - direct_sup) <= tolerance
        if not (freq_ok and sup_ok):
            all_item_freq_match = False

        item_freq_checks.append(
            {
                "item": item,
                "table_frequency": rep_freq,
                "direct_frequency": direct_freq,
                "fp_tree_header_count": header_freq,
                "fp_tree_node_sum": node_chain_sum,
                "table_support": rep_sup,
                "direct_support": direct_sup,
                "is_valid": freq_ok and sup_ok,
            }
        )

    # 2. Validasi struktur transaksi di dalam FP-Tree:
    # Jumlah counter semua anak langsung dari Root (NULL) harus sama dengan jumlah transaksi non-kosong
    non_empty_sorted_tx_count = sum(
        1
        for _, items in transactions_list
        if any(it in fp_tree.header_table for it in items)
    )
    root_children_count_sum = sum(ch.count for ch in fp_tree.root.children.values())
    tree_root_sum_valid = root_children_count_sum == non_empty_sorted_tx_count

    # 3. Validasi himpunan Frequent Itemset: Manual FP-Tree vs MLxtend vs Ground Truth
    mlxtend_map: Dict[frozenset[str], Tuple[int, float]] = {}
    for _, row in mlxtend_itemsets_df.iterrows():
        fset = frozenset(row["itemsets"])
        mlxtend_map[fset] = (int(row["frequency"]), float(row["support"]))

    manual_keys = set(manual_patterns.keys())
    mlxtend_keys = set(mlxtend_map.keys())
    gt_keys = set(ground_truth.keys())

    missing_in_manual = [sorted(s) for s in (mlxtend_keys - manual_keys)]
    extra_in_manual = [sorted(s) for s in (manual_keys - mlxtend_keys)]

    itemset_comparisons = []
    all_itemsets_match = (
        (manual_keys == mlxtend_keys == gt_keys)
        and len(missing_in_manual) == 0
        and len(extra_in_manual) == 0
    )

    for fset in sorted(gt_keys, key=lambda s: (len(s), sorted(s))):
        gt_cnt = ground_truth[fset]
        man_cnt = manual_patterns.get(fset, -1)
        mlx_cnt, mlx_sup = mlxtend_map.get(fset, (-1, -1.0))
        man_sup = man_cnt / total_tx
        ok = (gt_cnt == man_cnt == mlx_cnt) and (abs(man_sup - mlx_sup) <= tolerance)
        if not ok:
            all_itemsets_match = False
        itemset_comparisons.append(
            {
                "itemset": sorted(fset),
                "ground_truth_count": gt_cnt,
                "manual_fptree_count": man_cnt,
                "mlxtend_count": mlx_cnt,
                "manual_support": round(man_sup, 4),
                "mlxtend_support": round(mlx_sup, 4),
                "is_valid": ok,
            }
        )

    return {
        "total_transactions_checked": total_tx,
        "all_item_frequencies_valid": all_item_freq_match,
        "tree_root_counter_sum": root_children_count_sum,
        "expected_non_empty_transactions": non_empty_sorted_tx_count,
        "tree_structure_valid": tree_root_sum_valid,
        "manual_frequent_itemsets_count": len(manual_patterns),
        "mlxtend_frequent_itemsets_count": len(mlxtend_map),
        "ground_truth_frequent_itemsets_count": len(ground_truth),
        "missing_in_manual": missing_in_manual,
        "extra_in_manual": extra_in_manual,
        "all_frequent_itemsets_valid": all_itemsets_match,
        "item_frequency_checks": item_freq_checks,
        "itemset_comparisons": itemset_comparisons,
    }
