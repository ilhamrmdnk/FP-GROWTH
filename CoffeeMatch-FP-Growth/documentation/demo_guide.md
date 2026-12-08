# Panduan Demonstrasi Langsung (*Live Demo Guide*) – Studi Kasus CoffeeMatch

Panduan ini disusun sebagai **alur presentasi tanpa slide (tanpa PPT)** ketika Anda menjelaskan tugas **Association Analysis – Implementasi Algoritma FP-Growth** secara langsung kepada dosen mata kuliah **Pengantar Sains Data (PSD)** dengan membuka file-file proyek di editor (VS Code / Antigravity) dan terminal.

---

## Persiapan Sebelum Demonstrasi (1 Menit)

1. Buka folder `CoffeeMatch-FP-Growth/` pada code editor.
2. Buka panel terminal di bagian bawah editor dan pastikan berada pada folder proyek:
   ```bash
   cd "/media/ilham/Local Disk/psd/FP GROWTH/CoffeeMatch-FP-Growth"
   ```
3. Siapkan urutan tab file sesuai 11 tahapan di bawah ini agar perpindahan penjelasan mengalir rapi.

---

## Urutan Alur Demonstrasi dan Narasi Penjelasan

### Tahap 1 – Menjelaskan Latar Belakang dan Permasalahan Bisnis
- **File yang Dibuka:** `documentation/study_case.md` (Bagian 1 – 6)
- **Hal yang Ditunjukkan di Layar:** Identitas CoffeeMatch, 4 poin permasalahan bisnis, tujuan analisis, dan tabel parameter (`Minimum Support = 25%`, `Minimum Confidence = 60%`).
- **Narasi Singkat:**
  > *"Selamat pagi/siang Bapak/Ibu Dosen. Pada tugas Pengantar Sains Data ini, saya mengangkat studi kasus simulasi bernama **CoffeeMatch**, sebuah coffee shop yang memiliki data struk pembelian pelanggan namun belum mengetahui kombinasi produk yang sering dibeli bersamaan untuk strategi bundling dan cross-selling. Untuk menyelesaikannya tanpa pembangkitan kandidat berulang seperti Apriori, saya mengimplementasikan algoritma **FP-Growth** dengan parameter awal 12 transaksi, Minimum Support 25% atau minimal 3 transaksi, serta Minimum Confidence 60%."*

---

### Tahap 2 – Memperlihatkan Dataset Simulasi dan Kamus Data
- **File yang Dibuka:** `data/transactions.csv` (dan sekilas `data/data_dictionary.md` serta `config/config.json`)
- **Hal yang Ditunjukkan di Layar:** 12 baris transaksi (`T001`–`T012`) yang memuat variasi dari 6 produk (`Kopi Susu`, `Americano`, `Teh`, `Croissant`, `Donat`, `Roti Cokelat`), serta parameter di `config/config.json` yang dapat diubah secara dinamis.
- **Narasi Singkat:**
  > *"Berikut dataset simulasi di `data/transactions.csv` yang terdiri atas 12 transaksi dan 6 jenis produk—3 minuman dan 3 makanan ringan. Urutan produk pada kolom `Items` masih mengikuti urutan pencatatan kasir, misalnya `T003` mencatat `Donat; Kopi Susu; Croissant; Roti Cokelat`. Seluruh parameter ambang batas saya simpan terpisah di `config/config.json`, dan sebelum dianalisis data terlebih dahulu melewati tahap preprocessing ke `results/preprocessed_transactions.csv`."*

---

### Tahap 3 – Menjelaskan Frekuensi Produk dan Penyaringan Minimum Support
- **File yang Dibuka:** `results/item_frequencies.csv` dan `visualizations/item_frequencies.png`
- **Hal yang Ditunjukkan di Layar:** Perbedaan 5 produk berstatus `Lolos` (`Kopi Susu: 9`, `Croissant: 8`, `Donat: 7`, `Americano: 4`, `Teh: 3`) dan 1 produk `Tidak Lolos` (`Roti Cokelat: 2` atau `16,67% < 25%`).
- **Narasi Singkat:**
  > *"Pada pemindaian dataset pertama, kita menghitung frekuensi kemunculan tiap produk. Karena Minimum Support adalah 25% dari 12 transaksi—yaitu minimal 3 transaksi—terdapat 5 produk yang lolos: Kopi Susu (9), Croissant (8), Donat (7), Americano (4), dan Teh (3). Sementara **Roti Cokelat** hanya muncul 2 kali (16,67%), sehingga tidak lolos Minimum Support dan langsung dipangkas karena kombinasi apa pun yang memuat Roti Cokelat tidak mungkin mencapai frekuensi 3."*

---

### Tahap 4 – Menunjukkan Pengurutan Transaksi Berdasarkan Frekuensi Global
- **File yang Dibuka:** `results/sorted_transactions.csv`
- **Hal yang Ditunjukkan di Layar:** Perbandingan kolom `Sebelum_Pengurutan`, `Item_Dieliminasi`, dan `Sesudah_Pengurutan` (misalnya `T003` dan `T008`).
- **Narasi Singkat:**
  > *"Sebelum membangun FP-Tree, setiap transaksi dibersihkan dari `Roti Cokelat` lalu diurutkan berdasarkan frekuensi global tertinggi ke terendah: `Kopi Susu > Croissant > Donat > Americano > Teh`. Sebagai contoh, pada `T008`, urutan awal `Americano; Kopi Susu; Croissant` diurutkan menjadi `Kopi Susu; Croissant; Americano`. Pengurutan ini sangat krusial agar transaksi-transaksi berbagi jalur awalan atau shared prefix yang sama di dekat akar pohon, sehingga FP-Tree menjadi padat dan efisien."*

---

### Tahap 5 – Menjelaskan Konstruksi dan Struktur Akhir FP-Tree
- **File yang Dibuka:** `results/fp_tree.png` (didampingi `documentation/manual_calculation.md` Bagian 5 atau `results/fp_tree_structure.json`)
- **Hal yang Ditunjukkan di Layar:** Simpul akar `NULL`, 3 cabang utama (`Kopi Susu: 9`, `Croissant: 1`, `Donat: 2`), penambahan counter saat prefix sama, serta kotak **HEADER TABLE** di kiri beserta garis putus-putus **Node-Link**.
- **Narasi Singkat:**
  > *"Pemindaian dataset kedua memasukkan ke-12 transaksi terurut ke dalam FP-Tree dimulai dari `NULL`. Sembilan transaksi yang diawali Kopi Susu semuanya menyatu di node `N1 (Kopi Susu : 9)`, dan tujuh di antaranya berlanjut menyatu di `N2 (Croissant : 7)`. Sedangkan transaksi yang tidak membeli Kopi Susu membentuk cabang `N5 (Croissant : 1)` dan `N7 (Donat : 2)`. Perhatikan jumlah counter ketiga anak langsung dari `NULL` adalah `9 + 1 + 2 = 12`, artinya ke-12 transaksi terkompresi utuh. Garis putus-putus menunjukkan **Node-Link** dari Header Table yang menghubungkan item yang sama di cabang berbeda, seperti Donat pada `N3(4) -> N7(2) -> N11(1)` dengan total 7."*

---

### Tahap 6 – Menjelaskan Ekstraksi Conditional Pattern Base
- **File yang Dibuka:** `results/conditional_pattern_base.csv`
- **Hal yang Ditunjukkan di Layar:** Penelusuran *bottom-up* dari item berfrekuensi terkecil (`Teh`) hingga terbesar (`Kopi Susu`) beserta jalur prefix dan frekuensinya.
- **Narasi Singkat:**
  > *"Selanjutnya, proses penambangan FP-Tree dilakukan dari bawah Header Table ke atas tanpa membaca ulang file CSV. Untuk suffix **Teh**, kita telusuri dua node Teh melalui Node-Link: node pertama memberi jalur prefix `Donat` sebanyak 2, dan node kedua memberi jalur `Kopi Susu -> Croissant -> Donat` sebanyak 1. Proses yang sama dilakukan untuk `Americano`, `Donat`, dan `Croissant`."*

---

### Tahap 7 – Menjelaskan Pembentukan Conditional FP-Tree
- **File yang Dibuka:** `visualizations/conditional_fp_tree.png` (dan folder `results/conditional_trees/conditional_fp_trees_summary.csv`)
- **Hal yang Ditunjukkan di Layar:** Keempat panel Conditional FP-Tree (`Teh`, `Americano`, `Donat`, `Croissant`). Soroti penyaringan pada `Teh` dan percabangan pada `Americano`.
- **Narasi Singkat:**
  > *"Dari Conditional Pattern Base, kita bangun **Conditional FP-Tree** dengan menjumlahkan frekuensi item di prefix dan menyaring lagi dengan Minimum Support Count = 3. Ada dua kasus sangat menarik di sini: Pertama, pada suffix **Teh**, `Kopi Susu (1)` dan `Croissant (1)` gugur karena kurang dari 3, menyisakan `Donat: 3` yang melahirkan `{Donat, Teh}: 3`. Kedua, pada suffix **Americano**, baik `Kopi Susu (3)` maupun `Croissant (3)` sama-sama lolos, tetapi pohon bersyaratnya bercabang sehingga pasangan 2-item `{Kopi Susu, Americano}: 3` dan `{Croissant, Americano}: 3` lolos, sedangkan kombinasi 3-item `{Kopi Susu, Croissant, Americano}` hanya berfrekuensi 2 sehingga tidak lolos. Adapun dari pohon bersyarat **Donat**, lahir 3-itemset `{Kopi Susu, Croissant, Donat}` dengan frekuensi 4."*

---

### Tahap 8 – Menunjukkan Hasil Mining Frequent Itemset
- **File yang Dibuka:** `results/frequent_itemsets.csv` dan `visualizations/frequent_itemsets.png`
- **Hal yang Ditunjukkan di Layar:** Pengelompokan 12 Frequent Itemset menjadi 5 buah *1-itemset*, 6 buah *2-itemset*, dan 1 buah *3-itemset*.
- **Narasi Singkat:**
  > *"Secara keseluruhan, algoritma menemukan **12 Frequent Itemset** yang memenuhi Minimum Support >= 25%: terdiri atas 5 buah 1-itemset, 6 buah 2-itemset dengan pasangan terpopuler `{Kopi Susu, Croissant}` sebesar 58,33% (7 dari 12 transaksi), serta 1 buah 3-itemset yaitu `{Kopi Susu, Croissant, Donat}` sebesar 33,33% (4 dari 12 transaksi)."*

---

### Tahap 9 – Menjelaskan Association Rules, Interpretasi Lift, dan Rekomendasi Bisnis
- **File yang Dibuka:** `results/association_rules.csv` dan `visualizations/association_rules.png`
- **Hal yang Ditunjukkan di Layar:** 18 kandidat aturan (8 `Lolos` Confidence >= 60%, 10 `Tidak Lolos`), perbandingan bar hijau (`Lift > 1`), oranye (`Lift = 1`), dan merah (`Lift < 1`) pada panel kanan grafik.
- **Narasi Singkat:**
  > *"Dari Frequent Itemset berukuran minimal 2 item tersebut dibentuk 18 kandidat Association Rules, dan 8 aturan lolos Minimum Confidence 60%. Di sini terlihat mengapa kita wajib memakai **Lift**, bukan hanya Confidence: Aturan `{Teh} -> {Donat}` memiliki Confidence 100% dengan Lift tertinggi **1,7143** (asosiasi positif kuat), dan `{Croissant, Donat} -> {Kopi Susu}` memiliki Confidence 100% dengan Lift **1,3333**. Sebaliknya, perhatikan `{Donat} -> {Kopi Susu}`: meskipun Confidence-nya tinggi yaitu **71,43%** (lolos 60%), nilai Lift-nya **0,9524 (< 1)** atau asosiasi negatif, karena Kopi Susu secara umum memang sudah dibeli di 75% transaksi. Jadi rekomendasi bundling CoffeeMatch difokuskan pada 6 aturan yang lolos Confidence sekaligus memiliki Lift > 1, seperti paket `Kopi Susu + Croissant`, upselling `Teh -> Donat`, dan paket trio `Kopi Susu + Croissant + Donat`."*

---

### Tahap 10 – Menjalankan Program Python Secara Langsung
- **File yang Dibuka:** `src/fp_tree.py` (sekilas memperlihatkan class `FPNode` & `FPTree`), `main.py`, lalu jalankan di Terminal:
  ```bash
  python3 main.py
  ```
  *(Opsional: tunjukkan juga `notebooks/coffeematch_fpgrowth.ipynb` jika dosen ingin melihat tampilan interaktif per sel).*
- **Hal yang Ditunjukkan di Layar:** Kode implementasi manual struktur pohon + eksekusi langsung `python3 main.py` dari Tahap 1 hingga Tahap 9 di terminal tanpa error.
- **Narasi Singkat:**
  > *"Untuk implementasi Python, saya membuat dua versi sekaligus: implementasi struktur data `FPNode`, `HeaderTable`, dan *mining* rekursif secara manual di `src/fp_tree.py`, serta implementasi menggunakan library `mlxtend` di `src/fpgrowth_analysis.py` dan `src/association_rules.py`. Mari kita jalankan `python3 main.py` secara langsung—seluruh tahapan dari preprocessing, jejak pembentukan FP-Tree per transaksi, hingga pembuatan tabel dan visualisasi tereksekusi otomatis."*

---

### Tahap 11 – Menunjukkan Perhitungan Manual dan Validasi 100%
- **File yang Dibuka:** `documentation/manual_calculation.md` dan `documentation/validation_report.md`
- **Hal yang Ditunjukkan di Layar:** Rincian hitungan pecahan manual dan tabel perbandingan 1-lawan-1 antara hasil manual vs Python `FP-Tree` vs `mlxtend` yang seluruhnya bernilai selisih `0.0000` (`VALID 100%`).
- **Narasi Singkat:**
  > *"Terakhir, sebagai bukti ketepatan perhitungan, di `documentation/manual_calculation.md` saya menjabarkan hitungan manual lengkap dengan pecahan asli, dan di `documentation/validation_report.md` seluruh frekuensi item, counter node FP-Tree, ke-12 Frequent Itemset, serta ke-18 Association Rules beserta Support, Confidence, dan Lift telah divalidasi silang dengan library `mlxtend` dan terbukti **100% konsisten tanpa selisih**. Sekian demonstrasi saya, terima kasih Bapak/Ibu, saya siap menerima pertanyaan."*
