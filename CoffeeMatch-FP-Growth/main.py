"""
Program Utama (Entry Point) Proyek Studi Kasus CoffeeMatch – Algoritma FP-Growth.

Menjalankan seluruh alur Association Analysis dari awal hingga akhir:
1. Membaca file konfigurasi (`config/config.json`) dan dataset (`data/transactions.csv`).
2. Melakukan Data Preprocessing (`results/preprocessed_transactions.csv`).
3. Menghitung frekuensi dan nilai support setiap item (`results/item_frequencies.csv`).
4. Mengurutkan transaksi berdasarkan frekuensi global (`results/sorted_transactions.csv`).
5. Membangun FP-Tree secara bertahap dan mengekspor strukturnya (`results/fp_tree.*`).
6. Membentuk Conditional Pattern Base (`results/conditional_pattern_base.csv`) dan Conditional FP-Tree.
7. Menambang seluruh Frequent Itemset manual & MLxtend (`results/frequent_itemsets.csv`).
8. Membentuk Association Rules beserta Support, Confidence, Lift (`results/association_rules.csv`).
9. Melakukan validasi silang menyeluruh antara perhitungan manual dan pustaka MLxtend.
10. Membuat seluruh visualisasi ke folder `results/` dan `visualizations/`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from src.association_rules import (
    generate_manual_association_rules,
    generate_mlxtend_association_rules,
    validate_association_rules,
)
from src.fp_tree import (
    ConditionalTreeRecord,
    build_fp_tree,
    export_conditional_artifacts,
    export_fp_tree_artifacts,
    mine_fp_tree_recursive,
)
from src.fpgrowth_analysis import (
    format_frequent_itemsets_table,
    run_mlxtend_fpgrowth,
    validate_fpgrowth_results,
)
from src.preprocessing import (
    compute_item_frequencies,
    load_config,
    preprocess_transactions,
    resolve_min_support_count,
    sort_transactions_by_frequency,
)
from src.visualization import (
    plot_association_rules,
    plot_conditional_fp_trees,
    plot_frequent_itemsets,
    plot_item_frequencies,
    plot_main_fp_tree,
)


def print_section(title: str) -> None:
    """Mencetak header bagian yang rapi pada terminal saat demonstrasi langsung."""
    line = "=" * 78
    print(f"\n{line}\n{title}\n{line}")


def run_pipeline(base_dir: Path | None = None) -> dict:
    """Menjalankan keseluruhan pipeline analisis FP-Growth CoffeeMatch."""
    root_dir = base_dir or Path(__file__).resolve().parent
    config_path = root_dir / "config" / "config.json"
    config = load_config(config_path)

    paths_cfg = config.get("paths", {})
    csv_path = root_dir / paths_cfg.get("transactions_csv", "data/transactions.csv")
    results_dir = root_dir / paths_cfg.get("results_dir", "results")
    cond_trees_dir = root_dir / paths_cfg.get(
        "conditional_trees_dir", "results/conditional_trees"
    )
    vis_dir = root_dir / paths_cfg.get("visualizations_dir", "visualizations")

    results_dir.mkdir(parents=True, exist_ok=True)
    cond_trees_dir.mkdir(parents=True, exist_ok=True)
    vis_dir.mkdir(parents=True, exist_ok=True)

    print_section("COFFEEMATCH - ASSOCIATION ANALYSIS MENGGUNAKAN ALGORITMA FP-GROWTH")
    print(f"Direktori Proyek : {root_dir}")
    print(f"File Konfigurasi : {config_path.relative_to(root_dir)}")
    print(f"File Dataset     : {csv_path.relative_to(root_dir)}")

    # ------------------------------------------------------------------
    # TAHAP 1: DATA PREPROCESSING
    # ------------------------------------------------------------------
    print_section("[TAHAP 1] DATA PREPROCESSING")
    preprocessed_df, transactions_list, onehot_df, quality_report = preprocess_transactions(
        csv_path=csv_path,
        config=config,
        output_csv_path=results_dir / "preprocessed_transactions.csv",
    )
    total_tx = len(transactions_list)
    min_support, min_sup_count = resolve_min_support_count(total_tx, config)
    min_confidence = float(config["parameters"]["min_confidence"])
    precision = int(config["parameters"].get("decimal_precision", 4))

    print(f"Jumlah baris awal            : {quality_report['initial_row_count']}")
    print(f"Jumlah transaksi valid       : {quality_report['valid_transaction_count']}")
    print(f"Data kosong (Transaction_ID) : {quality_report['missing_transaction_id_count']}")
    print(f"Data kosong (Items)          : {quality_report['missing_items_count']}")
    print(f"Duplikasi Transaction_ID     : {quality_report['duplicate_transaction_id_count']}")
    print(
        f"Duplikasi item dlm transaksi : {quality_report['duplicate_items_within_transaction_count']}"
    )
    print(f"Jumlah produk unik teramati  : {quality_report['unique_products_count']}")
    print(
        f"Parameter Analisis           : Min. Support = {min_support*100:.2f}% "
        f"({min_sup_count} transaksi), Min. Confidence = {min_confidence*100:.2f}%"
    )

    # ------------------------------------------------------------------
    # TAHAP 2: PERHITUNGAN FREKUENSI & SUPPORT ITEM
    # ------------------------------------------------------------------
    print_section("[TAHAP 2] PERHITUNGAN FREKUENSI & SUPPORT SETIAP PRODUK")
    freq_df, frequent_counts, frequent_items_ordered = compute_item_frequencies(
        transactions_list=transactions_list,
        config=config,
        output_csv_path=results_dir / "item_frequencies.csv",
    )
    print(freq_df.to_string(index=False))
    print(f"\nUrutan Frequent Item Global  : {' > '.join(frequent_items_ordered)}")

    # ------------------------------------------------------------------
    # TAHAP 3: PENGURUTAN TRANSAKSI
    # ------------------------------------------------------------------
    print_section("[TAHAP 3] PENGURUTAN TRANSAKSI BERDASARKAN FREKUENSI GLOBAL")
    sorted_df, sorted_transactions = sort_transactions_by_frequency(
        transactions_list=transactions_list,
        frequent_items_ordered=frequent_items_ordered,
        output_csv_path=results_dir / "sorted_transactions.csv",
    )
    print(sorted_df.to_string(index=False))

    # ------------------------------------------------------------------
    # TAHAP 4: KONSTRUKSI FP-TREE SECARA BERTAHAP
    # ------------------------------------------------------------------
    print_section("[TAHAP 4] KONSTRUKSI FP-TREE & HEADER TABLE")
    fp_tree = build_fp_tree(
        sorted_transactions=sorted_transactions,
        ordered_frequent_items=frequent_items_ordered,
    )
    export_fp_tree_artifacts(
        tree=fp_tree,
        json_path=results_dir / "fp_tree_structure.json",
        mermaid_path=results_dir / "fp_tree.mmd",
    )

    for step_info in fp_tree.construction_steps[1:]:
        tid = step_info["transaction_id"]
        items_str = ", ".join(step_info["inserted_items"])
        print(f"Langkah {step_info['step']:02d} ({tid}) -> [{items_str}]")
        for act in step_info["actions"]:
            print(f"   - {act}")

    print("\nStruktur Akhir FP-Tree:")
    print(fp_tree.render_ascii())

    print("\nRingkasan Header Table & Node-Link:")
    for item in fp_tree.ordered_items:
        entry = fp_tree.header_table[item]
        chain_desc = " -> ".join(f"{n.node_id}(count={n.count})" for n in entry.iter_nodes())
        print(f"  - {item:12s} | Total = {entry.total_count} | Rantai Node: {chain_desc}")

    # ------------------------------------------------------------------
    # TAHAP 5: CONDITIONAL PATTERN BASE, CONDITIONAL FP-TREE & MINING MANUAL
    # ------------------------------------------------------------------
    print_section("[TAHAP 5] CONDITIONAL PATTERN BASE & CONDITIONAL FP-TREE")
    cond_records: list[ConditionalTreeRecord] = []
    manual_patterns = mine_fp_tree_recursive(
        tree=fp_tree,
        min_support_count=min_sup_count,
        global_item_order=frequent_items_ordered,
        current_suffix=None,
        top_level_records=cond_records,
    )
    cpb_df = export_conditional_artifacts(
        records=cond_records,
        cpb_csv_path=results_dir / "conditional_pattern_base.csv",
        cond_trees_dir=cond_trees_dir,
    )
    print(cpb_df.to_string(index=False))

    print("\nRingkasan Pembentukan Conditional FP-Tree per Suffix:")
    for rec in cond_records:
        print(f"\n* Suffix Item: {rec.suffix_item} (Frekuensi = {rec.suffix_count})")
        print(f"  - Frekuensi Item di CPB     : {rec.raw_item_counts if rec.raw_item_counts else 'Kosong'}")
        print(
            f"  - Item Lolos (>= {min_sup_count})         : "
            f"{rec.surviving_item_counts if rec.surviving_item_counts else 'Tidak ada'}"
        )
        print(
            f"  - Item Dieliminasi (< {min_sup_count})    : "
            f"{rec.eliminated_item_counts if rec.eliminated_item_counts else 'Tidak ada'}"
        )
        pats = ", ".join(f"{{{', '.join(p)}}}: {c}" for p, c in rec.generated_patterns)
        print(f"  - Frequent Pattern          : {pats}")

    # ------------------------------------------------------------------
    # TAHAP 6: FREQUENT ITEMSET (MANUAL VS MLXTEND)
    # ------------------------------------------------------------------
    print_section("[TAHAP 6] DAFTAR LENGKAP FREQUENT ITEMSET")
    frequent_itemsets_df = format_frequent_itemsets_table(
        manual_patterns=manual_patterns,
        total_transactions=total_tx,
        global_item_order=frequent_items_ordered,
        precision=precision,
        output_csv_path=results_dir / "frequent_itemsets.csv",
    )
    print(frequent_itemsets_df.to_string(index=False))

    _, mlxtend_itemsets_df = run_mlxtend_fpgrowth(
        transactions_list=transactions_list,
        min_support=min_support,
    )

    # ------------------------------------------------------------------
    # TAHAP 7: ASSOCIATION RULES
    # ------------------------------------------------------------------
    print_section("[TAHAP 7] PEMBENTUKAN ASSOCIATION RULES (SUPPORT, CONFIDENCE, LIFT)")
    rules_df = generate_manual_association_rules(
        frequent_patterns=manual_patterns,
        total_transactions=total_tx,
        min_confidence=min_confidence,
        global_item_order=frequent_items_ordered,
        precision=precision,
        output_csv_path=results_dir / "association_rules.csv",
    )
    print(rules_df.to_string(index=False))

    all_mlx_rules, filtered_mlx_rules = generate_mlxtend_association_rules(
        mlxtend_itemsets_df=mlxtend_itemsets_df,
        total_transactions=total_tx,
        min_confidence=min_confidence,
    )

    # ------------------------------------------------------------------
    # TAHAP 8: VALIDASI HASIL MANUAL VS MLXTEND
    # ------------------------------------------------------------------
    print_section("[TAHAP 8] VALIDASI SILANG PERHITUNGAN MANUAL VS LIBRARY MLXTEND")
    fpgrowth_val = validate_fpgrowth_results(
        transactions_list=transactions_list,
        freq_df=freq_df,
        fp_tree=fp_tree,
        manual_patterns=manual_patterns,
        mlxtend_itemsets_df=mlxtend_itemsets_df,
        min_support_count=min_sup_count,
    )
    rules_val = validate_association_rules(
        manual_rules_df=rules_df,
        all_mlxtend_rules_df=all_mlx_rules,
        filtered_mlxtend_rules_df=filtered_mlx_rules,
        precision=precision,
    )

    validation_summary = {
        "fpgrowth_validation": fpgrowth_val,
        "association_rules_validation": rules_val,
        "overall_valid": bool(
            fpgrowth_val["all_item_frequencies_valid"]
            and fpgrowth_val["tree_structure_valid"]
            and fpgrowth_val["all_frequent_itemsets_valid"]
            and rules_val["all_rule_metrics_valid"]
        ),
    }
    with open(results_dir / "validation_summary.json", "w", encoding="utf-8") as f:
        json.dump(validation_summary, f, indent=2, ensure_ascii=False)

    print(f"1. Validasi Frekuensi & Support Item       : {'VALID' if fpgrowth_val['all_item_frequencies_valid'] else 'TIDAK VALID'}")
    print(
        f"2. Validasi Struktur Counter Root FP-Tree  : {'VALID' if fpgrowth_val['tree_structure_valid'] else 'TIDAK VALID'} "
        f"({fpgrowth_val['tree_root_counter_sum']}/{fpgrowth_val['expected_non_empty_transactions']} transaksi)"
    )
    print(
        f"3. Validasi Frequent Itemset vs MLxtend    : {'VALID' if fpgrowth_val['all_frequent_itemsets_valid'] else 'TIDAK VALID'} "
        f"(Manual={fpgrowth_val['manual_frequent_itemsets_count']}, MLxtend={fpgrowth_val['mlxtend_frequent_itemsets_count']})"
    )
    print(
        f"4. Validasi Association Rules vs MLxtend   : {'VALID' if rules_val['all_rule_metrics_valid'] else 'TIDAK VALID'} "
        f"(Total={rules_val['total_manual_rules']}, Lolos={rules_val['manual_passed_rules_count']})"
    )
    print(f"STATUS KESELURUHAN VALIDASI                : {'100% KONSISTEN & VALID' if validation_summary['overall_valid'] else 'PERLU DIPERIKSA'}")

    # ------------------------------------------------------------------
    # TAHAP 9: VISUALISASI
    # ------------------------------------------------------------------
    print_section("[TAHAP 9] PEMBUATAN VISUALISASI")
    plot_item_frequencies(
        freq_df=freq_df,
        min_support_count=min_sup_count,
        min_support_ratio=min_support,
        output_path=vis_dir / "item_frequencies.png",
    )
    plot_main_fp_tree(
        tree=fp_tree,
        output_paths=[
            results_dir / "fp_tree.png",
            vis_dir / "fp_tree.png",
        ],
    )
    plot_conditional_fp_trees(
        records=cond_records,
        cond_trees_dir=cond_trees_dir,
        combined_output_paths=[
            vis_dir / "conditional_fp_tree.png",
            cond_trees_dir / "all_conditional_fp_trees.png",
        ],
    )
    plot_frequent_itemsets(
        frequent_df=frequent_itemsets_df,
        min_support_ratio=min_support,
        output_path=vis_dir / "frequent_itemsets.png",
    )
    plot_association_rules(
        rules_df=rules_df,
        min_confidence=min_confidence,
        output_path=vis_dir / "association_rules.png",
    )

    print("Seluruh file CSV, JSON, Mermaid, dan PNG berhasil dibuat:")
    print(f"  - {results_dir / 'preprocessed_transactions.csv'}")
    print(f"  - {results_dir / 'item_frequencies.csv'}")
    print(f"  - {results_dir / 'sorted_transactions.csv'}")
    print(f"  - {results_dir / 'fp_tree.png'}")
    print(f"  - {results_dir / 'fp_tree.mmd'}")
    print(f"  - {results_dir / 'fp_tree_structure.json'}")
    print(f"  - {results_dir / 'conditional_pattern_base.csv'}")
    print(f"  - {cond_trees_dir}/ (diagram & JSON Conditional FP-Tree)")
    print(f"  - {results_dir / 'frequent_itemsets.csv'}")
    print(f"  - {results_dir / 'association_rules.csv'}")
    print(f"  - {vis_dir}/ (5 visualisasi utama)")

    if not validation_summary["overall_valid"]:
        raise RuntimeError("Validasi menemukan ketidaksesuaian antara hasil manual dan MLxtend!")

    return {
        "preprocessed_df": preprocessed_df,
        "onehot_df": onehot_df,
        "freq_df": freq_df,
        "sorted_df": sorted_df,
        "fp_tree": fp_tree,
        "cpb_df": cpb_df,
        "cond_records": cond_records,
        "frequent_itemsets_df": frequent_itemsets_df,
        "rules_df": rules_df,
        "validation_summary": validation_summary,
    }


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception as exc:
        print(f"\n[ERROR] Terjadi kesalahan saat menjalankan pipeline: {exc}", file=sys.stderr)
        sys.exit(1)
