# Laporan Validasi Hasil Analisis – Studi Kasus CoffeeMatch (FP-Growth)

Dokumen ini melaporkan hasil validasi menyeluruh yang membandingkan **Perhitungan Manual** (`documentation/manual_calculation.md`), **Implementasi FP-Tree Manual di Python** (`src/fp_tree.py`), **Perhitungan Brute-Force Ground Truth**, serta **Implementasi Pustaka `mlxtend`** (`src/fpgrowth_analysis.py` dan `src/association_rules.py`).

Seluruh pemeriksaan dijalankan pada dataset yang sama (`data/transactions.csv`, $N = 12$ transaksi) dengan parameter `Minimum Support = 25%` (`3` transaksi) dan `Minimum Confidence = 60%`. Data hasil validasi otomatis juga tersimpan di `results/validation_summary.json`.

---

## Ringkasan Eksekutif Validasi

| No | Aspek yang Divalidasi | Pembanding | Hasil Pemeriksaan | Status |
|:---:|---|---|---|:---:|
| 1 | Frekuensi kemunculan setiap item | Hitung Manual vs Pandas vs Header Table FP-Tree | 6/6 produk cocok eksak (`9, 8, 7, 4, 3, 2`) | **VALID 100%** |
| 2 | Nilai Support setiap item | Rumus Manual ($c/12$) vs Python (`item_frequencies.csv`) | 6/6 nilai support cocok hingga 4 desimal | **VALID 100%** |
| 3 | Struktur & Counter Node FP-Tree | Penelusuran 12 transaksi vs Node FP-Tree & Node-Link | Total counter anak `NULL` $= 9+1+2 = 12$; seluruh jumlah rantai node-link cocok | **VALID 100%** |
| 4 | Daftar Frequent Itemset | Mining FP-Tree Manual vs `mlxtend.fpgrowth` vs Brute-Force | 12/12 frequent itemset cocok eksak (`0` terlewat, `0` berlebih) | **VALID 100%** |
| 5 | Pembentukan Association Rules | Rumus Manual vs `mlxtend.association_rules` | 18/18 kandidat aturan & 8/8 aturan Lolos cocok eksak | **VALID 100%** |
| 6 | Metrik Support, Confidence, dan Lift | Perhitungan Pecahan Manual vs Output `mlxtend` | Selisih = `0.0000` pada seluruh 18 aturan | **VALID 100%** |

---

## 1. Validasi Frekuensi Item dan Nilai Support (Manual vs Python vs Header Table)

| Produk | Frekuensi Manual | Frekuensi Python (`item_frequencies.csv`) | Total Header Table FP-Tree | Jumlah Rantai *Node-Link* FP-Tree | Support Manual | Support Python | Status Validasi |
|---|---:|---:|---:|---|---:|---:|:---:|
| **Kopi Susu** | 9 | 9 | 9 | `N1(9)` $= 9$ | `0.7500` | `0.7500` | **COCOK** |
| **Croissant** | 8 | 8 | 8 | `N2(7) + N5(1)` $= 8$ | `0.6667` | `0.6667` | **COCOK** |
| **Donat** | 7 | 7 | 7 | `N3(4) + N7(2) + N11(1)` $= 7$ | `0.5833` | `0.5833` | **COCOK** |
| **Americano** | 4 | 4 | 4 | `N4(2) + N6(1) + N10(1)` $= 4$ | `0.3333` | `0.3333` | **COCOK** |
| **Teh** | 3 | 3 | 3 | `N8(2) + N9(1)` $= 3$ | `0.2500` | `0.2500` | **COCOK** |
| **Roti Cokelat** | 2 | 2 | *(Dieliminasi $< 3$)* | *(Tidak masuk pohon)* | `0.1667` | `0.1667` | **COCOK** |

---

## 2. Validasi Struktur FP-Tree Manual terhadap Transaksi Terurut

Pemeriksaan integritas struktural pada `results/fp_tree_structure.json`:

1. **Kelengkapan Transaksi pada Akar (`NULL`):**
   - Cabang 1 (`N1: Kopi Susu`): `count = 9` (mewakili `T001, T002, T003, T005, T007, T008, T010, T011, T012`).
   - Cabang 2 (`N5: Croissant`): `count = 1` (mewakili `T004`).
   - Cabang 3 (`N7: Donat`): `count = 2` (mewakili `T006, T009`).
   - **Total Counter Anak Langsung `NULL`:** $9 + 1 + 2 = \mathbf{12\text{ transaksi}}$ (seluruh 12 transaksi terwakili tanpa ada yang hilang atau terhitung ganda).

2. **Konsistensi Invarian Anak-Induk (*Parent-Child Counter Invariant*):**
   Pada setiap simpul di FP-Tree, jumlah *counter* seluruh simpul anak tidak pernah melebihi *counter* simpul induknya (selisihnya adalah transaksi yang berhenti tepat di simpul induk tersebut):
   - Di bawah `N1 (Kopi Susu : 9)` $\rightarrow$ anak: `N2 (7) + N10 (1) + N11 (1) = 9` (0 transaksi berhenti di `N1`).
   - Di bawah `N2 (Croissant : 7)` $\rightarrow$ anak: `N3 (4) + N4 (2) = 6` (selisih $7 - 6 = 1$ adalah transaksi `T005: [Kopi Susu, Croissant]` yang berhenti tepat di `N2`).
   - Di bawah `N3 (Donat : 4)` $\rightarrow$ anak: `N9 (1)` (selisih $4 - 1 = 3$ adalah transaksi `T001, T003, T007` yang berhenti tepat di `N3`).
   - Di bawah `N5 (Croissant : 1)` $\rightarrow$ anak: `N6 (1)` (cocok dengan `T004`).
   - Di bawah `N7 (Donat : 2)` $\rightarrow$ anak: `N8 (2)` (cocok dengan `T006` dan `T009`).

---

## 3. Validasi Frequent Itemset (FP-Tree Manual vs Library `mlxtend` vs Ground Truth)

| No | Kategori | Frequent Itemset | Count Manual FP-Tree | Count `mlxtend` | Count Brute-Force | Support Manual | Support `mlxtend` | Selisih | Status |
|:---:|:---:|---|---:|---:|---:|---:|---:|---:|:---:|
| 1 | 1-itemset | `{Kopi Susu}` | 9 | 9 | 9 | `0.7500` | `0.7500` | `0.0000` | **VALID** |
| 2 | 1-itemset | `{Croissant}` | 8 | 8 | 8 | `0.6667` | `0.6667` | `0.0000` | **VALID** |
| 3 | 1-itemset | `{Donat}` | 7 | 7 | 7 | `0.5833` | `0.5833` | `0.0000` | **VALID** |
| 4 | 1-itemset | `{Americano}` | 4 | 4 | 4 | `0.3333` | `0.3333` | `0.0000` | **VALID** |
| 5 | 1-itemset | `{Teh}` | 3 | 3 | 3 | `0.2500` | `0.2500` | `0.0000` | **VALID** |
| 6 | 2-itemset | `{Kopi Susu, Croissant}` | 7 | 7 | 7 | `0.5833` | `0.5833` | `0.0000` | **VALID** |
| 7 | 2-itemset | `{Kopi Susu, Donat}` | 5 | 5 | 5 | `0.4167` | `0.4167` | `0.0000` | **VALID** |
| 8 | 2-itemset | `{Croissant, Donat}` | 4 | 4 | 4 | `0.3333` | `0.3333` | `0.0000` | **VALID** |
| 9 | 2-itemset | `{Kopi Susu, Americano}` | 3 | 3 | 3 | `0.2500` | `0.2500` | `0.0000` | **VALID** |
| 10 | 2-itemset | `{Croissant, Americano}` | 3 | 3 | 3 | `0.2500` | `0.2500` | `0.0000` | **VALID** |
| 11 | 2-itemset | `{Donat, Teh}` | 3 | 3 | 3 | `0.2500` | `0.2500` | `0.0000` | **VALID** |
| 12 | 3-itemset | `{Kopi Susu, Croissant, Donat}` | 4 | 4 | 4 | `0.3333` | `0.3333` | `0.0000` | **VALID** |

- **Frequent Itemset Terlewat (*False Negative*):** `0`
- **Frequent Itemset Palsu (*False Positive*):** `0`

---

## 4. Validasi Association Rules: Support, Confidence, dan Lift (Manual vs `mlxtend`)

Perbandingan seluruh 18 aturan antara perhitungan manual (`src/association_rules.py` & `documentation/manual_calculation.md`) terhadap `mlxtend.frequent_patterns.association_rules`:

| No | Aturan Asosiasi ($A \rightarrow B$) | Support (Manual / MLxtend) | Confidence (Manual / MLxtend) | Lift (Manual / MLxtend) | Status ($\ge 0.60$) | Validasi |
|:---:|---|:---:|:---:|:---:|:---:|:---:|
| 1 | `{Teh} -> {Donat}` | `0.2500` / `0.2500` | `1.0000` / `1.0000` | `1.7143` / `1.7143` | Lolos | **COCOK** |
| 2 | `{Croissant, Donat} -> {Kopi Susu}` | `0.3333` / `0.3333` | `1.0000` / `1.0000` | `1.3333` / `1.3333` | Lolos | **COCOK** |
| 3 | `{Kopi Susu, Donat} -> {Croissant}` | `0.3333` / `0.3333` | `0.8000` / `0.8000` | `1.2000` / `1.2000` | Lolos | **COCOK** |
| 4 | `{Croissant} -> {Kopi Susu}` | `0.5833` / `0.5833` | `0.8750` / `0.8750` | `1.1667` / `1.1667` | Lolos | **COCOK** |
| 5 | `{Kopi Susu} -> {Croissant}` | `0.5833` / `0.5833` | `0.7778` / `0.7778` | `1.1667` / `1.1667` | Lolos | **COCOK** |
| 6 | `{Americano} -> {Croissant}` | `0.2500` / `0.2500` | `0.7500` / `0.7500` | `1.1250` / `1.1250` | Lolos | **COCOK** |
| 7 | `{Americano} -> {Kopi Susu}` | `0.2500` / `0.2500` | `0.7500` / `0.7500` | `1.0000` / `1.0000` | Lolos | **COCOK** |
| 8 | `{Donat} -> {Kopi Susu}` | `0.4167` / `0.4167` | `0.7143` / `0.7143` | `0.9524` / `0.9524` | Lolos | **COCOK** |
| 9 | `{Donat} -> {Croissant}` | `0.3333` / `0.3333` | `0.5714` / `0.5714` | `0.8571` / `0.8571` | Tidak Lolos | **COCOK** |
| 10 | `{Donat} -> {Kopi Susu, Croissant}` | `0.3333` / `0.3333` | `0.5714` / `0.5714` | `0.9796` / `0.9796` | Tidak Lolos | **COCOK** |
| 11 | `{Kopi Susu, Croissant} -> {Donat}` | `0.3333` / `0.3333` | `0.5714` / `0.5714` | `0.9796` / `0.9796` | Tidak Lolos | **COCOK** |
| 12 | `{Kopi Susu} -> {Donat}` | `0.4167` / `0.4167` | `0.5556` / `0.5556` | `0.9524` / `0.9524` | Tidak Lolos | **COCOK** |
| 13 | `{Croissant} -> {Donat}` | `0.3333` / `0.3333` | `0.5000` / `0.5000` | `0.8571` / `0.8571` | Tidak Lolos | **COCOK** |
| 14 | `{Croissant} -> {Kopi Susu, Donat}` | `0.3333` / `0.3333` | `0.5000` / `0.5000` | `1.2000` / `1.2000` | Tidak Lolos | **COCOK** |
| 15 | `{Kopi Susu} -> {Croissant, Donat}` | `0.3333` / `0.3333` | `0.4444` / `0.4444` | `1.3333` / `1.3333` | Tidak Lolos | **COCOK** |
| 16 | `{Donat} -> {Teh}` | `0.2500` / `0.2500` | `0.4286` / `0.4286` | `1.7143` / `1.7143` | Tidak Lolos | **COCOK** |
| 17 | `{Croissant} -> {Americano}` | `0.2500` / `0.2500` | `0.3750` / `0.3750` | `1.1250` / `1.1250` | Tidak Lolos | **COCOK** |
| 18 | `{Kopi Susu} -> {Americano}` | `0.2500` / `0.2500` | `0.3333` / `0.3333` | `1.0000` / `1.0000` | Tidak Lolos | **COCOK** |

---

## 5. Kesimpulan Validasi

Tidak ditemukan perbedaan sedikit pun antara perhitungan manual di atas kertas, algoritma *FP-Tree* rekursif yang ditulis dari nol di Python, maupun fungsi referensi dari pustaka `mlxtend`. Seluruh file CSV, JSON, Mermaid, visualisasi PNG, dan notebook menggunakan sumber data tunggal `data/transactions.csv` secara konsisten.
