# Laporan Validasi Hasil Analisis – Studi Kasus CoffeeMatch (FP-Growth)

Dokumen ini menjabarkan hasil validasi menyeluruh yang merujuk langsung pada file hasil komputasi di folder `results/`—khususnya **`results/validation_summary.json`**, **`results/item_frequencies.csv`**, **`results/fp_tree_structure.json`**, **`results/conditional_trees/conditional_fp_trees_summary.csv`**, **`results/frequent_itemsets.csv`**, dan **`results/association_rules.csv`**—serta membandingkannya dengan perhitungan manual (`documentation/manual_calculation.md`) dan pustaka `mlxtend`.

Seluruh pengujian menggunakan sumber dataset tunggal `data/transactions.csv` ($N = 12$ transaksi) dengan parameter `Minimum Support = 25%` (`3` transaksi) dan `Minimum Confidence = 60%`.

---

## Ringkasan Status Validasi (`results/validation_summary.json`)

| Kunci JSON pada `results/validation_summary.json` | Nilai Aktual | Keterangan Validasi |
|---|:---:|---|
| `fpgrowth_validation.total_transactions_checked` | `12` | Seluruh 12 struk transaksi pada `preprocessed_transactions.csv` terproses lengkap. |
| `fpgrowth_validation.all_item_frequencies_valid` | `true` | Frekuensi & Support pada `item_frequencies.csv` cocok dengan penghitungan langsung & Header Table. |
| `fpgrowth_validation.tree_root_counter_sum` | `12` | Jumlah counter anak langsung `NULL` (`9 + 1 + 2 = 12`) sama dengan `expected_non_empty_transactions = 12`. |
| `fpgrowth_validation.tree_structure_valid` | `true` | Struktur simpul `N0`–`N11` dan rantai `node_link` pada `fp_tree_structure.json` valid. |
| `fpgrowth_validation.manual_frequent_itemsets_count` | `12` | Sama persis dengan `mlxtend_frequent_itemsets_count = 12` dan `ground_truth_frequent_itemsets_count = 12`. |
| `fpgrowth_validation.missing_in_manual` / `extra_in_manual` | `[]` / `[]` | Tidak ada *frequent itemset* yang terlewat maupun berlebih. |
| `fpgrowth_validation.all_frequent_itemsets_valid` | `true` | Seluruh 12 *frequent itemset* pada `frequent_itemsets.csv` identik dengan `mlxtend`. |
| `association_rules_validation.total_manual_rules` | `18` | Sama persis dengan `total_mlxtend_rules = 18` pada `association_rules.csv`. |
| `association_rules_validation.manual_passed_rules_count` | `8` | Sama persis dengan `mlxtend_passed_rules_count = 8` (`passed_count_valid = true`). |
| `association_rules_validation.all_rule_metrics_valid` | `true` | Seluruh nilai `Support`, `Confidence`, dan `Lift` cocok dengan `mlxtend`. |
| **`overall_valid`** | **`true`** | **Seluruh hasil manual, FP-Tree Python, dan `mlxtend` 100% konsisten.** |

---

## 1. Validasi Frekuensi Item dan Nilai Support (`item_frequency_checks` & `results/item_frequencies.csv`)

Tabel berikut sesuai persis dengan blok `fpgrowth_validation.item_frequency_checks` di `results/validation_summary.json` serta `results/item_frequencies.csv`:

| `item` | `table_frequency` (`item_frequencies.csv`) | `direct_frequency` (Hitung Manual) | `fp_tree_header_count` | `fp_tree_node_sum` (Rantai `node_link`) | `table_support` | `direct_support` | Status di `item_frequencies.csv` | `is_valid` |
|---|---:|---:|:---:|---|---:|---:|---|:---:|
| Kopi Susu | 9 | 9 | 9 | `9` (`N1:9`) | 0.75 | 0.75 | Lolos | `true` |
| Croissant | 8 | 8 | 8 | `8` (`N2:7 + N5:1`) | 0.6667 | 0.6667 | Lolos | `true` |
| Donat | 7 | 7 | 7 | `7` (`N3:4 + N7:2 + N11:1`) | 0.5833 | 0.5833 | Lolos | `true` |
| Americano | 4 | 4 | 4 | `4` (`N4:2 + N6:1 + N10:1`) | 0.3333 | 0.3333 | Lolos | `true` |
| Teh | 3 | 3 | 3 | `3` (`N8:2 + N9:1`) | 0.25 | 0.25 | Lolos | `true` |
| Roti Cokelat | 2 | 2 | `null` | `null` *(Tidak masuk FP-Tree)* | 0.1667 | 0.1667 | Tidak Lolos | `true` |

---

## 2. Validasi Struktur FP-Tree dan Conditional FP-Tree (`results/fp_tree_structure.json` & `results/conditional_trees/`)

1. **Verifikasi Total Simpul & Akar (`results/fp_tree_structure.json`):**
   - `total_nodes_including_root = 12` (`N0` sebagai `NULL` + `N1` s.d. `N11`).
   - Tiga anak langsung `N0 (NULL)`: `N1 (Kopi Susu : 9)`, `N5 (Croissant : 1)`, dan `N7 (Donat : 2)` dengan total counter $9 + 1 + 2 = 12$ transaksi.
2. **Verifikasi Invarian Counter Anak–Induk pada `results/fp_tree.png` dan `results/fp_tree.mmd`:**
   - Anak `N1 (Kopi Susu : 9)` $\rightarrow$ `N2 (7) + N10 (1) + N11 (1) = 9` (0 transaksi berhenti di `N1`).
   - Anak `N2 (Croissant : 7)` $\rightarrow$ `N3 (4) + N4 (2) = 6` (selisih `1` adalah `T005: Kopi Susu; Croissant`).
   - Anak `N3 (Donat : 4)` $\rightarrow$ `N9 (1)` (selisih `3` adalah `T001`, `T003`, `T007: Kopi Susu; Croissant; Donat`).
   - Anak `N5 (Croissant : 1)` $\rightarrow$ `N6 (1)` (`T004: Croissant; Americano`).
   - Anak `N7 (Donat : 2)` $\rightarrow$ `N8 (2)` (`T006` dan `T009: Donat; Teh`).
3. **Verifikasi Pohon Bersyarat (`results/conditional_trees/`):**
   - `conditional_tree_teh.json`: `total_nodes_including_root = 2` (`N0 -> N1[Donat:3]`), mengeliminasi `Kopi Susu: 1` dan `Croissant: 1`.
   - `conditional_tree_americano.json`: `total_nodes_including_root = 4` (`N0 -> N1[Kopi Susu:3] -> N2[Croissant:2]` dan `N0 -> N3[Croissant:1]`, `node_link: N2 -> N3`).
   - `conditional_tree_donat.json`: `total_nodes_including_root = 3` (`N0 -> N1[Kopi Susu:5] -> N2[Croissant:4]`).
   - `conditional_tree_croissant.json`: `total_nodes_including_root = 2` (`N0 -> N1[Kopi Susu:7]`).
   - `conditional_tree_kopi_susu.json`: `total_nodes_including_root = 1` (`N0` saja, pohon bersyarat kosong).

---

## 3. Validasi Frequent Itemset (`itemset_comparisons` pada `results/validation_summary.json` & `results/frequent_itemsets.csv`)

Pada `results/validation_summary.json`, kunci `itemset` diurutkan secara alfabetis per ukuran $k$, sedangkan pada `results/frequent_itemsets.csv` nama item di dalam `Frequent Itemset` diurutkan berdasarkan urutan frekuensi global (`Kopi Susu > Croissant > Donat > Americano > Teh`). Keduanya merepresentasikan **12 himpunan yang identik**:

| No | `itemset` pada `validation_summary.json` | Nama pada `results/frequent_itemsets.csv` (`Kategori`) | `ground_truth_count` | `manual_fptree_count` | `mlxtend_count` | `manual_support` | `mlxtend_support` | `is_valid` |
|:---:|---|---|---:|---:|---:|---:|---:|:---:|
| 1 | `["Americano"]` | `Americano` (`1-itemset`) | 4 | 4 | 4 | 0.3333 | 0.3333 | `true` |
| 2 | `["Croissant"]` | `Croissant` (`1-itemset`) | 8 | 8 | 8 | 0.6667 | 0.6667 | `true` |
| 3 | `["Donat"]` | `Donat` (`1-itemset`) | 7 | 7 | 7 | 0.5833 | 0.5833 | `true` |
| 4 | `["Kopi Susu"]` | `Kopi Susu` (`1-itemset`) | 9 | 9 | 9 | 0.75 | 0.75 | `true` |
| 5 | `["Teh"]` | `Teh` (`1-itemset`) | 3 | 3 | 3 | 0.25 | 0.25 | `true` |
| 6 | `["Americano", "Croissant"]` | `Croissant, Americano` (`2-itemset`) | 3 | 3 | 3 | 0.25 | 0.25 | `true` |
| 7 | `["Americano", "Kopi Susu"]` | `Kopi Susu, Americano` (`2-itemset`) | 3 | 3 | 3 | 0.25 | 0.25 | `true` |
| 8 | `["Croissant", "Donat"]` | `Croissant, Donat` (`2-itemset`) | 4 | 4 | 4 | 0.3333 | 0.3333 | `true` |
| 9 | `["Croissant", "Kopi Susu"]` | `Kopi Susu, Croissant` (`2-itemset`) | 7 | 7 | 7 | 0.5833 | 0.5833 | `true` |
| 10 | `["Donat", "Kopi Susu"]` | `Kopi Susu, Donat` (`2-itemset`) | 5 | 5 | 5 | 0.4167 | 0.4167 | `true` |
| 11 | `["Donat", "Teh"]` | `Donat, Teh` (`2-itemset`) | 3 | 3 | 3 | 0.25 | 0.25 | `true` |
| 12 | `["Croissant", "Donat", "Kopi Susu"]` | `Kopi Susu, Croissant, Donat` (`3-itemset`) | 4 | 4 | 4 | 0.3333 | 0.3333 | `true` |

---

## 4. Validasi Association Rules (`rule_comparisons` pada `results/validation_summary.json` & `results/association_rules.csv`)

Tabel berikut sesuai persis dalam urutan baris maupun nilai numerik dengan `association_rules_validation.rule_comparisons` pada `results/validation_summary.json` dan `results/association_rules.csv`:

| No | `rule` | `status` | `manual_support` | `mlxtend_support` | `manual_confidence` | `mlxtend_confidence` | `manual_lift` | `mlxtend_lift` | `is_valid` |
|:---:|---|---|---:|---:|---:|---:|---:|---:|:---:|
| 1 | `{Teh} -> {Donat}` | Lolos | 0.25 | 0.25 | 1.0 | 1.0 | 1.7143 | 1.7143 | `true` |
| 2 | `{Croissant, Donat} -> {Kopi Susu}` | Lolos | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.3333 | 1.3333 | `true` |
| 3 | `{Kopi Susu, Donat} -> {Croissant}` | Lolos | 0.3333 | 0.3333 | 0.8 | 0.8 | 1.2 | 1.2 | `true` |
| 4 | `{Croissant} -> {Kopi Susu}` | Lolos | 0.5833 | 0.5833 | 0.875 | 0.875 | 1.1667 | 1.1667 | `true` |
| 5 | `{Kopi Susu} -> {Croissant}` | Lolos | 0.5833 | 0.5833 | 0.7778 | 0.7778 | 1.1667 | 1.1667 | `true` |
| 6 | `{Americano} -> {Croissant}` | Lolos | 0.25 | 0.25 | 0.75 | 0.75 | 1.125 | 1.125 | `true` |
| 7 | `{Americano} -> {Kopi Susu}` | Lolos | 0.25 | 0.25 | 0.75 | 0.75 | 1.0 | 1.0 | `true` |
| 8 | `{Donat} -> {Kopi Susu}` | Lolos | 0.4167 | 0.4167 | 0.7143 | 0.7143 | 0.9524 | 0.9524 | `true` |
| 9 | `{Donat} -> {Croissant}` | Tidak Lolos | 0.3333 | 0.3333 | 0.5714 | 0.5714 | 0.8571 | 0.8571 | `true` |
| 10 | `{Donat} -> {Kopi Susu, Croissant}` | Tidak Lolos | 0.3333 | 0.3333 | 0.5714 | 0.5714 | 0.9796 | 0.9796 | `true` |
| 11 | `{Kopi Susu, Croissant} -> {Donat}` | Tidak Lolos | 0.3333 | 0.3333 | 0.5714 | 0.5714 | 0.9796 | 0.9796 | `true` |
| 12 | `{Kopi Susu} -> {Donat}` | Tidak Lolos | 0.4167 | 0.4167 | 0.5556 | 0.5556 | 0.9524 | 0.9524 | `true` |
| 13 | `{Croissant} -> {Donat}` | Tidak Lolos | 0.3333 | 0.3333 | 0.5 | 0.5 | 0.8571 | 0.8571 | `true` |
| 14 | `{Croissant} -> {Kopi Susu, Donat}` | Tidak Lolos | 0.3333 | 0.3333 | 0.5 | 0.5 | 1.2 | 1.2 | `true` |
| 15 | `{Kopi Susu} -> {Croissant, Donat}` | Tidak Lolos | 0.3333 | 0.3333 | 0.4444 | 0.4444 | 1.3333 | 1.3333 | `true` |
| 16 | `{Donat} -> {Teh}` | Tidak Lolos | 0.25 | 0.25 | 0.4286 | 0.4286 | 1.7143 | 1.7143 | `true` |
| 17 | `{Croissant} -> {Americano}` | Tidak Lolos | 0.25 | 0.25 | 0.375 | 0.375 | 1.125 | 1.125 | `true` |
| 18 | `{Kopi Susu} -> {Americano}` | Tidak Lolos | 0.25 | 0.25 | 0.3333 | 0.3333 | 1.0 | 1.0 | `true` |

---

## 5. Kesimpulan Validasi

Seluruh file keluaran pada folder `results/` telah terverifikasi **100% akurat dan selaras** dengan perhitungan manual maupun pustaka `mlxtend` tanpa satu pun perbedaan frekuensi, struktur simpul pohon, himpunan *frequent itemset*, maupun metrik *Association Rules*.
