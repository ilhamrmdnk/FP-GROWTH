# Studi Kasus CoffeeMatch: Analisis Pola Pembelian Pelanggan Menggunakan Algoritma FP-Growth

> **Catatan Akademik:** Seluruh entitas bisnis (**CoffeeMatch**), katalog produk, dan rekaman transaksi dalam studi kasus ini merupakan **data simulasi fiktif** yang dirancang khusus untuk keperluan pembelajaran dan demonstrasi mata kuliah **Pengantar Sains Data (PSD)** pada topik *Association Rule Mining* (Implementasi Algoritma *FP-Growth*).

---

## 1. Identitas CoffeeMatch

- **Nama Bisnis:** CoffeeMatch *(Fiktif)*
- **Jenis Usaha:** Kedai Kopi & *Bakery* Ringan (*Coffee Shop*)
- **Model Layanan:** Pemesanan langsung di kasir (*dine-in* dan *take-away*) dengan sistem pencatatan struk digital (*Point of Sale* / POS).
- **Lini Produk Utama:** Minuman berbasis kopi (*Kopi Susu*, *Americano*), minuman non-kopi (*Teh*), serta makanan ringan pendamping (*Croissant*, *Donat*, *Roti Cokelat*).

---

## 2. Latar Belakang

Dalam operasional ritel makanan dan minuman, setiap struk transaksi pelanggan sesungguhnya menyimpan informasi berharga mengenai preferensi kombinasi produk (*market basket*). Selama beroperasi, **CoffeeMatch** telah mencatat transaksi harian pelanggan secara rutin, tetapi data tersebut baru dimanfaatkan sebatas rekapitulasi jumlah penjualan per item secara terpisah.

Pemilik bisnis belum mengetahui produk mana yang secara konsisten dibeli bersamaan dalam satu keranjang transaksi. Padahal, literatur *data mining*—sebagaimana ditunjukkan oleh Nurasiah (2021) mengenai penerapan algoritma **FP-Growth** dalam pengenalan pola penjualan—membuktikan bahwa ekstraksi pola kemunculan bersama (*co-occurrence patterns*) dapat menjadi landasan objektif bagi penyusunan paket produk, tata letak menu, dan strategi promosi silang (*cross-selling*).

---

## 3. Permasalahan

Berdasarkan kondisi tersebut, permasalahan bisnis dan analitik yang dihadapi CoffeeMatch meliputi:
1. **Belum diketahuinya kombinasi produk (*itemset*) yang sering dibeli bersamaan** oleh pelanggan dalam satu transaksi.
2. **Belum terukurnya kekuatan serta arah hubungan pembelian antarproduk**, apakah dua produk benar-benar saling mendorong pembelian atau sekadar sama-sama populer secara terpisah.
3. **Belum tersedianya strategi paket hemat (*product bundling*)** yang didasarkan pada bukti pola transaksi aktual.
4. **Belum dimanfaatkannya histori transaksi pada kasir** sebagai dasar rekomendasi penawaran tambahan (*upselling* / *cross-selling*).

---

## 4. Tujuan

Studi kasus ini bertujuan untuk:
1. Menemukan pola pembelian pelanggan CoffeeMatch menggunakan pendekatan **Association Analysis** dengan algoritma **Frequent Pattern Growth (FP-Growth)**.
2. Mengidentifikasi seluruh **Frequent Itemset** (1-itemset, 2-itemset, hingga 3-itemset) yang melampaui ambang batas *Minimum Support*.
3. Membentuk **Association Rules** dan menghitung metrik evaluasi **Support**, **Confidence**, serta **Lift** secara akurat (baik manual maupun menggunakan Python).
4. Merumuskan **rekomendasi strategi bisnis** yang aplikatif bagi CoffeeMatch berdasarkan aturan asosiasi yang valid dan bernilai *Lift* positif.

---

## 5. Dataset dan Atribut

Dataset simulasi disimpan pada file `data/transactions.csv` dengan rincian kamus data pada `data/data_dictionary.md`. Dataset terdiri atas **12 transaksi (`T001` – `T012`)** dan **6 jenis produk (`P1` – `P6`)**.

### Katalog Produk
| Kode | Nama Produk | Kategori |
|:---:|---|---|
| `P1` | Kopi Susu | Minuman |
| `P2` | Americano | Minuman |
| `P3` | Teh | Minuman |
| `P4` | Croissant | Makanan Ringan |
| `P5` | Donat | Makanan Ringan |
| `P6` | Roti Cokelat | Makanan Ringan |

### Isi Lengkap Dataset Transaksi (`data/transactions.csv`)
| Transaction_ID | Items |
|:---:|---|
| `T001` | Kopi Susu; Croissant; Donat |
| `T002` | Croissant; Kopi Susu; Americano |
| `T003` | Donat; Kopi Susu; Croissant; Roti Cokelat |
| `T004` | Americano; Croissant |
| `T005` | Kopi Susu; Croissant |
| `T006` | Teh; Donat |
| `T007` | Croissant; Kopi Susu; Donat |
| `T008` | Americano; Kopi Susu; Croissant |
| `T009` | Teh; Donat; Roti Cokelat |
| `T010` | Kopi Susu; Croissant; Donat; Teh |
| `T011` | Americano; Kopi Susu |
| `T012` | Donat; Kopi Susu |

---

## 6. Parameter Analisis

Seluruh parameter disimpan secara terpusat di `config/config.json` sehingga mudah diubah tanpa memodifikasi kode program:

| Parameter | Nilai Awal | Arti dan Pengaruh terhadap Analisis |
|---|:---:|---|
| **Jumlah Transaksi ($N$)** | `12` | Ukuran populasi keranjang belanja yang dianalisis; menjadi penyebut dalam perhitungan *Support*. |
| **Minimum Support** | `25%` (`0.25`) | Proporsi kemunculan minimum suatu *itemset* agar dianggap *frequent*. Jika dinaikkan, hanya kombinasi sangat populer yang lolos; jika diturunkan, pola yang lebih jarang ikut terjaring namun ukuran *FP-Tree* membesar. |
| **Minimum Support Count** | `3` | Jumlah transaksi absolut minimum ($\lceil 0{,}25 \times 12 \rceil = 3$). Item atau kombinasi dengan frekuensi $< 3$ dipangkas (*pruned*). |
| **Minimum Confidence** | `60%` (`0.60`) | Tingkat kepastian minimum aturan $A \rightarrow B$ ($\ge 60\%$ pembeli $A$ juga membeli $B$). Menyaring aturan asosiasi yang terlalu lemah daya prediksinya. |

---

## 7. Data Preprocessing

Tahap prapemrosesan diimplementasikan pada `src/preprocessing.py` dan menghasilkan file `results/preprocessed_transactions.csv`:
1. **Pembacaan & Validasi Skema:** Memastikan kolom `Transaction_ID` dan `Items` tersedia.
2. **Pemeriksaan Data Kosong (*Missing Values*):** Ditemukan `0` baris kosong pada `Transaction_ID` maupun `Items`.
3. **Pemeriksaan Duplikasi:**
   - **Duplikasi `Transaction_ID`:** `0` duplikasi struk. *(Catatan metodologis: dua transaksi berbeda seperti `T001` dan `T007` yang membeli himpunan produk serupa **bukan** duplikasi error, melainkan pengulangan pola belanja pelanggan yang justru diukur oleh Market Basket Analysis).*
   - **Duplikasi item dalam satu transaksi:** `0` duplikasi (jika satu struk mencatat item yang sama dua kali, sistem menormalisasinya menjadi himpunan unik karena FP-Growth berbasis keberadaan item per transaksi).
4. **Pemisahan & Normalisasi Nama Produk:** Memecah string berdasarkan tanda titik koma (`;`), memangkas spasi berlebih, dan menyeragamkan format huruf (*Title Case*).
5. **Transformasi Matriks Biner / One-Hot Encoding:** Mengubah setiap transaksi menjadi vektor biner `1/0` (`True/False`) berukuran $12 \times 6$ agar siap diproses baik oleh algoritma manual maupun `mlxtend`.

---

## 8. Perhitungan Frekuensi dan Nilai Support Produk

Hasil pemindaian database pertama (`results/item_frequencies.csv` dan `visualizations/item_frequencies.png`):

| Item | Frekuensi | Support | Persentase Support | Status ($\ge 3$ Transaksi) |
|---|---:|---:|---:|---|
| **Kopi Susu** | 9 | `0.7500` | 75,00% | **Lolos** |
| **Croissant** | 8 | `0.6667` | 66,67% | **Lolos** |
| **Donat** | 7 | `0.5833` | 58,33% | **Lolos** |
| **Americano** | 4 | `0.3333` | 33,33% | **Lolos** |
| **Teh** | 3 | `0.2500` | 25,00% | **Lolos** |
| **Roti Cokelat** | 2 | `0.1667` | 16,67% | **Tidak Lolos** |

- **Produk Lolos (5 item):** `Kopi Susu`, `Croissant`, `Donat`, `Americano`, dan `Teh`.
- **Produk Tidak Lolos (1 item):** `Roti Cokelat` (muncul 2 kali $< 3$), sehingga dieliminasi sebelum pembangunan *FP-Tree*.

---

## 9. Pengurutan Transaksi

Urutan prioritas global (*L-Order*) dari frekuensi tertinggi ke terendah adalah:
**`Kopi Susu (9) > Croissant (8) > Donat (7) > Americano (4) > Teh (3)`**.

Hasil pengurutan setiap transaksi (`results/sorted_transactions.csv`):

| Transaction_ID | Sebelum Pengurutan | Item Dieliminasi | Sesudah Pengurutan |
|:---:|---|---|---|
| `T001` | Kopi Susu; Croissant; Donat | - | **Kopi Susu; Croissant; Donat** |
| `T002` | Croissant; Kopi Susu; Americano | - | **Kopi Susu; Croissant; Americano** |
| `T003` | Donat; Kopi Susu; Croissant; Roti Cokelat | Roti Cokelat | **Kopi Susu; Croissant; Donat** |
| `T004` | Americano; Croissant | - | **Croissant; Americano** |
| `T005` | Kopi Susu; Croissant | - | **Kopi Susu; Croissant** |
| `T006` | Teh; Donat | - | **Donat; Teh** |
| `T007` | Croissant; Kopi Susu; Donat | - | **Kopi Susu; Croissant; Donat** |
| `T008` | Americano; Kopi Susu; Croissant | - | **Kopi Susu; Croissant; Americano** |
| `T009` | Teh; Donat; Roti Cokelat | Roti Cokelat | **Donat; Teh** |
| `T010` | Kopi Susu; Croissant; Donat; Teh | - | **Kopi Susu; Croissant; Donat; Teh** |
| `T011` | Americano; Kopi Susu | - | **Kopi Susu; Americano** |
| `T012` | Donat; Kopi Susu | - | **Kopi Susu; Donat** |

**Alasan Teknis Pengurutan:** *FP-Tree* memampatkan transaksi dengan cara menggabungkan awalan (*prefix*) yang identik. Jika item berfrekuensi paling tinggi diletakkan paling awal, peluang beberapa transaksi berbagi simpul yang sama di dekat akar (`NULL`) menjadi maksimal, menghasilkan pohon yang ringkas dan menghindari duplikasi cabang yang tidak perlu.

---

## 10. Pembentukan FP-Tree

Pemindaian database kedua memasukkan ke-12 transaksi terurut ke dalam **FP-Tree** (`src/fp_tree.py`). Struktur lengkap tersimpan di `results/fp_tree.png`, `results/fp_tree.mmd`, dan `results/fp_tree_structure.json`:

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

- **Penggabungan Prefix Utama:** Sembilan transaksi yang memuat `Kopi Susu` seluruhnya menyatu pada simpul `N1 (Kopi Susu : 9)`, dan tujuh di antaranya yang juga memuat `Croissant` menyatu pada `N2 (Croissant : 7)`.
- **Percabangan Kedua & Ketiga dari Root:** Transaksi tanpa `Kopi Susu` membentuk dua cabang tambahan dari `NULL`, yaitu `N5 (Croissant : 1)` (dari `T004`) dan `N7 (Donat : 2)` (dari `T006` dan `T009`).
- **Header Table & Node-Link:** Menghubungkan kemunculan item yang sama lintas cabang, misalnya `Donat` dihubungkan melalui `N3(4) -> N7(2) -> N11(1)` (total $= 7$).

---

## 11. Conditional Pattern Base

Penelusuran *FP-Tree* dilakukan secara *bottom-up* (dari `Teh` ke `Kopi Susu`) mengikuti rantai *Node-Link* untuk mengumpulkan jalur pendahulu (*prefix path*) beserta frekuensinya (`results/conditional_pattern_base.csv`):

| Suffix Item | Prefix Path | Frequency |
|---|---|---:|
| **Teh** | `Donat` | 2 |
| **Teh** | `Kopi Susu -> Croissant -> Donat` | 1 |
| **Americano** | `Kopi Susu -> Croissant` | 2 |
| **Americano** | `Croissant` | 1 |
| **Americano** | `Kopi Susu` | 1 |
| **Donat** | `Kopi Susu -> Croissant` | 4 |
| **Donat** | `Kopi Susu` | 1 |
| **Croissant** | `Kopi Susu` | 7 |
| **Kopi Susu** | `(Kosong / Langsung dari NULL)` | 0 |

---

## 12. Conditional FP-Tree

Dari setiap *Conditional Pattern Base* (CPB), frekuensi tiap item dijumlahkan dan disaring kembali menggunakan `Minimum Support Count = 3` (`results/conditional_trees/` dan `visualizations/conditional_fp_tree.png`):

| Suffix Item | Frekuensi Item pada CPB | Item Lolos ($\ge 3$) | Item Dieliminasi ($< 3$) | Struktur Conditional FP-Tree | Pola Frequent yang Dihasilkan |
|---|---|---|---|---|---|
| **Teh** (3) | `Donat: 3, Kopi Susu: 1, Croissant: 1` | `Donat: 3` | `Kopi Susu: 1, Croissant: 1` | `NULL -> Donat:3` | `{Teh}:3`, `{Donat, Teh}:3` |
| **Americano** (4) | `Kopi Susu: 3, Croissant: 3` | `Kopi Susu: 3, Croissant: 3` | Tidak ada | Cabang 1: `NULL -> Kopi Susu:3 -> Croissant:2`; Cabang 2: `NULL -> Croissant:1` | `{Americano}:4`, `{Kopi Susu, Americano}:3`, `{Croissant, Americano}:3` *(3-itemset hanya bernilai 2 sehingga gugur saat rekursi)* |
| **Donat** (7) | `Kopi Susu: 5, Croissant: 4` | `Kopi Susu: 5, Croissant: 4` | Tidak ada | `NULL -> Kopi Susu:5 -> Croissant:4` | `{Donat}:7`, `{Kopi Susu, Donat}:5`, `{Croissant, Donat}:4`, `{Kopi Susu, Croissant, Donat}:4` |
| **Croissant** (8) | `Kopi Susu: 7` | `Kopi Susu: 7` | Tidak ada | `NULL -> Kopi Susu:7` | `{Croissant}:8`, `{Kopi Susu, Croissant}:7` |
| **Kopi Susu** (9) | Kosong | Tidak ada | Tidak ada | Kosong (`NULL`) | `{Kopi Susu}:9` |

---

## 13. Frequent Itemset

Algoritma menemukan total **12 Frequent Itemset** (`results/frequent_itemsets.csv` dan `visualizations/frequent_itemsets.png`) yang terbagi ke dalam tiga kelompok:

### A. Kelompok 1-Itemset (5 pola)
| Frequent Itemset | Frequency | Support |
|---|---:|---:|
| `Kopi Susu` | 9 | `0.7500` (75,00%) |
| `Croissant` | 8 | `0.6667` (66,67%) |
| `Donat` | 7 | `0.5833` (58,33%) |
| `Americano` | 4 | `0.3333` (33,33%) |
| `Teh` | 3 | `0.2500` (25,00%) |

### B. Kelompok 2-Itemset (6 pola)
| Frequent Itemset | Frequency | Support |
|---|---:|---:|
| `Kopi Susu, Croissant` | 7 | `0.5833` (58,33%) |
| `Kopi Susu, Donat` | 5 | `0.4167` (41,67%) |
| `Croissant, Donat` | 4 | `0.3333` (33,33%) |
| `Kopi Susu, Americano` | 3 | `0.2500` (25,00%) |
| `Croissant, Americano` | 3 | `0.2500` (25,00%) |
| `Donat, Teh` | 3 | `0.2500` (25,00%) |

### C. Kelompok 3-Itemset (1 pola)
| Frequent Itemset | Frequency | Support |
|---|---:|---:|
| `Kopi Susu, Croissant, Donat` | 4 | `0.3333` (33,33%) |

*(Tidak terdapat 4-itemset yang memenuhi Minimum Support karena transaksi 4-item `Kopi Susu, Croissant, Donat, Teh` hanya muncul 1 kali pada `T010`).*

---

## 14. Association Rules

Penting dibedakan bahwa **Frequent Itemset** hanya menyatakan seberapa sering sekumpulan produk muncul bersama (tanpa arah hubungan), sedangkan **Association Rules** membentuk implikasi berarah $A \rightarrow B$ (*jika pelanggan membeli Antecedent $A$, maka pelanggan cenderung membeli Consequent $B$*).

Dari 6 buah *2-itemset* dan 1 buah *3-itemset*, dihasilkan **18 kandidat aturan asosiasi** (`results/association_rules.csv`). Dengan ambang **Minimum Confidence = 60%**, terdapat **8 aturan yang Lolos** dan **10 aturan yang Tidak Lolos**:

| Antecedent | Consequent | Support | Confidence | Lift | Status | Interpretasi Lift |
|---|---|---:|---:|---:|:---:|---|
| `Teh` | `Donat` | `0.2500` | `1.0000` | `1.7143` | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| `Croissant, Donat` | `Kopi Susu` | `0.3333` | `1.0000` | `1.3333` | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| `Kopi Susu, Donat` | `Croissant` | `0.3333` | `0.8000` | `1.2000` | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| `Croissant` | `Kopi Susu` | `0.5833` | `0.8750` | `1.1667` | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| `Kopi Susu` | `Croissant` | `0.5833` | `0.7778` | `1.1667` | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| `Americano` | `Croissant` | `0.2500` | `0.7500` | `1.1250` | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| `Americano` | `Kopi Susu` | `0.2500` | `0.7500` | `1.0000` | **Lolos** | Tidak Terdapat Asosiasi Khusus ($\text{Lift} = 1$) |
| `Donat` | `Kopi Susu` | `0.4167` | `0.7143` | `0.9524` | **Lolos** | Asosiasi Negatif ($\text{Lift} < 1$) |
| `Donat` | `Croissant` | `0.3333` | `0.5714` | `0.8571` | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| `Donat` | `Kopi Susu, Croissant` | `0.3333` | `0.5714` | `0.9796` | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| `Kopi Susu, Croissant` | `Donat` | `0.3333` | `0.5714` | `0.9796` | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| `Kopi Susu` | `Donat` | `0.4167` | `0.5556` | `0.9524` | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| `Croissant` | `Donat` | `0.3333` | `0.5000` | `0.8571` | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| `Croissant` | `Kopi Susu, Donat` | `0.3333` | `0.5000` | `1.2000` | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| `Kopi Susu` | `Croissant, Donat` | `0.3333` | `0.4444` | `1.3333` | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| `Donat` | `Teh` | `0.2500` | `0.4286` | `1.7143` | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| `Croissant` | `Americano` | `0.2500` | `0.3750` | `1.1250` | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| `Kopi Susu` | `Americano` | `0.2500` | `0.3333` | `1.0000` | Tidak Lolos | Tidak Terdapat Asosiasi Khusus ($\text{Lift} = 1$) |

---

## 15. Perhitungan Support, Confidence, dan Lift

Ketiga metrik dihitung menggunakan definisi baku:
1. **Support($A \rightarrow B$):** $\dfrac{\text{Count}(A \cup B)}{N}$ — mengukur proporsi transaksi keseluruhan yang memuat $A$ dan $B$ sekaligus.
2. **Confidence($A \rightarrow B$):** $\dfrac{\text{Support}(A \cup B)}{\text{Support}(A)}$ — mengukur probabilitas bersyarat $P(B \mid A)$.
3. **Lift($A \rightarrow B$):** $\dfrac{\text{Confidence}(A \rightarrow B)}{\text{Support}(B)} = \dfrac{P(A \cap B)}{P(A) \cdot P(B)}$ — mengukur rasio kenaikan peluang pembelian $B$ ketika $A$ dibeli dibandingkan peluang pembelian $B$ secara acak tanpa informasi $A$.

Sebagai contoh verifikasi pada aturan **`{Croissant} -> {Kopi Susu}`**:
- $\text{Support} = \dfrac{7}{12} = 0{,}5833$ ($58{,}33\%$)
- $\text{Confidence} = \dfrac{7/12}{8/12} = \dfrac{7}{8} = 0{,}8750$ ($87{,}50\%$)
- $\text{Lift} = \dfrac{0{,}8750}{9/12} = \dfrac{7/8}{3/4} = \dfrac{7}{6} = 1{,}1667 > 1$ (**Asosiasi Positif**)

*(Rincian perhitungan manual seluruh 18 aturan tersedia lengkap di `documentation/manual_calculation.md`).*

---

## 16. Interpretasi Hasil

Analisis terhadap 8 aturan yang lolos *Minimum Confidence* ($60\%$) mengungkapkan empat temuan analitik utama:

1. **Asosiasi Positif Terkuat pada Segmen Non-Kopi (`{Teh} -> {Donat}`, $\text{Lift} = 1{,}7143$, $\text{Confidence} = 100\%$):**  
   Setiap pelanggan yang membeli `Teh` selalu membeli `Donat`. Peluang pelanggan membeli `Donat` melonjak **1,71 kali lipat** ketika mereka memesan `Teh`. Namun arah sebaliknya (`{Donat} -> {Teh}`) hanya memiliki *Confidence* $42{,}86\%$ karena `Donat` juga sering dipasangkan dengan kopi.
2. **Pasangan Tulang Punggung Penjualan (`{Croissant} <-> {Kopi Susu}`, $\text{Support} = 58{,}33\%$, $\text{Lift} = 1{,}1667$):**  
   Kedua arah aturan sama-sama lolos *Confidence* tinggi ($87{,}50\%$ dan $77{,}78\%$) dengan *Support* terbesar di seluruh kedai (7 dari 12 transaksi). Ini merupakan pasangan produk inti (*core pairing*) CoffeeMatch.
3. **Sinergi Paket Tiga Produk (`{Croissant, Donat} -> {Kopi Susu}` dengan $\text{Lift} = 1{,}3333$ dan `{Kopi Susu, Donat} -> {Croissant}` dengan $\text{Lift} = 1{,}2000$):**  
   Pelanggan yang membeli dua makanan ringan (`Croissant + Donat`) dipastikan ($100\%$) membutuhkan minuman pendamping `Kopi Susu`, dan pelanggan yang membeli `Kopi Susu + Donat` berpeluang $80\%$ menambah `Croissant`.
4. **Pelajaran Kritis: Confidence Tinggi Tidak Selalu Berarti Asosiasi Positif!**
   - Pada **`{Americano} -> {Kopi Susu}`** ($\text{Confidence} = 75{,}00\%$), nilai **$\text{Lift} = 1{,}0000$**. Artinya pembelian `Americano` (biasanya pesanan kolektif dua orang di kantor/meja) sama sekali tidak mengubah peluang dasar pembelian `Kopi Susu` yang memang sudah $75{,}00\%$.
   - Pada **`{Donat} -> {Kopi Susu}`** ($\text{Confidence} = 71{,}43\%$), meskipun lolos batas $60\%$, nilai **$\text{Lift} = 0{,}9524 < 1$** (asosiasi negatif). Hal ini terjadi karena sebagian pembeli `Donat` beralih meminum `Teh`, sehingga proporsi pembeli `Kopi Susu` di kalangan pembeli `Donat` ($71{,}43\%$) justru sedikit lebih rendah daripada proporsi pembeli `Kopi Susu` di seluruh populasi transaksi ($75{,}00\%$).

---

## 17. Rekomendasi Bisnis untuk CoffeeMatch

Hanya aturan yang **Lolos Minimum Confidence ($\ge 60\%$)** **DAN** memiliki **Asosiasi Positif ($\text{Lift} > 1$)** yang dijadikan dasar aksi bisnis:

1. **Peluncuran Paket Bundling *"Morning Signature"* (`Kopi Susu + Croissant`):**  
   Didukung $\text{Support} = 58{,}33\%$ dan $\text{Lift} = 1{,}1667$. Tempatkan foto paket ini di urutan pertama papan menu untuk mempercepat keputusan beli pelanggan baru dan menjaga volume transaksi harian.
2. **Strategi *Tea-Time Add-On* di Kasir (`Teh -> Donat`):**  
   Didukung $\text{Confidence} = 100\%$ dan $\text{Lift} = 1{,}7143$. Terapkan skrip *cross-selling* wajib bagi kasir/layar POS: setiap kali pelanggan memesan `Teh`, tawarkan tebus murah `Donat`.
3. **Paket Trio *"Sharing / Sweet & Savory"* (`Kopi Susu + Croissant + Donat`):**  
   Didukung *3-itemset* ($\text{Support} = 33{,}33\%$) serta aturan $\text{Lift} = 1{,}3333$ dan $1{,}2000$. Efektif untuk meningkatkan nilai rata-rata struk belanja (*Average Order Value* / AOV) dari transaksi 2 item menjadi 3 item.
4. **Promo Pendamping Kopi Hitam (`Americano -> Croissant`):**  
   Didukung $\text{Confidence} = 75{,}00\%$ dan $\text{Lift} = 1{,}1250$. Buat opsi paket sarapan pagi khusus peminum kopi hitam tanpa gula dengan *pastry* gurih `Croissant`.
5. **Hindari Pemborosan Diskon pada Pasangan Bernilai $\text{Lift} \le 1$ & Evaluasi Produk Berfrekuensi Rendah:**  
   Jangan memberikan potongan harga *bundling* untuk `Americano + Kopi Susu` ($\text{Lift} = 1{,}00$) maupun promosi pendorong dari `Donat` ke `Kopi Susu` ($\text{Lift} = 0{,}9524$), karena `Kopi Susu` sudah laku keras secara organik. Sementara itu, `Roti Cokelat` ($\text{Support} = 16{,}67\%$, tidak lolos *Minimum Support*) perlu dievaluasi penempatan etalasenya atau diuji coba dalam promo pengenalan produk.

---

## 18. Kesimpulan

1. Algoritma **FP-Growth** berhasil mengekstraksi pola pembelian pelanggan CoffeeMatch secara efisien hanya melalui **dua kali pemindaian dataset** tanpa pembentukan kandidat berulang (*candidate generation*) seperti pada Apriori.
2. Dari 6 produk dalam 12 transaksi dengan `Minimum Support = 25%` (3 transaksi), diperoleh **5 produk frequent**, sebuah **FP-Tree** dengan 12 simpul (termasuk `NULL`) dan 3 cabang utama, serta **12 Frequent Itemset** (5 buah *1-itemset*, 6 buah *2-itemset*, dan 1 buah *3-itemset*).
3. Dari 18 kandidat aturan asosiasi pada `Minimum Confidence = 60%`, diperoleh **8 aturan yang lolos**, di mana **6 aturan memiliki $\text{Lift} > 1$** (asosiasi positif yang layak dijadikan strategi *bundling* dan rekomendasi), **1 aturan memiliki $\text{Lift} = 1$**, dan **1 aturan memiliki $\text{Lift} < 1$**.
4. Validasi silang membuktikan bahwa seluruh hasil perhitungan manual, struktur *FP-Tree* edukasi (`src/fp_tree.py`), dan pustaka `mlxtend` **100% identik dan konsisten**.

---

## 19. Keterbatasan Analisis

1. **Ukuran Sampel Simulasi Kecil ($N = 12$):** Dataset sengaja dirancang berukuran ringkas agar seluruh tahapan *FP-Tree*, *Conditional Pattern Base*, dan *Conditional FP-Tree* dapat ditelusuri secara manual di kelas. Pada implementasi bisnis nyata, analisis sebaiknya dijalankan pada ribuan struk transaksi agar estimasi probabilitas lebih stabil secara statistik.
2. **Belum Memperhitungkan Kuantitas Item dan Margin Keuntungan:** Algoritma FP-Growth standar hanya mencatat kehadiran biner produk (`ada` / `tidak ada`) dalam satu struk, belum memperhitungkan apakah pelanggan membeli 1 atau 3 buah `Donat` maupun selisih margin laba per produk (*utility-based mining*).
3. **Belum Memisahkan Konteks Waktu (*Temporal Pattern*):** Pola pembelian pagi, siang, dan malam digabung dalam satu populasi transaksi, sehingga perbedaan preferensi jam sarapan vs sore hari belum dianalisis secara terpisah.

---

## Referensi Konseptual

- Han, J., Pei, J., & Yin, Y. (2000). *Mining Frequent Patterns without Candidate Generation*. Proceedings of the 2000 ACM SIGMOD International Conference on Management of Data, 1–12.
- Nurasiah. (2021). *Implementasi Algoritma FP-Growth Pada Pengenalan Pola Penjualan*. TIN: Terapan Informatika Nusantara, Vol. 1 No. 9, hlm. 438–444. *(Digunakan sebagai referensi konseptual penerapan FP-Growth pada pola penjualan; seluruh dataset CoffeeMatch merupakan simulasi fiktif mandiri).*
