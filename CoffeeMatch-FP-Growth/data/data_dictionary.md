# Data Dictionary – Dataset Transaksi CoffeeMatch

## 1. Gambaran Umum Dataset

- **Nama File:** `data/transactions.csv`
- **Nama Bisnis:** CoffeeMatch *(Coffee Shop Fiktif)*
- **Sifat Data:** Data simulasi fiktif untuk keperluan pembelajaran dan demonstrasi algoritma **FP-Growth** pada mata kuliah **Pengantar Sains Data (PSD)**. Data ini tidak berasal dari perusahaan nyata.
- **Jumlah Transaksi:** 12 transaksi (`T001` – `T012`)
- **Jumlah Jenis Produk:** 6 produk (`P1` – `P6`), terdiri atas 3 minuman dan 3 makanan ringan (*pastry/bakery*).
- **Format Penyimpanan:** CSV (*Comma-Separated Values*), dengan pemisah kolom berupa tanda koma (`,`) dan pemisah antarproduk dalam satu transaksi berupa tanda titik koma (`;`).

---

## 2. Struktur Kolom Dataset (`data/transactions.csv`)

| Nama Kolom | Tipe Data | Contoh Nilai | Deskripsi |
|---|---|---|---|
| `Transaction_ID` | String (Kategorikal / ID Unik) | `T001`, `T002`, ..., `T012` | Kode identifikasi unik untuk setiap struk atau transaksi pembelian pelanggan di CoffeeMatch. Setiap baris merepresentasikan satu keranjang belanja (*market basket*). |
| `Items` | String (Daftar Item Dipisahkan `;`) | `Kopi Susu; Croissant; Donat` | Daftar nama produk yang dibeli bersamaan dalam satu transaksi. Urutan pencatatan pada data mentah mengikuti urutan input kasir sebelum diurutkan berdasarkan frekuensi global. |

---

## 3. Katalog dan Kode Produk CoffeeMatch

| Kode Produk | Nama Produk | Kategori | Deskripsi Produk Simulasi | Frekuensi pada Dataset | Support (%) |
|---|---|---|---|:---:|:---:|
| `P1` | **Kopi Susu** | Minuman | Es kopi susu gula aren khas (*signature drink*) CoffeeMatch. | 9 | 75,00% |
| `P2` | **Americano** | Minuman | Kopi hitam *espresso* dengan tambahan air tanpa gula/susu. | 4 | 33,33% |
| `P3` | **Teh** | Minuman | Minuman teh seduh segar (pilihan non-kopi). | 3 | 25,00% |
| `P4` | **Croissant** | Makanan Ringan | *Pastry* berlapis mentega yang gurih dan renyah. | 8 | 66,67% |
| `P5` | **Donat** | Makanan Ringan | Donat lembut manis sebagai pendamping minuman. | 7 | 58,33% |
| `P6` | **Roti Cokelat** | Makanan Ringan | Roti manis isi cokelat lumer. | 2 | 16,67% |

---

## 4. Karakteristik Perancangan Dataset

Dataset ini dirancang secara sistematis untuk mendukung pembelajaran algoritma **FP-Growth** baik secara manual maupun komputasional:

1. **Frekuensi Produk Berbeda Secara Tegas (*Strictly Distinct Frequencies*):**
   Keenam produk memiliki frekuensi global yang seluruhnya berbeda (`9, 8, 7, 4, 3, 2`). Hal ini menghilangkan ambiguitas urutan (*tie-breaking*) ketika mengurutkan item dalam setiap transaksi sebelum membangun *FP-Tree*.
2. **Demonstrasi Penyaringan (*Filtering*) Minimum Support:**
   Dengan `Minimum Support = 25%` (`Minimum Support Count = 3` dari 12 transaksi), terdapat **5 produk yang lolos** (`Kopi Susu`, `Croissant`, `Donat`, `Americano`, `Teh`) dan **1 produk yang tidak lolos** (`Roti Cokelat` dengan frekuensi 2 atau 16,67%).
3. **Percabangan FP-Tree dan *Node-Link* yang Representatif:**
   Setelah pengurutan transaksi, *FP-Tree* membentuk 3 cabang utama dari *root* (`NULL`) serta menghubungkan *node* item yang sama lintas cabang melalui *Header Table* (*Node-Link*).
4. **Variasi *Conditional Pattern Base* dan *Conditional FP-Tree*:**
   Mencakup kasus penyaringan item tidak *frequent* pada *Conditional Pattern Base* (pada suffix `Teh`), *Conditional FP-Tree* bercabang (pada suffix `Americano`), serta *Conditional FP-Tree* jalur tunggal yang menghasilkan *3-itemset* (pada suffix `Donat`).
5. **Keragaman Interpretasi *Association Rules* (`Support`, `Confidence`, `Lift`):**
   Menghasilkan aturan yang lolos maupun tidak lolos `Minimum Confidence = 60%`, serta memperlihatkan tiga kondisi *Lift* sekaligus (`Lift > 1` asosiasi positif, `Lift = 1` independen, dan `Lift < 1` asosiasi negatif meskipun memiliki *Confidence* di atas 60%).
