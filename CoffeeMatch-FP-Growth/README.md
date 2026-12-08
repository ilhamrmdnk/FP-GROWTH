# CoffeeMatch – Association Analysis Menggunakan Algoritma FP-Growth

Proyek pembelajaran dan demonstrasi lengkap **Association Rule Mining** menggunakan algoritma **Frequent Pattern Growth (FP-Growth)** untuk mata kuliah **Pengantar Sains Data (PSD)**.

> **Disclaimer:** **CoffeeMatch**, daftar produk, dan seluruh transaksi pada proyek ini adalah **data simulasi fiktif** yang dirancang khusus untuk keperluan akademik dan demonstrasi algoritma FP-Growth secara manual maupun komputasional.

---

## 1. Deskripsi Proyek

**CoffeeMatch-FP-Growth** adalah repositori studi kasus *end-to-end* yang memodelkan bagaimana sebuah *coffee shop* menganalisis pola keranjang belanja pelanggan (*Market Basket Analysis*). Proyek ini menyediakan dataset transaksi yang terancang rapi, perhitungan manual langkah demi langkah, **dua implementasi Python** (implementasi struktur data `FP-Tree` manual dari nol untuk edukasi dan implementasi berbasis pustaka `mlxtend`), laporan validasi silang 100%, rangkaian tabel CSV/JSON/Mermaid, grafik visualisasi resolusi tinggi, Jupyter Notebook interaktif, serta panduan demonstrasi langsung di hadapan dosen.

---

## 2. Latar Belakang

CoffeeMatch mencatat struk pembelian harian pelanggan yang terdiri atas produk minuman dan makanan ringan, tetapi data tersebut belum diolah untuk menjawab empat persoalan utama:
1. Kombinasi produk apa saja yang sering dibeli secara bersamaan?
2. Seberapa kuat arah hubungan pembelian antarproduk?
3. Paket *bundling* apa yang paling tepat disusun berdasarkan pola transaksi?
4. Produk apa yang sebaiknya direkomendasikan kasir (*cross-selling*) ketika pelanggan memesan menu tertentu?

Algoritma **FP-Growth** dipilih karena mampu menemukan seluruh *Frequent Itemset* hanya dengan **dua kali pemindaian dataset** melalui pemampatan transaksi ke dalam struktur **FP-Tree**, tanpa proses pembangkitan kandidat berulang (*candidate generation*) seperti pada algoritma Apriori.

---

## 3. Tujuan

- Mengimplementasikan tahapan **FP-Growth** secara sistematis mulai dari *Data Preprocessing*, perhitungan frekuensi & *Support*, pengurutan transaksi, konstruksi *FP-Tree*, *Conditional Pattern Base*, *Conditional FP-Tree*, hingga ekstraksi *Frequent Itemset*.
- Membentuk **Association Rules** dan mengevaluasi metrik **Support**, **Confidence**, serta **Lift**.
- Membuktikan konsistensi 100% antara **perhitungan manual**, **implementasi FP-Tree manual di Python**, dan **pustaka `mlxtend`**.
- Menghasilkan rekomendasi strategi bisnis yang objektif bagi CoffeeMatch.

---

## 4. Struktur Folder Proyek

```text
CoffeeMatch-FP-Growth/
│
├── data/
│   ├── transactions.csv                 # Dataset simulasi 12 transaksi CoffeeMatch
│   └── data_dictionary.md               # Penjelasan atribut, kode produk P1-P6, dan desain data
│
├── config/
│   └── config.json                      # Konfigurasi parameter (min_support, min_confidence, katalog)
│
├── src/
│   ├── __init__.py
│   ├── preprocessing.py                 # Pembersihan data, One-Hot Encoding, frekuensi & pengurutan
│   ├── fp_tree.py                       # Implementasi manual FPNode, HeaderTable, Node-Link & mining rekursif
│   ├── fpgrowth_analysis.py             # Implementasi MLxtend & fungsi validasi silang FP-Growth
│   ├── association_rules.py             # Pembentukan & validasi Association Rules (Support, Confidence, Lift)
│   └── visualization.py                 # Pembuatan diagram FP-Tree, Conditional FP-Tree, dan grafik metrik
│
├── results/
│   ├── preprocessed_transactions.csv    # Transaksi bersih + matriks biner 1/0
│   ├── item_frequencies.csv             # Tabel frekuensi, support, dan status Lolos/Tidak Lolos tiap item
│   ├── sorted_transactions.csv          # Perbandingan transaksi sebelum vs sesudah pengurutan frekuensi
│   ├── fp_tree.png                      # Diagram visual struktur FP-Tree lengkap dengan Header Table & Node-Link
│   ├── fp_tree.mmd                      # Kode diagram Mermaid struktur FP-Tree
│   ├── fp_tree_structure.json           # Struktur lengkap node, parent-child, Header Table & log 12 langkah
│   ├── conditional_pattern_base.csv     # Tabel Suffix Item, Prefix Path, dan Frequency
│   ├── frequent_itemsets.csv            # Daftar lengkap 12 Frequent Itemset (1-, 2-, dan 3-itemset)
│   ├── association_rules.csv            # Daftar lengkap 18 Association Rules (Lolos & Tidak Lolos)
│   ├── validation_summary.json          # Ringkasan hasil validasi otomatis JSON
│   └── conditional_trees/               # Detail JSON, Mermaid (.mmd), CSV, dan PNG tiap Conditional FP-Tree
│
├── visualizations/
│   ├── item_frequencies.png             # Grafik frekuensi & batas Minimum Support produk
│   ├── fp_tree.png                      # Diagram FP-Tree utama CoffeeMatch
│   ├── conditional_fp_tree.png          # Panel gabungan seluruh Conditional FP-Tree
│   ├── frequent_itemsets.png            # Grafik Frequent Itemset per kategori k-itemset
│   └── association_rules.png            # Peta sebaran Support-Confidence-Lift & evaluasi Lift aturan lolos
│
├── documentation/
│   ├── study_case.md                    # Dokumentasi utama studi kasus (19 bagian lengkap)
│   ├── manual_calculation.md            # Perhitungan manual langkah demi langkah dengan pecahan asli
│   ├── demo_guide.md                    # Urutan & narasi demonstrasi langsung di depan dosen
│   ├── questions_and_answers.md         # 18 latihan pertanyaan dosen beserta jawaban lengkap
│   └── validation_report.md             # Laporan validasi menyeluruh Manual vs Python vs MLxtend
│
├── notebooks/
│   └── coffeematch_fpgrowth.ipynb       # Jupyter Notebook interaktif lengkap dengan output tereksekusi
│
├── requirements.txt                     # Daftar pustaka Python yang dibutuhkan
├── main.py                              # Skrip utama untuk menjalankan seluruh pipeline dari awal hingga akhir
└── README.md                            # Dokumentasi ringkas proyek
```

---

## 5. Dataset dan Katalog Produk

Dataset (`data/transactions.csv`) memuat **12 transaksi (`T001` – `T012`)** atas **6 produk**:

| Kode | Nama Produk | Kategori | Frekuensi | Support | Status Min. Support (25%) |
|:---:|---|---|---:|---:|:---:|
| `P1` | Kopi Susu | Minuman | 9 | `0.7500` (75,00%) | Lolos |
| `P4` | Croissant | Makanan Ringan | 8 | `0.6667` (66,67%) | Lolos |
| `P5` | Donat | Makanan Ringan | 7 | `0.5833` (58,33%) | Lolos |
| `P2` | Americano | Minuman | 4 | `0.3333` (33,33%) | Lolos |
| `P3` | Teh | Minuman | 3 | `0.2500` (25,00%) | Lolos |
| `P6` | Roti Cokelat | Makanan Ringan | 2 | `0.1667` (16,67%) | Tidak Lolos *(Dieliminasi)* |

---

## 6. Parameter Analisis (`config/config.json`)

| Parameter | Nilai Default | Keterangan |
|---|:---:|---|
| `expected_total_transactions` | `12` | Jumlah transaksi simulasi pada dataset |
| `min_support` | `0.25` (25%) | Proporsi kemunculan minimum suatu itemset |
| `min_support_count` | `3` | Jumlah transaksi minimum ($\lceil 0{,}25 \times 12 \rceil = 3$) |
| `min_confidence` | `0.60` (60%) | Ambang batas keyakinan minimum aturan asosiasi $A \rightarrow B$ |

Anda dapat mengubah nilai `min_support` atau `min_confidence` di dalam `config/config.json`, lalu menjalankan ulang `python3 main.py` untuk memperbarui seluruh tabel hasil dan grafik secara otomatis.

---

## 7. Cara Instalasi

Pastikan Anda menggunakan **Python 3.10+** (telah diuji pada Python 3.12). Instal seluruh dependensi melalui `pip`:

```bash
cd "CoffeeMatch-FP-Growth"
pip install -r requirements.txt
```

*(Apabila menggunakan distribusi Linux modern seperti Ubuntu 24.04 tanpa virtual environment terpisah, Anda dapat menjalankan `pip3 install --user --break-system-packages -r requirements.txt` atau membuat virtual environment terlebih dahulu).*

---

## 8. Cara Menjalankan Program

Jalankan skrip utama `main.py` dari dalam folder `CoffeeMatch-FP-Growth`:

```bash
python3 main.py
```

Program akan menampilkan log sistematis dari **Tahap 1 (Preprocessing)** hingga **Tahap 9 (Visualisasi)** di terminal, memvalidasi kesesuaian perhitungan manual dengan `mlxtend`, serta memperbarui seluruh file di folder `results/` dan `visualizations/`.

---

## 9. Cara Membuka Jupyter Notebook

Untuk menjelajahi analisis secara interaktif per sel, buka file `notebooks/coffeematch_fpgrowth.ipynb` langsung di **VS Code / Antigravity** atau jalankan Jupyter:

```bash
jupyter notebook notebooks/coffeematch_fpgrowth.ipynb
```

Seluruh sel pada notebook telah dieksekusi sehingga tabel dan visualisasi langsung tampil saat file dibuka, serta dapat dijalankan ulang (*Run All*) kapan saja.

---

## 10. Penjelasan Ringkas Hasil Analisis

1. **Kompresi FP-Tree:** Ke-12 transaksi terurut membentuk pohon dengan 12 simpul (termasuk `NULL`) dan 3 cabang utama (`Kopi Susu: 9`, `Croissant: 1`, `Donat: 2`).
2. **12 Frequent Itemset Ditemukan:** Terdiri atas 5 buah *1-itemset*, 6 buah *2-itemset* (tertinggi `{Kopi Susu, Croissant}` dengan Support `58,33%`), dan 1 buah *3-itemset* (`{Kopi Susu, Croissant, Donat}` dengan Support `33,33%`).
3. **Evaluasi 18 Association Rules:** Sebanyak **8 aturan lolos** `Minimum Confidence >= 60%`:
   - **6 aturan memiliki $\text{Lift} > 1$ (Asosiasi Positif):** Dipimpin oleh `{Teh} -> {Donat}` (`Confidence = 100%`, `Lift = 1,7143`), `{Croissant, Donat} -> {Kopi Susu}` (`Confidence = 100%`, `Lift = 1,3333`), `{Kopi Susu, Donat} -> {Croissant}` (`Confidence = 80%`, `Lift = 1,2000`), `{Croissant} <-> {Kopi Susu}` (`Lift = 1,1667`), dan `{Americano} -> {Croissant}` (`Confidence = 75%`, `Lift = 1,1250`).
   - **1 aturan memiliki $\text{Lift} = 1,0000$ (Independen):** `{Americano} -> {Kopi Susu}` (`Confidence = 75%`, sama persis dengan peluang dasar `Kopi Susu` `75%`).
   - **1 aturan memiliki $\text{Lift} < 1$ (Asosiasi Negatif):** `{Donat} -> {Kopi Susu}` (`Confidence = 71,43%`, `Lift = 0,9524`), menjadi contoh pembelajaran penting bahwa *Confidence* tinggi wajib selalu divalidasi dengan *Lift*.

---

## 11. Kesimpulan

Implementasi algoritma **FP-Growth** pada studi kasus **CoffeeMatch** berhasil mengubah data struk transaksi mentah menjadi pengetahuan pola belanja yang tervalidasi 100% baik secara manual maupun komputasional. Temuan tersebut memberikan landasan kuantitatif yang jelas untuk menyusun paket *bundling* (`Kopi Susu + Croissant` dan paket trio `Kopi Susu + Croissant + Donat`) serta rekomendasi *cross-selling* di kasir (`Teh -> Donat` dan `Americano -> Croissant`).
