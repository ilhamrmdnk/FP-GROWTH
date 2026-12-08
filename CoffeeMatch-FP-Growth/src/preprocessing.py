"""
Modul Data Preprocessing untuk Studi Kasus CoffeeMatch (FP-Growth).

Mencakup:
1. Pembacaan konfigurasi dan dataset transaksi CSV.
2. Pemeriksaan data kosong (missing values) dan transaksi kosong.
3. Pemeriksaan duplikasi Transaction_ID maupun duplikasi item dalam satu transaksi.
4. Pemisahan dan normalisasi nama produk.
5. Transformasi ke format transaksi siap proses dan One-Hot Encoding.
6. Perhitungan frekuensi global item, nilai support, dan status Minimum Support.
7. Pengurutan item dalam setiap transaksi berdasarkan frekuensi global (tertinggi ke terendah).
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd


def load_config(config_path: Path) -> Dict[str, Any]:
    """Membaca file konfigurasi JSON proyek CoffeeMatch."""
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
    return config


def normalize_item_name(item: str, mode: str = "title") -> str:
    """
    Menormalisasi nama produk:
    - Menghapus spasi berlebih di awal/akhir dan spasi ganda di tengah.
    - Menyeragamkan kapitalisasi huruf (default: Title Case).
    """
    cleaned = " ".join(item.strip().split())
    if not cleaned:
        return ""
    if mode == "title":
        return cleaned.title()
    if mode == "lower":
        return cleaned.lower()
    if mode == "upper":
        return cleaned.upper()
    return cleaned


def preprocess_transactions(
    csv_path: Path,
    config: Dict[str, Any],
    output_csv_path: Path | None = None,
) -> Tuple[pd.DataFrame, List[Tuple[str, List[str]]], pd.DataFrame, Dict[str, Any]]:
    """
    Melakukan tahapan Data Preprocessing secara menyeluruh pada dataset transaksi.

    Parameter
    ---------
    csv_path : Path
        Lokasi file `data/transactions.csv`.
    config : Dict[str, Any]
        Konfigurasi dari `config/config.json`.
    output_csv_path : Path | None
        Lokasi penyimpanan hasil preprocessing (`results/preprocessed_transactions.csv`).

    Return
    ------
    preprocessed_df : pd.DataFrame
        Tabel transaksi hasil pembersihan beserta representasi biner produk.
    transactions_list : List[Tuple[str, List[str]]]
        Daftar tuple `(Transaction_ID, [item1, item2, ...])`.
    onehot_df : pd.DataFrame
        Matriks boolean (True/False) siap pakai untuk `mlxtend.frequent_patterns.fpgrowth`.
    quality_report : Dict[str, Any]
        Ringkasan pemeriksaan kualitas data (missing values, duplikasi, validasi katalog).
    """
    prep_cfg = config.get("preprocessing", {})
    delimiter = prep_cfg.get("item_delimiter", ";")
    norm_mode = prep_cfg.get("normalize_case", "title")
    dedup_items = prep_cfg.get("deduplicate_items_in_transaction", True)
    drop_empty = prep_cfg.get("drop_empty_transactions", True)

    # 1. Membaca dataset mentah
    raw_df = pd.read_csv(csv_path, dtype=str)
    raw_df.columns = [col.strip() for col in raw_df.columns]

    if "Transaction_ID" not in raw_df.columns or "Items" not in raw_df.columns:
        raise ValueError(
            "Dataset harus memiliki kolom 'Transaction_ID' dan 'Items'."
        )

    initial_row_count = len(raw_df)

    # 2. Memeriksa nilai kosong (missing values)
    missing_tid_count = int(
        raw_df["Transaction_ID"].isna().sum()
        + (raw_df["Transaction_ID"].fillna("").str.strip() == "").sum()
    )
    missing_items_count = int(
        raw_df["Items"].isna().sum()
        + (raw_df["Items"].fillna("").str.strip() == "").sum()
    )

    working_df = raw_df.copy()
    working_df["Transaction_ID"] = working_df["Transaction_ID"].fillna("").str.strip()
    working_df["Items"] = working_df["Items"].fillna("").str.strip()

    if drop_empty:
        working_df = working_df[
            (working_df["Transaction_ID"] != "") & (working_df["Items"] != "")
        ].copy()

    # 3. Memeriksa duplikasi Transaction_ID (baris struk yang tercatat ganda)
    # Catatan penting Market Basket Analysis:
    # Dua pelanggan berbeda (Transaction_ID berbeda) BOLEH membeli kombinasi item yang sama,
    # sehingga yang merupakan duplikasi data tidak valid adalah Transaction_ID yang ganda.
    duplicate_tid_mask = working_df.duplicated(subset=["Transaction_ID"], keep="first")
    duplicate_tid_count = int(duplicate_tid_mask.sum())
    if duplicate_tid_count > 0:
        working_df = working_df[~duplicate_tid_mask].copy()

    # Daftar nama produk resmi dari katalog (jika didefinisikan di config)
    catalog_cfg = config.get("product_catalog", {})
    catalog_names = [
        info["name"] for _, info in sorted(catalog_cfg.items(), key=lambda x: x[0])
    ]
    catalog_set = set(catalog_names)

    # 4. Memisahkan item, menormalisasi nama produk, dan menghapus duplikasi item di dalam satu transaksi
    transactions_list: List[Tuple[str, List[str]]] = []
    duplicate_items_within_tx_count = 0
    unknown_items: List[str] = []
    cleaned_rows: List[Dict[str, Any]] = []

    for _, row in working_df.iterrows():
        tid = row["Transaction_ID"]
        raw_items_str = row["Items"]
        split_tokens = [
            normalize_item_name(tok, mode=norm_mode)
            for tok in raw_items_str.split(delimiter)
        ]
        split_tokens = [tok for tok in split_tokens if tok != ""]

        if dedup_items:
            unique_tokens: List[str] = []
            seen = set()
            for tok in split_tokens:
                if tok not in seen:
                    seen.add(tok)
                    unique_tokens.append(tok)
                else:
                    duplicate_items_within_tx_count += 1
            final_items = unique_tokens
        else:
            final_items = split_tokens

        if catalog_set:
            for item in final_items:
                if item not in catalog_set and item not in unknown_items:
                    unknown_items.append(item)

        if not final_items and drop_empty:
            continue

        transactions_list.append((tid, final_items))
        cleaned_rows.append(
            {
                "Transaction_ID": tid,
                "Raw_Items": raw_items_str,
                "Normalized_Items": "; ".join(final_items),
                "Item_Count": len(final_items),
            }
        )

    # 5. Membentuk matriks One-Hot Encoding (boolean untuk MLxtend & biner 1/0 untuk CSV)
    all_observed_items = sorted(
        {item for _, items in transactions_list for item in items}
    )
    if catalog_names:
        ordered_columns = [name for name in catalog_names if name in all_observed_items]
        for extra in all_observed_items:
            if extra not in ordered_columns:
                ordered_columns.append(extra)
    else:
        ordered_columns = all_observed_items

    tids = [tid for tid, _ in transactions_list]
    bool_records = []
    for _, items in transactions_list:
        item_set = set(items)
        bool_records.append({col: (col in item_set) for col in ordered_columns})

    onehot_df = pd.DataFrame(bool_records, index=tids)
    onehot_df.index.name = "Transaction_ID"

    preprocessed_df = pd.DataFrame(cleaned_rows)
    for col in ordered_columns:
        preprocessed_df[col] = [int(rec[col]) for rec in bool_records]

    if output_csv_path is not None:
        output_csv_path.parent.mkdir(parents=True, exist_ok=True)
        preprocessed_df.to_csv(output_csv_path, index=False)

    quality_report = {
        "initial_row_count": initial_row_count,
        "valid_transaction_count": len(transactions_list),
        "missing_transaction_id_count": missing_tid_count,
        "missing_items_count": missing_items_count,
        "duplicate_transaction_id_count": duplicate_tid_count,
        "duplicate_items_within_transaction_count": duplicate_items_within_tx_count,
        "unique_products_count": len(ordered_columns),
        "product_columns": ordered_columns,
        "unknown_items": unknown_items,
    }

    return preprocessed_df, transactions_list, onehot_df, quality_report


def resolve_min_support_count(total_transactions: int, config: Dict[str, Any]) -> Tuple[float, int]:
    """
    Menentukan nilai Minimum Support (proporsi) dan Minimum Support Count (jumlah transaksi absolut)
    secara konsisten dari file konfigurasi.
    """
    params = config.get("parameters", {})
    min_support = float(params.get("min_support", 0.25))
    use_ratio = bool(params.get("use_min_support_ratio", True))

    if use_ratio:
        # Gunakan toleransi kecil 1e-9 agar 0.25 * 12 = 3.0 tidak terbulatkan ke 4 akibat floating-point
        min_support_count = int(math.ceil(min_support * total_transactions - 1e-9))
    else:
        min_support_count = int(params.get("min_support_count", 3))
        min_support = min_support_count / total_transactions if total_transactions > 0 else 0.0

    return min_support, max(1, min_support_count)


def compute_item_frequencies(
    transactions_list: List[Tuple[str, List[str]]],
    config: Dict[str, Any],
    output_csv_path: Path | None = None,
) -> Tuple[pd.DataFrame, Dict[str, int], List[str]]:
    """
    Menghitung frekuensi kemunculan setiap item, nilai support, dan status kelolosan Minimum Support.

    Menyimpan tabel dengan kolom:
    | Item | Frekuensi | Support | Status |
    ke `results/item_frequencies.csv`.
    """
    total_tx = len(transactions_list)
    _, min_sup_count = resolve_min_support_count(total_tx, config)
    precision = int(config.get("parameters", {}).get("decimal_precision", 4))

    counter: Counter[str] = Counter()
    for _, items in transactions_list:
        # Dalam satu transaksi, setiap item dihitung maksimal satu kali
        for item in set(items):
            counter[item] += 1

    # Pastikan produk di katalog yang frekuensinya 0 (jika ada) juga tercatat
    catalog_cfg = config.get("product_catalog", {})
    catalog_order = {
        info["name"]: idx
        for idx, (_, info) in enumerate(sorted(catalog_cfg.items(), key=lambda x: x[0]))
    }
    for name in catalog_order:
        counter.setdefault(name, 0)

    # Urutkan dari frekuensi tertinggi ke terendah; jika seri, urutkan berdasarkan urutan katalog / abjad
    sorted_items = sorted(
        counter.items(),
        key=lambda kv: (-kv[1], catalog_order.get(kv[0], 999), kv[0]),
    )

    rows = []
    frequent_items_ordered: List[str] = []
    frequent_counts: Dict[str, int] = {}

    for item, freq in sorted_items:
        support_val = round(freq / total_tx, precision) if total_tx > 0 else 0.0
        passed = freq >= min_sup_count
        status = "Lolos" if passed else "Tidak Lolos"
        rows.append(
            {
                "Item": item,
                "Frekuensi": freq,
                "Support": support_val,
                "Status": status,
            }
        )
        if passed:
            frequent_items_ordered.append(item)
            frequent_counts[item] = freq

    freq_df = pd.DataFrame(rows)
    if output_csv_path is not None:
        output_csv_path.parent.mkdir(parents=True, exist_ok=True)
        freq_df.to_csv(output_csv_path, index=False)

    return freq_df, frequent_counts, frequent_items_ordered


def sort_transactions_by_frequency(
    transactions_list: List[Tuple[str, List[str]]],
    frequent_items_ordered: List[str],
    output_csv_path: Path | None = None,
) -> Tuple[pd.DataFrame, List[Tuple[str, List[str]]]]:
    """
    Menyaring item yang tidak memenuhi Minimum Support dan mengurutkan item pada setiap transaksi
    berdasarkan urutan frekuensi global (dari tertinggi ke terendah).

    Menyimpan perbandingan sebelum dan sesudah pengurutan ke `results/sorted_transactions.csv`.
    """
    rank_map = {item: rank for rank, item in enumerate(frequent_items_ordered)}
    frequent_set = set(frequent_items_ordered)

    sorted_transactions: List[Tuple[str, List[str]]] = []
    table_rows = []

    for tid, raw_items in transactions_list:
        removed_items = [item for item in raw_items if item not in frequent_set]
        kept_items = [item for item in raw_items if item in frequent_set]
        ordered_items = sorted(kept_items, key=lambda x: rank_map[x])

        sorted_transactions.append((tid, ordered_items))
        table_rows.append(
            {
                "Transaction_ID": tid,
                "Sebelum_Pengurutan": "; ".join(raw_items),
                "Item_Dieliminasi": "; ".join(removed_items) if removed_items else "-",
                "Sesudah_Pengurutan": "; ".join(ordered_items),
            }
        )

    sorted_df = pd.DataFrame(table_rows)
    if output_csv_path is not None:
        output_csv_path.parent.mkdir(parents=True, exist_ok=True)
        sorted_df.to_csv(output_csv_path, index=False)

    return sorted_df, sorted_transactions
