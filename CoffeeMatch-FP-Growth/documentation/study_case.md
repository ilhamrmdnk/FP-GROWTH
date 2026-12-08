# Studi Kasus CoffeeMatch: Analisis Pola Pembelian Pelanggan Menggunakan Algoritma FP-Growth

> **Catatan Akademik:** Seluruh entitas bisnis (**CoffeeMatch**), katalog produk, dan rekaman transaksi dalam studi kasus ini merupakan **data simulasi fiktif** yang dirancang khusus untuk keperluan pembelajaran dan demonstrasi mata kuliah **Pengantar Sains Data (PSD)** pada topik *Association Rule Mining* (Implementasi Algoritma *FP-Growth*). Seluruh tabel dan struktur pohon pada dokumen ini mengacu langsung secara persis pada hasil komputasi di folder `results/`.

---

## 1. Identitas CoffeeMatch

- **Nama Bisnis:** CoffeeMatch *(Coffee Shop – Simulasi Fiktif)*
- **Jenis Usaha:** Kedai Kopi & *Bakery* Ringan
- **Model Layanan:** Pemesanan langsung di kasir (*dine-in* dan *take-away*) dengan sistem pencatatan struk digital (*Point of Sale* / POS).
- **Lini Produk Utama:** Minuman berbasis kopi (`Kopi Susu`, `Americano`), minuman non-kopi (`Teh`), serta makanan ringan pendamping (`Croissant`, `Donat`, `Roti Cokelat`).

---

## 2. Latar Belakang

Dalam operasional ritel makanan dan minuman, setiap struk transaksi pelanggan menyimpan informasi penting mengenai preferensi kombinasi produk (*market basket*). Selama menjalankan bisnis, **CoffeeMatch** telah mengumpulkan data transaksi pelanggan secara rutin, tetapi data tersebut baru digunakan sebatas rekapitulasi jumlah penjualan per produk secara terpisah.

Pemilik bisnis belum mengetahui produk mana yang sering dibeli secara bersamaan dalam satu transaksi. Sebagaimana dijelaskan oleh Nurasiah (2021) mengenai implementasi algoritma **FP-Growth** pada pengenalan pola penjualan, penambangan pola kemunculan bersama (*frequent itemset*) dan aturan asosiasi (*association rules*) dapat menjadi landasan kuantitatif yang objektif dalam merancang paket produk dan promosi silang (*cross-selling*).

---

## 3. Permasalahan

Berdasarkan kondisi tersebut, permasalahan yang dihadapi CoffeeMatch adalah:
1. **Belum mengetahui kombinasi produk** yang sering dibeli pelanggan secara bersamaan dalam satu transaksi.
2. **Belum mengetahui kekuatan dan arah hubungan pembelian antarproduk**, apakah dua produk saling mendorong pembelian atau sekadar sama-sama populer secara independen.
3. **Belum memiliki strategi *bundling*** (paket hemat) yang disusun berdasarkan pola transaksi aktual.
4. **Belum memanfaatkan data transaksi pada kasir** untuk memberikan rekomendasi penawaran produk tambahan (*cross-selling* / *upselling*).

---

## 4. Tujuan

Analisis ini bertujuan untuk:
1. Menemukan pola pembelian pelanggan CoffeeMatch menggunakan pendekatan **Association Analysis** dengan algoritma **FP-Growth**.
2. Mengetahui kombinasi produk (*Frequent Itemset*: *1-itemset*, *2-itemset*, dan *3-itemset*) yang memenuhi batas *Minimum Support*.
3. Menghitung metrik **Support**, **Confidence**, dan **Lift** untuk seluruh kandidat **Association Rules** secara akurat.
4. Memberikan rekomendasi strategi bisnis berbasis data berdasarkan aturan asosiasi yang lolos *Minimum Confidence* dan memiliki nilai *Lift* positif ($\text{Lift} > 1$).

---

## 5. Dataset dan Atribut

Dataset simulasi disimpan pada `data/transactions.csv` dengan penjelasan lengkap atribut pada `data/data_dictionary.md`. Dataset memuat **12 transaksi (`T001` – `T012`)** dan **6 jenis produk (`P1` – `P6`)**.

### Katalog Produk (`config/config.json`)
| Kode | Nama Produk | Kategori |
|:---:|---|---|
| `P1` | Kopi Susu | Minuman |
| `P2` | Americano | Minuman |
| `P3` | Teh | Minuman |
| `P4` | Croissant | Makanan Ringan |
| `P5` | Donat | Makanan Ringan |
| `P6` | Roti Cokelat | Makanan Ringan |

### Isi Dataset Awal (`data/transactions.csv`)
| Transaction_ID | Items |
|---|---|
| T001 | Kopi Susu; Croissant; Donat |
| T002 | Croissant; Kopi Susu; Americano |
| T003 | Donat; Kopi Susu; Croissant; Roti Cokelat |
| T004 | Americano; Croissant |
| T005 | Kopi Susu; Croissant |
| T006 | Teh; Donat |
| T007 | Croissant; Kopi Susu; Donat |
| T008 | Americano; Kopi Susu; Croissant |
| T009 | Teh; Donat; Roti Cokelat |
| T010 | Kopi Susu; Croissant; Donat; Teh |
| T011 | Americano; Kopi Susu |
| T012 | Donat; Kopi Susu |

---

## 6. Parameter Analisis

Seluruh parameter dikonfigurasi melalui `config/config.json`:

| Parameter | Nilai di `config/config.json` | Arti dan Pengaruh terhadap Hasil Analisis |
|---|:---:|---|
| `expected_total_transactions` | `12` | Jumlah transaksi populasi ($N = 12$) yang menjadi penyebut nilai *Support*. |
| `min_support` | `0.25` (25%) | Proporsi kemunculan minimum suatu *itemset* terhadap seluruh transaksi. Semakin tinggi nilainya, semakin ketat penyaringan *frequent itemset*. |
| `min_support_count` | `3` | Frekuensi kemunculan absolut minimum ($\lceil 0{,}25 \times 12 \rceil = 3$ transaksi). Item/kombinasi dengan frekuensi $< 3$ dieliminasi. |
| `min_confidence` | `0.60` (60%) | Tingkat keyakinan minimum aturan $A \rightarrow B$ agar dinyatakan berstatus `Lolos`. |
| `decimal_precision` | `4` | Pembulatan nilai metrik numerik maksimal hingga 4 angka di belakang koma pada tabel hasil di `results/`. |

---

## 7. Data Preprocessing

Tahap prapemrosesan pada `src/preprocessing.py` melakukan pemeriksaan nilai kosong (`0` data kosong), pemeriksaan duplikasi `Transaction_ID` (`0` struk ganda), pemeriksaan duplikasi item dalam satu transaksi (`0` item ganda), pemisahan item berdasarkan delimiter `;`, normalisasi nama produk (*Title Case*), serta pembentukan representasi biner (`1`/`0`).

Hasil lengkap tersimpan pada **`results/preprocessed_transactions.csv`**:

| Transaction_ID | Raw_Items | Normalized_Items | Item_Count | Kopi Susu | Americano | Teh | Croissant | Donat | Roti Cokelat |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| T001 | Kopi Susu; Croissant; Donat | Kopi Susu; Croissant; Donat | 3 | 1 | 0 | 0 | 1 | 1 | 0 |
| T002 | Croissant; Kopi Susu; Americano | Croissant; Kopi Susu; Americano | 3 | 1 | 1 | 0 | 1 | 0 | 0 |
| T003 | Donat; Kopi Susu; Croissant; Roti Cokelat | Donat; Kopi Susu; Croissant; Roti Cokelat | 4 | 1 | 0 | 0 | 1 | 1 | 1 |
| T004 | Americano; Croissant | Americano; Croissant | 2 | 0 | 1 | 0 | 1 | 0 | 0 |
| T005 | Kopi Susu; Croissant | Kopi Susu; Croissant | 2 | 1 | 0 | 0 | 1 | 0 | 0 |
| T006 | Teh; Donat | Teh; Donat | 2 | 0 | 0 | 1 | 0 | 1 | 0 |
| T007 | Croissant; Kopi Susu; Donat | Croissant; Kopi Susu; Donat | 3 | 1 | 0 | 0 | 1 | 1 | 0 |
| T008 | Americano; Kopi Susu; Croissant | Americano; Kopi Susu; Croissant | 3 | 1 | 1 | 0 | 1 | 0 | 0 |
| T009 | Teh; Donat; Roti Cokelat | Teh; Donat; Roti Cokelat | 3 | 0 | 0 | 1 | 0 | 1 | 1 |
| T010 | Kopi Susu; Croissant; Donat; Teh | Kopi Susu; Croissant; Donat; Teh | 4 | 1 | 0 | 1 | 1 | 1 | 0 |
| T011 | Americano; Kopi Susu | Americano; Kopi Susu | 2 | 1 | 1 | 0 | 0 | 0 | 0 |
| T012 | Donat; Kopi Susu | Donat; Kopi Susu | 2 | 1 | 0 | 0 | 0 | 1 | 0 |

*(Catatan: `T001` dan `T007` membeli himpunan produk yang sama namun merupakan dua struk pelanggan berbeda sehingga keduanya valid dan tetap dihitung dalam Market Basket Analysis).*

---

## 8. Perhitungan Frekuensi dan Support Setiap Produk

Hasil pemindaian database pertama tersimpan pada **`results/item_frequencies.csv`** (divisualisasikan pada `visualizations/item_frequencies.png`):

| Item | Frekuensi | Support | Status |
|---|---:|---:|---|
| Kopi Susu | 9 | 0.75 | Lolos |
| Croissant | 8 | 0.6667 | Lolos |
| Donat | 7 | 0.5833 | Lolos |
| Americano | 4 | 0.3333 | Lolos |
| Teh | 3 | 0.25 | Lolos |
| Roti Cokelat | 2 | 0.1667 | Tidak Lolos |

**Penjelasan Hasil:**
- **Item yang berstatus `Lolos` ($\text{Frekuensi} \ge 3$ atau $\text{Support} \ge 0.25$):** `Kopi Susu` ($9/12 = 0.75$ atau $75\%$), `Croissant` ($8/12 \approx 0.6667$ atau $66{,}67\%$), `Donat` ($7/12 \approx 0.5833$ atau $58{,}33\%$), `Americano` ($4/12 \approx 0.3333$ atau $33{,}33\%$), dan `Teh` ($3/12 = 0.25$ atau $25\%$).
- **Item yang berstatus `Tidak Lolos` ($\text{Frekuensi} < 3$):** `Roti Cokelat` ($2/12 \approx 0.1667$ atau $16{,}67\%$), sehingga dieliminasi sebelum pembentukan *FP-Tree*.

---

## 9. Pengurutan Transaksi

Kelima *frequent item* memiliki frekuensi berbeda tegas dengan urutan global dari tertinggi ke terendah:
**`Kopi Susu (9) > Croissant (8) > Donat (7) > Americano (4) > Teh (3)`**.

Hasil penyaringan `Roti Cokelat` dan pengurutan setiap transaksi tersimpan pada **`results/sorted_transactions.csv`**:

| Transaction_ID | Sebelum_Pengurutan | Item_Dieliminasi | Sesudah_Pengurutan |
|---|---|---|---|
| T001 | Kopi Susu; Croissant; Donat | - | Kopi Susu; Croissant; Donat |
| T002 | Croissant; Kopi Susu; Americano | - | Kopi Susu; Croissant; Americano |
| T003 | Donat; Kopi Susu; Croissant; Roti Cokelat | Roti Cokelat | Kopi Susu; Croissant; Donat |
| T004 | Americano; Croissant | - | Croissant; Americano |
| T005 | Kopi Susu; Croissant | - | Kopi Susu; Croissant |
| T006 | Teh; Donat | - | Donat; Teh |
| T007 | Croissant; Kopi Susu; Donat | - | Kopi Susu; Croissant; Donat |
| T008 | Americano; Kopi Susu; Croissant | - | Kopi Susu; Croissant; Americano |
| T009 | Teh; Donat; Roti Cokelat | Roti Cokelat | Donat; Teh |
| T010 | Kopi Susu; Croissant; Donat; Teh | - | Kopi Susu; Croissant; Donat; Teh |
| T011 | Americano; Kopi Susu | - | Kopi Susu; Americano |
| T012 | Donat; Kopi Susu | - | Kopi Susu; Donat |

**Mengapa Perlu Diurutkan?** Pengurutan memastikan item dengan frekuensi tertinggi selalu berada paling dekat dengan simpul akar (`NULL`). Dengan demikian, transaksi yang memiliki item awal serupa (seperti `T002` dan `T008` yang setelah diurutkan sama-sama menjadi `Kopi Susu; Croissant; Americano`) dapat **menggabungkan jalur prefix (*shared prefix*) yang sama**, meminimalkan jumlah simpul, dan memampatkan data secara optimal di dalam *FP-Tree*.

---

## 10. Pembentukan FP-Tree

Pemindaian database kedua memasukkan `T001` s.d. `T012` secara bertahap ke dalam **FP-Tree**. Jejak lengkap 13 tahap (`step 0: INIT` s.d. `step 12: T012`), relasi `parent_id`, dan `next_node_link_id` tersimpan pada **`results/fp_tree_structure.json`**, kode diagram pada **`results/fp_tree.mmd`**, dan visualisasi gambar pada **`results/fp_tree.png`** (`total_nodes_including_root = 12`, yaitu `N0` s.d. `N11`).

### Struktur Akhir FP-Tree (`tree_ascii` pada `results/fp_tree_structure.json`)
```text
NULL (Root)
├── Kopi Susu : 9 [N1]
│   ├── Croissant : 7 [N2]
│   │   ├── Donat : 4 [N3]
│   │   │   └── Teh : 1 [N9]
│   │   └── Americano : 2 [N4]
│   ├── Americano : 1 [N10]
│   └── Donat : 1 [N11]
├── Croissant : 1 [N5]
│   └── Americano : 1 [N6]
└── Donat : 2 [N7]
    └── Teh : 2 [N8]
```

### Diagram Mermaid (`results/fp_tree.mmd`)
```mermaid
flowchart TD
    N0(["NULL (Root)"])
    N1["Kopi Susu : 9"]
    N0 --> N1
    N2["Croissant : 7"]
    N1 --> N2
    N3["Donat : 4"]
    N2 --> N3
    N9["Teh : 1"]
    N3 --> N9
    N4["Americano : 2"]
    N2 --> N4
    N10["Americano : 1"]
    N1 --> N10
    N11["Donat : 1"]
    N1 --> N11
    N5["Croissant : 1"]
    N0 --> N5
    N6["Americano : 1"]
    N5 --> N6
    N7["Donat : 2"]
    N0 --> N7
    N8["Teh : 2"]
    N7 --> N8
    N2 -. node-link .-> N5
    N3 -. node-link .-> N7
    N7 -. node-link .-> N11
    N4 -. node-link .-> N6
    N6 -. node-link .-> N10
    N8 -. node-link .-> N9
```

### Header Table dan Rantai *Node-Link* (`header_table` pada `results/fp_tree_structure.json`)
| item | total_count | node_chain (`node_id` : `count`) | Jumlah Counter |
|---|---:|---|---:|
| Kopi Susu | 9 | `N1(9)` | 9 |
| Croissant | 8 | `N2(7) -> N5(1)` | 8 |
| Donat | 7 | `N3(4) -> N7(2) -> N11(1)` | 7 |
| Americano | 4 | `N4(2) -> N6(1) -> N10(1)` | 4 |
| Teh | 3 | `N8(2) -> N9(1)` | 3 |

Jumlah *counter* seluruh anak langsung dari `N0 (NULL)` adalah $9\text{ (`N1`)} + 1\text{ (`N5`)} + 2\text{ (`N7`)} = 12$ transaksi.

---

## 11. Conditional Pattern Base

Dengan menelusuri *Header Table* dari frekuensi terendah ke tertinggi (`Teh` $\rightarrow$ `Americano` $\rightarrow$ `Donat` $\rightarrow$ `Croissant` $\rightarrow$ `Kopi Susu`) mengikuti rantai `node_link`, diperoleh jalur pendahulu (*prefix path*) yang disimpan pada **`results/conditional_pattern_base.csv`**:

| Suffix Item | Prefix Path | Frequency |
|---|---|---:|
| Teh | Donat | 2 |
| Teh | Kopi Susu -> Croissant -> Donat | 1 |
| Americano | Kopi Susu -> Croissant | 2 |
| Americano | Croissant | 1 |
| Americano | Kopi Susu | 1 |
| Donat | Kopi Susu -> Croissant | 4 |
| Donat | Kopi Susu | 1 |
| Croissant | Kopi Susu | 7 |
| Kopi Susu | (Kosong / Langsung dari NULL) | 0 |

*(Catatan: Simpul `Donat : 2 [N7]`, `Croissant : 1 [N5]`, dan `Kopi Susu : 9 [N1]` berada langsung di bawah `NULL` sehingga tidak memiliki item pendahulu pada prefix path).*

---

## 12. Conditional FP-Tree

Berdasarkan *Conditional Pattern Base*, frekuensi item dijumlahkan dan disaring dengan `Minimum Support Count = 3`. Ringkasan hasil pembentukan pohon bersyarat tersimpan pada **`results/conditional_trees/conditional_fp_trees_summary.csv`**, sedangkan rincian struktur JSON, diagram Mermaid (`.mmd`), dan gambar PNG tersimpan di dalam folder **`results/conditional_trees/`**:

### Tabel Ringkasan (`results/conditional_trees/conditional_fp_trees_summary.csv`)
| Suffix_Item | Frekuensi_Suffix | Frekuensi_Item_CPB | Item_Lolos_MinSupport | Item_Tidak_Lolos | Frequent_Pattern_Dihasilkan |
|---|---:|---|---|---|---|
| Teh | 3 | Donat: 3, Kopi Susu: 1, Croissant: 1 | Donat: 3 | Kopi Susu: 1, Croissant: 1 | {Teh}: 3; {Donat, Teh}: 3 |
| Americano | 4 | Kopi Susu: 3, Croissant: 3 | Kopi Susu: 3, Croissant: 3 | - | {Americano}: 4; {Kopi Susu, Americano}: 3; {Croissant, Americano}: 3 |
| Donat | 7 | Kopi Susu: 5, Croissant: 4 | Kopi Susu: 5, Croissant: 4 | - | {Donat}: 7; {Kopi Susu, Donat}: 5; {Croissant, Donat}: 4; {Kopi Susu, Croissant, Donat}: 4 |
| Croissant | 8 | Kopi Susu: 7 | Kopi Susu: 7 | - | {Croissant}: 8; {Kopi Susu, Croissant}: 7 |
| Kopi Susu | 9 | - | - (Pohon Bersyarat Kosong) | - | {Kopi Susu}: 9 |

### Rincian Struktur Masing-Masing File di `results/conditional_trees/`
1. **Suffix `Teh`** (`conditional_tree_teh.json`, `.mmd`, `.png`):  
   `Kopi Susu: 1` dan `Croissant: 1` gugur ($< 3$). Tersisa satu simpul `N0(["NULL (Root)"]) --> N1["Donat : 3"]`, menghasilkan `{Teh}: 3` dan `{Donat, Teh}: 3`.
2. **Suffix `Americano`** (`conditional_tree_americano.json`, `.mmd`, `.png`):  
   Membentuk pohon bersyarat **2 cabang**: `N0 --> N1["Kopi Susu : 3"] --> N2["Croissant : 2"]` dan `N0 --> N3["Croissant : 1"]` (dengan `N2 -. node-link .-> N3`). Saat ditambang secara rekursif, `{Kopi Susu, Americano}: 3` dan `{Croissant, Americano}: 3` lolos, tetapi sub-prefix di atas `Croissant` hanya `Kopi Susu: 2` ($< 3$) sehingga kombinasi 3-item `{Kopi Susu, Croissant, Americano}` tidak lolos.
3. **Suffix `Donat`** (`conditional_tree_donat.json`, `.mmd`, `.png`):  
   Membentuk jalur tunggal `N0 --> N1["Kopi Susu : 5"] --> N2["Croissant : 4"]`, menghasilkan `{Donat}: 7`, `{Kopi Susu, Donat}: 5`, `{Croissant, Donat}: 4`, serta *3-itemset* `{Kopi Susu, Croissant, Donat}: 4`.
4. **Suffix `Croissant`** (`conditional_tree_croissant.json`, `.mmd`, `.png`):  
   Membentuk jalur tunggal `N0 --> N1["Kopi Susu : 7"]`, menghasilkan `{Croissant}: 8` dan `{Kopi Susu, Croissant}: 7`.
5. **Suffix `Kopi Susu`** (`conditional_tree_kopi_susu.json`, `.mmd`):  
   Pohon bersyarat kosong (`N0(["NULL (Root)"])`, tanpa file `.png` individual), menghasilkan `{Kopi Susu}: 9`.
6. **Visualisasi Gabungan:** `results/conditional_trees/all_conditional_fp_trees.png` (identik dengan `visualizations/conditional_fp_tree.png`).

---

## 13. Frequent Itemset

Seluruh **12 Frequent Itemset** yang ditemukan (dikelompokkan ke dalam `1-itemset`, `2-itemset`, dan `3-itemset`) tersimpan pada **`results/frequent_itemsets.csv`** (serta divisualisasikan pada `visualizations/frequent_itemsets.png`):

| Frequent Itemset | Frequency | Support | Kategori |
|---|---:|---:|---|
| Kopi Susu | 9 | 0.75 | 1-itemset |
| Croissant | 8 | 0.6667 | 1-itemset |
| Donat | 7 | 0.5833 | 1-itemset |
| Americano | 4 | 0.3333 | 1-itemset |
| Teh | 3 | 0.25 | 1-itemset |
| Kopi Susu, Croissant | 7 | 0.5833 | 2-itemset |
| Kopi Susu, Donat | 5 | 0.4167 | 2-itemset |
| Croissant, Donat | 4 | 0.3333 | 2-itemset |
| Kopi Susu, Americano | 3 | 0.25 | 2-itemset |
| Croissant, Americano | 3 | 0.25 | 2-itemset |
| Donat, Teh | 3 | 0.25 | 2-itemset |
| Kopi Susu, Croissant, Donat | 4 | 0.3333 | 3-itemset |

**Ringkasan per Kelompok:**
- **1-itemset:** 5 itemset (`Kopi Susu`, `Croissant`, `Donat`, `Americano`, `Teh`).
- **2-itemset:** 6 itemset (tertinggi `Kopi Susu, Croissant` pada 7 transaksi / Support `0.5833`).
- **3-itemset:** 1 itemset (`Kopi Susu, Croissant, Donat` pada 4 transaksi / Support `0.3333`).
- **4-itemset:** Tidak tersedia yang memenuhi `Minimum Support Count = 3`.

---

## 14. Association Rules

Berbeda dengan *Frequent Itemset* yang tidak memiliki arah, **Association Rules** menyatakan implikasi berarah $A \rightarrow B$ (*Antecedent* $\rightarrow$ *Consequent*). Dari 6 buah *2-itemset* ($6 \times 2 = 12$ aturan) dan 1 buah *3-itemset* ($6$ aturan), terbentuk **18 kandidat aturan** yang disimpan lengkap pada **`results/association_rules.csv`** (`Minimum Confidence = 0.60` / `60%`):

| Antecedent | Consequent | Support | Confidence | Lift | Status | Interpretasi_Lift |
|---|---|---:|---:|---:|---|---|
| Teh | Donat | 0.25 | 1.0 | 1.7143 | Lolos | Asosiasi Positif (Lift > 1) |
| Croissant, Donat | Kopi Susu | 0.3333 | 1.0 | 1.3333 | Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu, Donat | Croissant | 0.3333 | 0.8 | 1.2 | Lolos | Asosiasi Positif (Lift > 1) |
| Croissant | Kopi Susu | 0.5833 | 0.875 | 1.1667 | Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu | Croissant | 0.5833 | 0.7778 | 1.1667 | Lolos | Asosiasi Positif (Lift > 1) |
| Americano | Croissant | 0.25 | 0.75 | 1.125 | Lolos | Asosiasi Positif (Lift > 1) |
| Americano | Kopi Susu | 0.25 | 0.75 | 1.0 | Lolos | Tidak Terdapat Asosiasi Khusus (Lift = 1) |
| Donat | Kopi Susu | 0.4167 | 0.7143 | 0.9524 | Lolos | Asosiasi Negatif (Lift < 1) |
| Donat | Croissant | 0.3333 | 0.5714 | 0.8571 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Donat | Kopi Susu, Croissant | 0.3333 | 0.5714 | 0.9796 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Kopi Susu, Croissant | Donat | 0.3333 | 0.5714 | 0.9796 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Kopi Susu | Donat | 0.4167 | 0.5556 | 0.9524 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Croissant | Donat | 0.3333 | 0.5 | 0.8571 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Croissant | Kopi Susu, Donat | 0.3333 | 0.5 | 1.2 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu | Croissant, Donat | 0.3333 | 0.4444 | 1.3333 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Donat | Teh | 0.25 | 0.4286 | 1.7143 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Croissant | Americano | 0.25 | 0.375 | 1.125 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu | Americano | 0.25 | 0.3333 | 1.0 | Tidak Lolos | Tidak Terdapat Asosiasi Khusus (Lift = 1) |

---

## 15. Perhitungan Support, Confidence, dan Lift

Rumus yang digunakan pada `src/association_rules.py`:
1. **Support($A \rightarrow B$):** $\dfrac{\text{Count}(A \cup B)}{N}$
2. **Confidence($A \rightarrow B$):** $\dfrac{\text{Support}(A \cup B)}{\text{Support}(A)} = \dfrac{\text{Count}(A \cup B)}{\text{Count}(A)}$
3. **Lift($A \rightarrow B$):** $\dfrac{\text{Confidence}(A \rightarrow B)}{\text{Support}(B)}$

Contoh verifikasi pada aturan **`Croissant -> Kopi Susu`**:
- $\text{Support} = \dfrac{7}{12} \approx 0.5833$ ($58{,}33\%$)
- $\text{Confidence} = \dfrac{7}{8} = 0.875$ ($87{,}50\% \ge 60\% \implies \text{Lolos}$)
- $\text{Lift} = \dfrac{0.875}{0.75} = \dfrac{7/8}{9/12} = \dfrac{7}{6} \approx 1.1667 > 1$ (`Asosiasi Positif (Lift > 1)`)

*(Perhitungan manual lengkap ke-18 aturan dijabarkan pada `documentation/manual_calculation.md`).*

---

## 16. Interpretasi Hasil

Dari 8 aturan berstatus `Lolos` (`Confidence >= 0.60`), diperoleh tiga kategori interpretasi *Lift* yang sangat penting secara analitik:

1. **Enam Aturan Berstatus `Lolos` dengan `Asosiasi Positif (Lift > 1)`:**
   - **`Teh -> Donat`** (`Support = 0.25`, `Confidence = 1.0`, `Lift = 1.7143`): Asosiasi positif paling kuat; seluruh pembeli `Teh` selalu membeli `Donat` (peluang membeli `Donat` naik 1,71 kali lipat).
   - **`Croissant, Donat -> Kopi Susu`** (`Support = 0.3333`, `Confidence = 1.0`, `Lift = 1.3333`) dan **`Kopi Susu, Donat -> Croissant`** (`Support = 0.3333`, `Confidence = 0.8`, `Lift = 1.2`): Menunjukkan sinergi kuat paket tiga item `Kopi Susu + Croissant + Donat`.
   - **`Croissant -> Kopi Susu`** (`Confidence = 0.875`, `Lift = 1.1667`) dan **`Kopi Susu -> Croissant`** (`Confidence = 0.7778`, `Lift = 1.1667`): Pasangan produk utama dengan `Support` tertinggi (`0.5833` atau 7/12 transaksi).
   - **`Americano -> Croissant`** (`Support = 0.25`, `Confidence = 0.75`, `Lift = 1.125`): 75% pembeli kopi hitam `Americano` memilih `Croissant` sebagai makanan pendamping.
2. **Satu Aturan Berstatus `Lolos` dengan `Tidak Terdapat Asosiasi Khusus (Lift = 1)`:**
   - **`Americano -> Kopi Susu`** (`Support = 0.25`, `Confidence = 0.75`, `Lift = 1.0`): Peluang membeli `Kopi Susu` saat membeli `Americano` (`0.75`) sama persis dengan peluang dasar membeli `Kopi Susu` di seluruh transaksi (`0.75`), sehingga keduanya bersifat independen.
3. **Satu Aturan Berstatus `Lolos` dengan `Asosiasi Negatif (Lift < 1)`:**
   - **`Donat -> Kopi Susu`** (`Support = 0.4167`, `Confidence = 0.7143`, `Lift = 0.9524`): Membuktikan bahwa **Confidence tinggi ($71{,}43\%$) tidak selalu berarti asosiasi positif**. Karena `Kopi Susu` secara umum sudah dibeli pada $75\%$ transaksi (`0.75`), proporsi pembeli `Kopi Susu` di antara pembeli `Donat` (`0.7143`) justru sedikit lebih rendah akibat sebagian pembeli `Donat` memesan `Teh` (`T006` dan `T009`).

---

## 17. Rekomendasi Bisnis

Strategi bisnis CoffeeMatch difokuskan pada 6 aturan yang **berstatus `Lolos` sekaligus memiliki `Lift > 1`**:

1. **Paket Bundling Utama *"Morning Signature"* (`Kopi Susu + Croissant`):**  
   Didukung `Support = 0.5833` dan `Lift = 1.1667` dua arah. Jadikan menu paket unggulan di papan menu utama.
2. **Rekomendasi Kasir *Tea-Time Add-On* (`Teh -> Donat`):**  
   Didukung `Confidence = 1.0` dan `Lift = 1.7143`. Setiap pelanggan yang memesan `Teh` langsung ditawarkan tambahan `Donat` pada layar POS kasir.
3. **Paket Trio *"Sweet & Savory"* (`Kopi Susu + Croissant + Donat`):**  
   Didukung *3-itemset* (`Support = 0.3333`) serta aturan `Croissant, Donat -> Kopi Susu` (`Lift = 1.3333`) dan `Kopi Susu, Donat -> Croissant` (`Lift = 1.2`) untuk menaikkan nilai rata-rata struk belanja (*Average Order Value*).
4. **Paket Sarapan Kopi Hitam (`Americano -> Croissant`):**  
   Didukung `Confidence = 0.75` dan `Lift = 1.125`. Tawarkan tebus hemat `Croissant` khusus pemesan `Americano`.
5. **Efisiensi Promosi & Evaluasi Produk Berfrekuensi Rendah:**  
   Hindari pemberian diskon *bundling* pada `Americano + Kopi Susu` (`Lift = 1.0`) maupun kampanye pendorong `Donat -> Kopi Susu` (`Lift = 0.9524`). Lakukan evaluasi penataan etalase atau uji promosi pengenalan untuk `Roti Cokelat` yang baru mencapai `Support = 0.1667` (`Tidak Lolos`).

---

## 18. Kesimpulan

1. Implementasi algoritma **FP-Growth** berhasil memetakan pola pembelian pelanggan CoffeeMatch secara sistematis hanya dengan dua kali pembacaan dataset melalui struktur **FP-Tree** (`12` simpul termasuk `NULL`).
2. Pada `Minimum Support = 25%` (`3` transaksi), ditemukan **5 produk lolos**, **9 baris rekapitulasi Conditional Pattern Base**, **4 pohon Conditional FP-Tree non-kosong**, serta **12 Frequent Itemset** (`5` *1-itemset*, `6` *2-itemset*, dan `1` *3-itemset*).
3. Pada `Minimum Confidence = 60%`, dari **18 kandidat Association Rules** diperoleh **8 aturan berstatus `Lolos`**, dengan **6 aturan bernilai `Lift > 1`** yang menjadi dasar rekomendasi *bundling* dan *cross-selling*.
4. Berdasarkan `results/validation_summary.json` (`overall_valid: true`), seluruh hasil perhitungan manual, implementasi `FP-Tree` manual di Python, dan pustaka `mlxtend` terbukti **100% konsisten**.

---

## 19. Keterbatasan Analisis

1. **Skala Dataset Simulasi ($N = 12$):** Ukuran transaksi dibuat ringkas agar seluruh tahapan *FP-Tree* dan *Conditional FP-Tree* dapat diverifikasi secara manual; penerapan produksi memerlukan ribuan transaksi agar pola bersifat stabil secara statistik.
2. **Representasi Transaksi Biner (`1`/`0`):** FP-Growth standar belum memperhitungkan jumlah unit per item dalam satu struk maupun besaran margin keuntungan tiap produk.
3. **Belum Memisahkan Dimensi Waktu:** Transaksi pagi, siang, dan sore dianalisis dalam satu kumpulan data sehingga variasi pola berdasarkan jam operasional belum dipisahkan.

---

## Referensi Konseptual

- Han, J., Pei, J., & Yin, Y. (2000). *Mining Frequent Patterns without Candidate Generation*. Proceedings of the 2000 ACM SIGMOD International Conference on Management of Data, 1–12.
- Nurasiah. (2021). *Implementasi Algoritma FP-Growth Pada Pengenalan Pola Penjualan*. TIN: Terapan Informatika Nusantara, Vol. 1 No. 9, hlm. 438–444. *(Referensi konsep penerapan FP-Growth pada pola penjualan; dataset CoffeeMatch merupakan simulasi fiktif mandiri).*
