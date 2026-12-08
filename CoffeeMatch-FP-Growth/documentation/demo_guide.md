# Panduan Demonstrasi Langsung (*Live Demo Guide*) – Studi Kasus CoffeeMatch

Panduan ini berisi urutan langkah dan narasi siap baca ketika Anda mendemonstrasikan proyek **CoffeeMatch – Implementasi Algoritma FP-Growth** secara langsung kepada dosen mata kuliah **Pengantar Sains Data (PSD)** dengan membuka file-file nyata di folder `documentation/`, `data/`, `config/`, `results/`, `visualizations/`, dan menjalankan `main.py` (tanpa slide presentasi/PPT).

---

## Persiapan Singkat Sebelum Demo

1. Buka folder `CoffeeMatch-FP-Growth/` pada code editor (VS Code / Antigravity).
2. Buka terminal dan arahkan ke folder proyek:
   ```bash
   cd "/media/ilham/Local Disk/psd/FP GROWTH/CoffeeMatch-FP-Growth"
   ```

---

## Urutan Demonstrasi dan Narasi Penjelasan

### Tahap 1 – Membuka `documentation/study_case.md` untuk Menjelaskan Permasalahan
- **File yang Dibuka:** `documentation/study_case.md` (Bagian 1–6) dan `config/config.json`
- **Yang Ditunjuk di Layar:** Identitas CoffeeMatch, 4 permasalahan bisnis, tujuan analisis, serta parameter di `config/config.json` (`expected_total_transactions: 12`, `min_support: 0.25`, `min_support_count: 3`, `min_confidence: 0.60`).
- **Narasi Singkat:**
  > *"Selamat pagi/siang Bapak/Ibu Dosen. Pada tugas ini saya merancang studi kasus simulasi bernama **CoffeeMatch**, sebuah coffee shop yang memiliki data transaksi pelanggan tetapi belum mengetahui kombinasi produk yang sering dibeli bersamaan untuk strategi bundling dan rekomendasi kasir. Saya menyelesaikannya menggunakan algoritma **FP-Growth** dengan parameter pada `config/config.json`: 12 transaksi, Minimum Support 25% atau minimal 3 transaksi, serta Minimum Confidence 60%."*

---

### Tahap 2 – Membuka `data/transactions.csv` dan `results/preprocessed_transactions.csv`
- **File yang Dibuka:** `data/transactions.csv`, `data/data_dictionary.md`, lalu **`results/preprocessed_transactions.csv`**
- **Yang Ditunjuk di Layar:**
  - `data/transactions.csv`: kolom `Transaction_ID,Items` (`T001` s.d. `T012`).
  - `results/preprocessed_transactions.csv`: 10 kolom hasil preprocessing (`Transaction_ID`, `Raw_Items`, `Normalized_Items`, `Item_Count`, serta matriks biner `1`/`0` untuk `Kopi Susu`, `Americano`, `Teh`, `Croissant`, `Donat`, `Roti Cokelat`).
- **Narasi Singkat:**
  > *"Ini adalah dataset mentah di `data/transactions.csv` berisi 12 transaksi atas 6 produk. Setelah melewati tahap preprocessing, hasilnya tersimpan di `results/preprocessed_transactions.csv` yang memeriksa data kosong dan duplikasi struk, menormalisasi nama item, menghitung `Item_Count`, sekaligus mengubah tiap transaksi menjadi matriks biner 1 dan 0."*

---

### Tahap 3 – Membuka `results/item_frequencies.csv` untuk Menjelaskan Frekuensi dan Support
- **File yang Dibuka:** **`results/item_frequencies.csv`** (didampingi `visualizations/item_frequencies.png`)
- **Yang Ditunjuk di Layar:** Keempat kolom `Item,Frekuensi,Support,Status` — 5 item berstatus `Lolos` (`Kopi Susu: 9 / 0.75`, `Croissant: 8 / 0.6667`, `Donat: 7 / 0.5833`, `Americano: 4 / 0.3333`, `Teh: 3 / 0.25`) dan 1 item `Tidak Lolos` (`Roti Cokelat: 2 / 0.1667`).
- **Narasi Singkat:**
  > *"Pada pemindaian pertama ke `results/item_frequencies.csv`, kita menghitung frekuensi dan nilai Support tiap produk. Dengan batas Minimum Support 0.25 atau 3 transaksi, lima produk dinyatakan `Lolos`, sedangkan **Roti Cokelat** yang hanya muncul 2 kali (`Support = 0.1667`) berstatus `Tidak Lolos` sehingga dieliminasi sebelum membangun FP-Tree."*

---

### Tahap 4 – Membuka `results/sorted_transactions.csv` untuk Menunjukkan Pengurutan
- **File yang Dibuka:** **`results/sorted_transactions.csv`**
- **Yang Ditunjuk di Layar:** Kolom `Transaction_ID`, `Sebelum_Pengurutan`, `Item_Dieliminasi` (`Roti Cokelat` pada `T003` dan `T009`, lainnya `-`), serta `Sesudah_Pengurutan` (mengikuti urutan `Kopi Susu > Croissant > Donat > Americano > Teh`).
- **Narasi Singkat:**
  > *"Di `results/sorted_transactions.csv`, `Roti Cokelat` dihapus dari `T003` dan `T009`, lalu sisa produk di setiap transaksi diurutkan dari frekuensi global tertinggi ke terendah. Misalnya pada `T008`, `Americano; Kopi Susu; Croissant` diurutkan menjadi `Kopi Susu; Croissant; Americano` agar menyatu dengan jalur `T002` di dekat akar FP-Tree."*

---

### Tahap 5 – Membuka `results/fp_tree.png` (serta `fp_tree.mmd` & `fp_tree_structure.json`)
- **File yang Dibuka:** **`results/fp_tree.png`**, **`results/fp_tree.mmd`**, dan **`results/fp_tree_structure.json`**
- **Yang Ditunjuk di Layar:**
  - Di `results/fp_tree.png`: Simpul `NULL (Root)`, 3 cabang utama (`Kopi Susu : 9 [N1]`, `Croissant : 1 [N5]`, `Donat : 2 [N7]`), kotak **HEADER TABLE** di sisi kiri, dan garis putus-putus **Node-Link**.
  - Di `results/fp_tree_structure.json`: `total_nodes_including_root: 12` dan `construction_steps` (`step 0: INIT` sampai `step 12: T012`).
- **Narasi Singkat:**
  > *"Hasil pemindaian kedua membentuk FP-Tree di `results/fp_tree.png`, dengan struktur detail per langkah transaksi tercatat di `results/fp_tree_structure.json` dan kode Mermaid di `results/fp_tree.mmd`. Sembilan transaksi yang diawali Kopi Susu bergabung pada node `N1 (Counter: 9)`, `T004` membentuk cabang `N5 (Croissant: 1)`, serta `T006` dan `T009` membentuk cabang `N7 (Donat: 2)`. Total counter anak langsung `NULL` adalah `9 + 1 + 2 = 12` transaksi, dan Header Table merangkai item yang sama lintas cabang melalui Node-Link."*

---

### Tahap 6 – Membuka `results/conditional_pattern_base.csv` untuk Menjelaskan Pola Prefix
- **File yang Dibuka:** **`results/conditional_pattern_base.csv`**
- **Yang Ditunjuk di Layar:** Tiga kolom `Suffix Item,Prefix Path,Frequency` (9 baris dari `Teh` di bagian bawah Header Table hingga `Kopi Susu` yang bernilai `(Kosong / Langsung dari NULL),0`).
- **Narasi Singkat:**
  > *"Dari FP-Tree, kita mengekstrak jalur pendahulu secara bottom-up ke `results/conditional_pattern_base.csv`. Contohnya untuk suffix `Teh`, penelusuran dua node Teh menghasilkan dua prefix path: `Donat` dengan `Frequency = 2` dan `Kopi Susu -> Croissant -> Donat` dengan `Frequency = 1`."*

---

### Tahap 7 – Membuka Visualisasi dan Ringkasan di `results/conditional_trees/`
- **File yang Dibuka:**
  - **`results/conditional_trees/conditional_fp_trees_summary.csv`**
  - **`results/conditional_trees/all_conditional_fp_trees.png`** (identik dengan `visualizations/conditional_fp_tree.png`)
  - File spesifik per suffix di `results/conditional_trees/`: `conditional_tree_teh.png`, `conditional_tree_americano.png`, `conditional_tree_donat.png` (beserta `.json` / `.mmd` jika diperlukan)
- **Yang Ditunjuk di Layar:** Penyaringan `Kopi Susu: 1, Croissant: 1` pada `Teh`, pohon 2 cabang pada `Americano` (`N1 -> N2` dan `N3`), serta pohon jalur tunggal pada `Donat` (`N1[Kopi Susu:5] -> N2[Croissant:4]`).
- **Narasi Singkat:**
  > *"Seluruh hasil pembentukan Conditional FP-Tree tersimpan di folder `results/conditional_trees/`. Pada `conditional_fp_trees_summary.csv` dan `all_conditional_fp_trees.png`, terlihat pada suffix `Teh` item `Kopi Susu: 1` dan `Croissant: 1` tereliminasi sehingga menyisakan `Donat: 3`. Pada `conditional_tree_americano.png`, pohonnya bercabang dua sehingga melahirkan pasangan 2-item `{Kopi Susu, Americano}: 3` dan `{Croissant, Americano}: 3`, tetapi 3-itemset-nya gugur karena hanya berfrekuensi 2. Sedangkan `conditional_tree_donat.png` menghasilkan 3-itemset `{Kopi Susu, Croissant, Donat}: 4`."*

---

### Tahap 8 – Membuka `results/frequent_itemsets.csv` untuk Menunjukkan Hasil Mining
- **File yang Dibuka:** **`results/frequent_itemsets.csv`** (didampingi `visualizations/frequent_itemsets.png`)
- **Yang Ditunjuk di Layar:** Keempat kolom `Frequent Itemset,Frequency,Support,Kategori` yang memuat 12 baris (`5` baris `1-itemset`, `6` baris `2-itemset`, dan `1` baris `3-itemset`).
- **Narasi Singkat:**
  > *"Hasil akhir penambangan tercatat di `results/frequent_itemsets.csv`, yaitu **12 Frequent Itemset** yang memenuhi Minimum Support >= 0.25: terdiri atas 5 buah `1-itemset`, 6 buah `2-itemset` dengan pasangan tertinggi `Kopi Susu, Croissant` (`Frequency = 7`, `Support = 0.5833`), serta 1 buah `3-itemset` yaitu `Kopi Susu, Croissant, Donat` (`Frequency = 4`, `Support = 0.3333`)."*

---

### Tahap 9 – Membuka `results/association_rules.csv` untuk Menjelaskan Aturan Asosiasi
- **File yang Dibuka:** **`results/association_rules.csv`** (didampingi `visualizations/association_rules.png`)
- **Yang Ditunjuk di Layar:** Tujuh kolom `Antecedent,Consequent,Support,Confidence,Lift,Status,Interpretasi_Lift` — tunjukkan 8 baris teratas berstatus `Lolos` (`Confidence >= 0.60`) dan 10 baris berstatus `Tidak Lolos`, khususnya perbandingan `Teh -> Donat` (`Lift = 1.7143`), `Americano -> Kopi Susu` (`Lift = 1.0`), dan `Donat -> Kopi Susu` (`Confidence = 0.7143`, `Lift = 0.9524`).
- **Narasi Singkat:**
  > *"Di `results/association_rules.csv`, terdapat 18 kandidat aturan asosiasi dengan 8 aturan berstatus `Lolos` Minimum Confidence 60%. Enam aturan memiliki `Asosiasi Positif (Lift > 1)`—tertinggi `Teh -> Donat` dengan `Confidence = 1.0` dan `Lift = 1.7143`, diikuti `Croissant, Donat -> Kopi Susu` dengan `Lift = 1.3333`. Menariknya, `Americano -> Kopi Susu` bernilai `Lift = 1.0` (`Tidak Terdapat Asosiasi Khusus`), dan `Donat -> Kopi Susu` meskipun memiliki `Confidence = 0.7143` ternyata memiliki `Lift = 0.9524` (`Asosiasi Negatif`). Karena itu rekomendasi bundling CoffeeMatch hanya diambil dari aturan yang `Lolos` sekaligus `Lift > 1`."*

---

### Tahap 10 – Menjalankan `main.py` untuk Menunjukkan Implementasi Python
- **File yang Dibuka:** `src/fp_tree.py`, `main.py`, lalu jalankan di Terminal:
  ```bash
  python3 main.py
  ```
  *(Opsional: tunjukkan `notebooks/coffeematch_fpgrowth.ipynb` yang sudah terbuka untuk tampilan interaktif per sel).*
- **Yang Ditunjuk di Layar:** Output terminal `[TAHAP 1]` s.d. `[TAHAP 9]` yang mengeksekusi baik implementasi `FP-Tree` manual maupun `mlxtend` dan memperbarui seluruh file di `results/`.
- **Narasi Singkat:**
  > *"Sekarang saya jalankan `python3 main.py` secara langsung. Program ini menjalankan dua implementasi sekaligus—struktur data `FP-Tree` manual di `src/fp_tree.py` serta pustaka `mlxtend`—lalu menghasilkan kembali seluruh file CSV, JSON, Mermaid, dan visualisasi PNG."*

---

### Tahap 11 – Membuka `documentation/validation_report.md` & `results/validation_summary.json`
- **File yang Dibuka:** **`results/validation_summary.json`**, **`documentation/validation_report.md`**, dan **`documentation/manual_calculation.md`**
- **Yang Ditunjuk di Layar:** Kunci `"overall_valid": true` pada `results/validation_summary.json` serta tabel perbandingan 1-lawan-1 antara perhitungan manual dan `mlxtend`.
- **Narasi Singkat:**
  > *"Sebagai penutup, seluruh perhitungan manual saya jabarkan lengkap di `documentation/manual_calculation.md`, dan hasil validasi otomatisnya tersimpan di `results/validation_summary.json` serta `documentation/validation_report.md` dengan status `overall_valid: true`—membuktikan perhitungan manual, FP-Tree Python, dan library `mlxtend` 100% konsisten. Sekian penjelasan saya, terima kasih Bapak/Ibu Dosen."*
