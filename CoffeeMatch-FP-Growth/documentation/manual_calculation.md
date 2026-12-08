# Perhitungan Manual Algoritma FP-Growth – Studi Kasus CoffeeMatch

Dokumen ini menyajikan perhitungan manual langkah demi langkah (*step-by-step*) algoritma **FP-Growth** pada dataset simulasi **CoffeeMatch** (12 transaksi, 6 produk). Seluruh angka dihitung secara eksak dan **100% identik** dengan hasil keluaran program Python (`main.py` maupun pustaka `mlxtend`).

---

## 0. Parameter Analisis dan Dataset Awal

### Parameter Konfigurasi (`config/config.json`)
- **Total Transaksi ($N$):** $12$ transaksi
- **Minimum Support ($\text{min\_sup}$):** $25\% = 0{,}25$
- **Minimum Support Count:**
  $$\text{Minimum Support Count} = \lceil 0{,}25 \times 12 \rceil = 3 \text{ transaksi}$$
- **Minimum Confidence ($\text{min\_conf}$):** $60\% = 0{,}60$

### Dataset Transaksi Awal (`data/transactions.csv`)

| Transaction_ID | Items (Urutan Pencatatan Kasir) |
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

## 1. Perhitungan Frekuensi Item (Pemindaian Database ke-1)

Berbeda dengan algoritma Apriori yang memindai database berulang kali pada setiap ukuran $k$-itemset, **FP-Growth hanya melakukan 2 kali pemindaian (*scan*) dataset**. Pada **pemindaian pertama**, kita menghitung berapa transaksi yang memuat masing-masing produk:

1. **Kopi Susu (`P1`)**
   - Muncul pada: `T001, T002, T003, T005, T007, T008, T010, T011, T012`
   - $\text{Count}(\text{Kopi Susu}) = \mathbf{9}$
2. **Croissant (`P4`)**
   - Muncul pada: `T001, T002, T003, T004, T005, T007, T008, T010`
   - $\text{Count}(\text{Croissant}) = \mathbf{8}$
3. **Donat (`P5`)**
   - Muncul pada: `T001, T003, T006, T007, T009, T010, T012`
   - $\text{Count}(\text{Donat}) = \mathbf{7}$
4. **Americano (`P2`)**
   - Muncul pada: `T002, T004, T008, T011`
   - $\text{Count}(\text{Americano}) = \mathbf{4}$
5. **Teh (`P3`)**
   - Muncul pada: `T006, T009, T010`
   - $\text{Count}(\text{Teh}) = \mathbf{3}$
6. **Roti Cokelat (`P6`)**
   - Muncul pada: `T003, T009`
   - $\text{Count}(\text{Roti Cokelat}) = \mathbf{2}$

---

## 2. Perhitungan Nilai Support Masing-Masing Produk

Rumus nilai *Support* sebuah item $X$:

$$\text{Support}(X) = \frac{\text{Count}(X)}{N}$$

Dengan $N = 12$ transaksi:

- $\text{Support}(\text{Kopi Susu}) = \dfrac{9}{12} = \mathbf{0{,}7500} \;(75{,}00\%)$
- $\text{Support}(\text{Croissant}) = \dfrac{8}{12} = \mathbf{0{,}6667} \;(66{,}67\%)$
- $\text{Support}(\text{Donat}) = \dfrac{7}{12} = \mathbf{0{,}5833} \;(58{,}33\%)$
- $\text{Support}(\text{Americano}) = \dfrac{4}{12} = \mathbf{0{,}3333} \;(33{,}33\%)$
- $\text{Support}(\text{Teh}) = \dfrac{3}{12} = \mathbf{0{,}2500} \;(25{,}00\%)$
- $\text{Support}(\text{Roti Cokelat}) = \dfrac{2}{12} = \mathbf{0{,}1667} \;(16{,}67\%)$

---

## 3. Penentuan Frequent Item (Penyaringan Minimum Support)

Suatu produk dinyatakan **Frequent (Lolos)** apabila memenuhi $\text{Frekuensi} \ge 3$ (atau $\text{Support} \ge 0{,}2500$):

| Item | Frekuensi | Pecahan Support | Support (Desimal) | Support (%) | Status ($\ge 3$?) |
|---|---:|:---:|---:|---:|---|
| **Kopi Susu** | 9 | $9/12$ | `0.7500` | 75,00% | **Lolos** |
| **Croissant** | 8 | $8/12$ | `0.6667` | 66,67% | **Lolos** |
| **Donat** | 7 | $7/12$ | `0.5833` | 58,33% | **Lolos** |
| **Americano** | 4 | $4/12$ | `0.3333` | 33,33% | **Lolos** |
| **Teh** | 3 | $3/12$ | `0.2500` | 25,00% | **Lolos** |
| **Roti Cokelat** | 2 | $2/12$ | `0.1667` | 16,67% | **Tidak Lolos** *(Dieliminasi)* |

### Daftar Urutan Prioritas Global (*F-List / L-Order*)
Berdasarkan sifat *anti-monotone* (*downward closure property*), karena **Roti Cokelat** hanya muncul 2 kali ($< 3$), kombinasi apa pun yang memuat `Roti Cokelat` pasti memiliki frekuensi $\le 2$, sehingga tidak mungkin menjadi *frequent itemset*. Oleh sebab itu, `Roti Cokelat` dibuang sebelum membangun *FP-Tree*.

Lima item yang lolos diurutkan dari frekuensi tertinggi ke terendah:

$$\mathbf{\text{Kopi Susu (9)} > \text{Croissant (8)} > \text{Donat (7)} > \text{Americano (4)} > \text{Teh (3)}}$$

---

## 4. Pengurutan Transaksi Berdasarkan Frekuensi Global

Setiap transaksi dibersihkan dari item yang tidak lolos (`Roti Cokelat`), lalu item yang tersisa diurutkan mengikuti urutan `Kopi Susu > Croissant > Donat > Americano > Teh`:

| ID | Sebelum Pengurutan | Item Dieliminasi | Sesudah Pengurutan (Masuk ke FP-Tree) |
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

> **Mengapa harus diurutkan?** Agar item yang paling sering muncul (`Kopi Susu`, `Croissant`) selalu berada dekat akar (`NULL`). Dengan demikian, transaksi yang memiliki item awal serupa akan **berbagi jalur prefix (*shared prefix*) yang sama**, sehingga struktur *FP-Tree* menjadi padat dan hemat memori.

---

## 5. Proses Konstruksi FP-Tree Secara Bertahap (Pemindaian Database ke-2)

Kita memulai dari simpul akar **`NULL (Root)`** kemudian memasukkan `T001` sampai `T012` satu per satu. Setiap kali jalur dari `NULL` melewati *node* yang sama, *counter* ditambah $+1$; jika jalur bercabang, dibuat *node* baru dengan *counter* $= 1$ dan disambungkan ke **Header Table (`node-link`)**.

### Langkah 0: Inisialisasi Root
```text
NULL (Root)
```

### Langkah 1 – Memasukkan `T001`: `[Kopi Susu, Croissant, Donat]`
Belum ada cabang di bawah `NULL`. Dibuat 3 *node* baru berurutan: `N1 (Kopi Susu: 1) -> N2 (Croissant: 1) -> N3 (Donat: 1)`.
```text
NULL (Root)
└── Kopi Susu : 1 [N1]
    └── Croissant : 1 [N2]
        └── Donat : 1 [N3]
```

### Langkah 2 – Memasukkan `T002`: `[Kopi Susu, Croissant, Americano]`
- Berbagi prefix `Kopi Susu [N1]` ($1 \rightarrow 2$) dan `Croissant [N2]` ($1 \rightarrow 2$).
- Di bawah `Croissant [N2]`, belum ada `Americano` -> buat cabang baru `N4 (Americano: 1)`.
```text
NULL (Root)
└── Kopi Susu : 2 [N1]
    └── Croissant : 2 [N2]
        ├── Donat : 1 [N3]
        └── Americano : 1 [N4]
```

### Langkah 3 – Memasukkan `T003`: `[Kopi Susu, Croissant, Donat]`
- Seluruh jalur sudah ada! Counter naik pada `N1 (Kopi Susu: 2 -> 3)`, `N2 (Croissant: 2 -> 3)`, dan `N3 (Donat: 1 -> 2)`.
```text
NULL (Root)
└── Kopi Susu : 3 [N1]
    └── Croissant : 3 [N2]
        ├── Donat : 2 [N3]
        └── Americano : 1 [N4]
```

### Langkah 4 – Memasukkan `T004`: `[Croissant, Americano]`
- Item pertama adalah `Croissant` (tidak diawali `Kopi Susu`), sehingga **tidak bisa** digabung ke `N1`.
- Buat cabang baru langsung di bawah `NULL`: `N5 (Croissant: 1) -> N6 (Americano: 1)`.
- Sambungkan *node-link* Header Table: `Croissant: N2 -> N5` dan `Americano: N4 -> N6`.
```text
NULL (Root)
├── Kopi Susu : 3 [N1]
│   └── Croissant : 3 [N2]
│       ├── Donat : 2 [N3]
│       └── Americano : 1 [N4]
└── Croissant : 1 [N5]
    └── Americano : 1 [N6]
```

### Langkah 5 – Memasukkan `T005`: `[Kopi Susu, Croissant]`
- Berbagi prefix penuh dengan `N1 -> N2`: `Kopi Susu [N1]` ($3 \rightarrow 4$), `Croissant [N2]` ($3 \rightarrow 4$).

### Langkah 6 – Memasukkan `T006`: `[Donat, Teh]`
- Diawali `Donat` langsung dari `NULL` -> buat cabang baru ke-3 di bawah `NULL`: `N7 (Donat: 1) -> N8 (Teh: 1)`.
- Sambungkan *node-link* Header Table: `Donat: N3 -> N7` dan `Teh: N8`.

### Langkah 7 – Memasukkan `T007`: `[Kopi Susu, Croissant, Donat]`
- Berbagi prefix penuh `N1 -> N2 -> N3`: `Kopi Susu [N1]` ($4 \rightarrow 5$), `Croissant [N2]` ($4 \rightarrow 5$), `Donat [N3]` ($2 \rightarrow 3$).

### Langkah 8 – Memasukkan `T008`: `[Kopi Susu, Croissant, Americano]`
- Berbagi prefix penuh `N1 -> N2 -> N4`: `Kopi Susu [N1]` ($5 \rightarrow 6$), `Croissant [N2]` ($5 \rightarrow 6$), `Americano [N4]` ($1 \rightarrow 2$).

### Langkah 9 – Memasukkan `T009`: `[Donat, Teh]`
- Berbagi prefix penuh di cabang ke-3 (`N7 -> N8`): `Donat [N7]` ($1 \rightarrow 2$), `Teh [N8]` ($1 \rightarrow 2$).

### Langkah 10 – Memasukkan `T010`: `[Kopi Susu, Croissant, Donat, Teh]`
- Berbagi prefix `N1 -> N2 -> N3`: `Kopi Susu [N1]` ($6 \rightarrow 7$), `Croissant [N2]` ($6 \rightarrow 7$), `Donat [N3]` ($3 \rightarrow 4$).
- Tambahkan anak baru di bawah `Donat [N3]`: `N9 (Teh: 1)` dan sambungkan *node-link* `Teh: N8 -> N9`.

### Langkah 11 – Memasukkan `T011`: `[Kopi Susu, Americano]`
- Berbagi `Kopi Susu [N1]` ($7 \rightarrow 8$).
- Di bawah `N1`, baru ada anak `Croissant [N2]`, belum ada anak langsung `Americano` -> buat `N10 (Americano: 1)` di bawah `N1`, lalu sambungkan *node-link* `Americano: N4 -> N6 -> N10`.

### Langkah 12 – Memasukkan `T012`: `[Kopi Susu, Donat]`
- Berbagi `Kopi Susu [N1]` ($8 \rightarrow 9$).
- Di bawah `N1`, belum ada anak langsung `Donat` -> buat `N11 (Donat: 1)` di bawah `N1`, lalu sambungkan *node-link* `Donat: N3 -> N7 -> N11`.

### Hasil Akhir FP-Tree (Setelah 12 Transaksi)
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

### Pengecekan Header Table & Rantai *Node-Link*
| Urutan | Item | Total Frekuensi | Rantai *Node-Link* pada FP-Tree | Verifikasi Jumlah Counter |
|:---:|---|---:|---|---|
| 1 | **Kopi Susu** | 9 | `N1(9)` | $9 = 9$ (Cocok) |
| 2 | **Croissant** | 8 | `N2(7) -> N5(1)` | $7 + 1 = 8$ (Cocok) |
| 3 | **Donat** | 7 | `N3(4) -> N7(2) -> N11(1)` | $4 + 2 + 1 = 7$ (Cocok) |
| 4 | **Americano** | 4 | `N4(2) -> N6(1) -> N10(1)` | $2 + 1 + 1 = 4$ (Cocok) |
| 5 | **Teh** | 3 | `N8(2) -> N9(1)` | $2 + 1 = 3$ (Cocok) |

Jumlah *counter* anak langsung dari `NULL`: $9\text{ (`N1`)} + 1\text{ (`N5`)} + 2\text{ (`N7`)} = \mathbf{12\text{ transaksi}}$ (seluruh transaksi terhitung lengkap).

---

## 6. Pembentukan Conditional Pattern Base (Bottom-Up)

Proses *mining* dimulai dari bawah *Header Table* (item dengan frekuensi paling kecil, yaitu **Teh**, naik hingga **Kopi Susu**). Untuk setiap *suffix item*, kita ikuti rantai *node-link*, lalu catat jalur *ancestor* (*prefix path*) dari atas ke bawah menuju *node* tersebut beserta nilai *counter* pada *node suffix* tadi:

1. **Suffix `Teh` (Total = 3; rantai `N8(2) -> N9(1)`)**
   - Dari `N8 (Teh: 2)`: induknya adalah `Donat [N7] -> NULL` $\implies$ jalur **`Donat`** dengan frekuensi **`2`**.
   - Dari `N9 (Teh: 1)`: induknya ke atas adalah `Donat [N3] <- Croissant [N2] <- Kopi Susu [N1] <- NULL` $\implies$ jalur **`Kopi Susu -> Croissant -> Donat`** dengan frekuensi **`1`**.

2. **Suffix `Americano` (Total = 4; rantai `N4(2) -> N6(1) -> N10(1)`)**
   - Dari `N4 (Americano: 2)`: jalur **`Kopi Susu -> Croissant`** dengan frekuensi **`2`**.
   - Dari `N6 (Americano: 1)`: jalur **`Croissant`** dengan frekuensi **`1`**.
   - Dari `N10 (Americano: 1)`: jalur **`Kopi Susu`** dengan frekuensi **`1`**.

3. **Suffix `Donat` (Total = 7; rantai `N3(4) -> N7(2) -> N11(1)`)**
   - Dari `N3 (Donat: 4)`: jalur **`Kopi Susu -> Croissant`** dengan frekuensi **`4`**.
   - Dari `N7 (Donat: 2)`: berada langsung di bawah `NULL` (*prefix* kosong $\emptyset$, tidak menyumbang item pendahulu).
   - Dari `N11 (Donat: 1)`: jalur **`Kopi Susu`** dengan frekuensi **`1`**.

4. **Suffix `Croissant` (Total = 8; rantai `N2(7) -> N5(1)`)**
   - Dari `N2 (Croissant: 7)`: jalur **`Kopi Susu`** dengan frekuensi **`7`**.
   - Dari `N5 (Croissant: 1)`: berada langsung di bawah `NULL` (*prefix* kosong $\emptyset$).

5. **Suffix `Kopi Susu` (Total = 9; rantai `N1(9)`)**
   - `N1 (Kopi Susu: 9)` berada langsung di bawah `NULL` $\implies$ tidak memiliki *prefix path*.

### Tabel Ringkas Conditional Pattern Base (`results/conditional_pattern_base.csv`)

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

## 7. Pembentukan Conditional FP-Tree dan Pencarian Frequent Pattern

Untuk setiap *Suffix Item*, kita menjumlahkan frekuensi kemunculan tiap item di dalam *Conditional Pattern Base* (CPB), menyaring item yang memiliki frekuensi $< 3$ (*Minimum Support Count*), membangun **Conditional FP-Tree**, lalu menggabungkannya dengan *suffix*:

### A. Suffix `Teh` (1-itemset dasar: `{Teh} : 3`)
- **Hitung frekuensi item pada CPB `Teh`:**
  - `Donat` $= 2 + 1 = \mathbf{3}$ (**Lolos** $\ge 3$)
  - `Kopi Susu` $= 1$ (**Tidak Lolos** $< 3$, dieliminasi)
  - `Croissant` $= 1$ (**Tidak Lolos** $< 3$, dieliminasi)
- **Jalur tersaring:** `[Donat] : 2` dan `[Donat] : 1`.
- **Conditional FP-Tree untuk `Teh`:**
  ```text
  NULL -> Donat : 3
  ```
- **Frequent Pattern yang dihasilkan:**
  - `{Teh} : 3`
  - `{Donat, Teh} : 3`

### B. Suffix `Americano` (1-itemset dasar: `{Americano} : 4`)
- **Hitung frekuensi item pada CPB `Americano`:**
  - `Kopi Susu` $= 2 + 1 = \mathbf{3}$ (**Lolos** $\ge 3$)
  - `Croissant` $= 2 + 1 = \mathbf{3}$ (**Lolos** $\ge 3$)
- **Jalur tersaring:** `[Kopi Susu, Croissant] : 2`, `[Croissant] : 1`, dan `[Kopi Susu] : 1`.
- **Conditional FP-Tree untuk `Americano` (Bercabang!):**
  ```text
  NULL
  ├── Kopi Susu : 3
  │   └── Croissant : 2
  └── Croissant : 1
  ```
- **Mining rekursif pada Conditional FP-Tree `Americano`:**
  - Untuk `Croissant` (total counter di pohon bersyarat $= 2 + 1 = 3$) $\implies$ menghasilkan **`{Croissant, Americano} : 3`**.
    - *Cek sub-CPB untuk `{Croissant, Americano}`:* prefix di atas `Croissant : 2` adalah `Kopi Susu : 2`. Karena $2 < 3$ (**Tidak Lolos**), maka *3-itemset* `{Kopi Susu, Croissant, Americano}` **tidak frequent** (hanya muncul 2 kali pada `T002` dan `T008`). *Inilah bukti penting mengapa Conditional FP-Tree harus dibangun dan ditambang secara rekursif, bukan sekadar menggabungkan semua item yang lolos di CPB!*
  - Untuk `Kopi Susu` (total counter $= 3$) $\implies$ menghasilkan **`{Kopi Susu, Americano} : 3`**.
- **Frequent Pattern yang dihasilkan:**
  - `{Americano} : 4`
  - `{Kopi Susu, Americano} : 3`
  - `{Croissant, Americano} : 3`

### C. Suffix `Donat` (1-itemset dasar: `{Donat} : 7`)
- **Hitung frekuensi item pada CPB `Donat`:**
  - `Kopi Susu` $= 4 + 1 = \mathbf{5}$ (**Lolos** $\ge 3$)
  - `Croissant` $= \mathbf{4}$ (**Lolos** $\ge 3$)
- **Jalur tersaring:** `[Kopi Susu, Croissant] : 4` dan `[Kopi Susu] : 1`.
- **Conditional FP-Tree untuk `Donat` (Jalur Tunggal):**
  ```text
  NULL -> Kopi Susu : 5 -> Croissant : 4
  ```
- **Mining pada Conditional FP-Tree `Donat`:**
  - Kombinasi `Croissant` dengan `Donat` $\implies$ **`{Croissant, Donat} : 4`**.
  - Kombinasi `Kopi Susu` + `Croissant` dengan `Donat` (frekuensi minimum sepanjang jalur $= \min(5, 4) = 4$) $\implies$ **`{Kopi Susu, Croissant, Donat} : 4`**.
  - Kombinasi `Kopi Susu` dengan `Donat` $\implies$ **`{Kopi Susu, Donat} : 5`**.
- **Frequent Pattern yang dihasilkan:**
  - `{Donat} : 7`
  - `{Kopi Susu, Donat} : 5`
  - `{Croissant, Donat} : 4`
  - `{Kopi Susu, Croissant, Donat} : 4`

### D. Suffix `Croissant` (1-itemset dasar: `{Croissant} : 8`)
- **Hitung frekuensi item pada CPB `Croissant`:**
  - `Kopi Susu` $= \mathbf{7}$ (**Lolos** $\ge 3$)
- **Conditional FP-Tree untuk `Croissant`:**
  ```text
  NULL -> Kopi Susu : 7
  ```
- **Frequent Pattern yang dihasilkan:**
  - `{Croissant} : 8`
  - `{Kopi Susu, Croissant} : 7`

### E. Suffix `Kopi Susu` (1-itemset dasar: `{Kopi Susu} : 9`)
- Tidak memiliki *prefix path* (Conditional FP-Tree kosong).
- **Frequent Pattern yang dihasilkan:**
  - `{Kopi Susu} : 9`

---

## 8. Daftar Lengkap Frequent Itemset (Total: 12 Frequent Itemset)

| Kategori | Frequent Itemset | Frequency ($\text{Count}$) | Pecahan Support | Support |
|:---:|---|---:|:---:|---:|
| **1-itemset** | `Kopi Susu` | 9 | $9/12$ | `0.7500` (75,00%) |
| **1-itemset** | `Croissant` | 8 | $8/12$ | `0.6667` (66,67%) |
| **1-itemset** | `Donat` | 7 | $7/12$ | `0.5833` (58,33%) |
| **1-itemset** | `Americano` | 4 | $4/12$ | `0.3333` (33,33%) |
| **1-itemset** | `Teh` | 3 | $3/12$ | `0.2500` (25,00%) |
| **2-itemset** | `Kopi Susu, Croissant` | 7 | $7/12$ | `0.5833` (58,33%) |
| **2-itemset** | `Kopi Susu, Donat` | 5 | $5/12$ | `0.4167` (41,67%) |
| **2-itemset** | `Croissant, Donat` | 4 | $4/12$ | `0.3333` (33,33%) |
| **2-itemset** | `Kopi Susu, Americano` | 3 | $3/12$ | `0.2500` (25,00%) |
| **2-itemset** | `Croissant, Americano` | 3 | $3/12$ | `0.2500` (25,00%) |
| **2-itemset** | `Donat, Teh` | 3 | $3/12$ | `0.2500` (25,00%) |
| **3-itemset** | `Kopi Susu, Croissant, Donat` | 4 | $4/12$ | `0.3333` (33,33%) |

---

## 9. Perhitungan Manual Association Rules

Dari setiap *frequent itemset* yang memiliki minimal 2 item ($k \ge 2$), dibentuk aturan asosiasi $A \rightarrow B$ ($A \cap B = \emptyset$, $A, B \neq \emptyset$):
- Dari **6 buah 2-itemset**, masing-masing menghasilkan $2^2 - 2 = 2$ aturan $\implies 6 \times 2 = 12$ aturan.
- Dari **1 buah 3-itemset** (`{Kopi Susu, Croissant, Donat}`), dihasilkan $2^3 - 2 = 6$ aturan.
- **Total kandidat Association Rules:** $12 + 6 = \mathbf{18\text{ aturan}}$.

Rumus evaluasi aturan $A \rightarrow B$:

$$\text{Support}(A \rightarrow B) = \frac{\text{Count}(A \cup B)}{N}$$

$$\text{Confidence}(A \rightarrow B) = \frac{\text{Support}(A \cup B)}{\text{Support}(A)} = \frac{\text{Count}(A \cup B)}{\text{Count}(A)}$$

$$\text{Lift}(A \rightarrow B) = \frac{\text{Confidence}(A \rightarrow B)}{\text{Support}(B)}$$

---

## 10. Bedah Hitung Manual Mendalam: Support, Confidence, dan Lift

### Contoh 1 (Aturan Asosiasi Positif dari 3-Itemset): $\{\text{Croissant}, \text{Donat}\} \rightarrow \{\text{Kopi Susu}\}$

Aturan ini berasal dari *3-itemset* `{Kopi Susu, Croissant, Donat}` yang muncul pada **4 transaksi** (`T001, T003, T007, T010`):
- **Data frekuensi dari tabel Frequent Itemset:**
  - Total transaksi ($N$) $= 12$
  - $\text{Count}(\{\text{Croissant}, \text{Donat}, \text{Kopi Susu}\}) = 4$
  - $\text{Count}(\{\text{Croissant}, \text{Donat}\}) = 4$ (muncul pada `T001, T003, T007, T010`)
  - $\text{Count}(\{\text{Kopi Susu}\}) = 9 \implies \text{Support}(\{\text{Kopi Susu}\}) = \dfrac{9}{12} = 0{,}7500$

1. **Menghitung Support:**
   $$\text{Support}(\{\text{Croissant}, \text{Donat}\} \rightarrow \{\text{Kopi Susu}\}) = \frac{4}{12} = \frac{1}{3} \approx \mathbf{0{,}3333} \;(33{,}33\%)$$

2. **Menghitung Confidence:**
   $$\text{Confidence}(\{\text{Croissant}, \text{Donat}\} \rightarrow \{\text{Kopi Susu}\}) = \frac{4/12}{4/12} = \frac{4}{4} = \mathbf{1{,}0000} \;(100{,}00\%)$$
   Karena $100{,}00\% \ge 60\%$ (*Minimum Confidence*), aturan ini **LOLOS**. Artinya, pada dataset ini, **100% pelanggan yang membeli Croissant dan Donat sekaligus pasti membeli Kopi Susu**.

3. **Menghitung Lift:**
   $$\text{Lift}(\{\text{Croissant}, \text{Donat}\} \rightarrow \{\text{Kopi Susu}\}) = \frac{1{,}0000}{9/12} = \frac{1}{0{,}75} = \frac{4}{3} \approx \mathbf{1{,}3333}$$
   Karena $\text{Lift} = 1{,}3333 > 1$, terdapat **Asosiasi Positif**: pembelian paket `Croissant + Donat` meningkatkan peluang pelanggan membeli `Kopi Susu` sebesar **1,33 kali lipat** dibandingkan peluang dasar pembelian `Kopi Susu` secara umum.

---

### Contoh 2 (Aturan dengan Nilai Lift Tertinggi): $\{\text{Teh}\} \rightarrow \{\text{Donat}\}$

- $\text{Count}(\{\text{Teh}, \text{Donat}\}) = 3$ (`T006, T009, T010`)
- $\text{Count}(\{\text{Teh}\}) = 3 \implies \text{Support}(\{\text{Teh}\}) = \dfrac{3}{12} = 0{,}2500$
- $\text{Count}(\{\text{Donat}\}) = 7 \implies \text{Support}(\{\text{Donat}\}) = \dfrac{7}{12} \approx 0{,}5833$

1. **Support:** $\dfrac{3}{12} = \mathbf{0{,}2500}\;(25{,}00\%)$
2. **Confidence:** $\dfrac{3/12}{3/12} = \dfrac{3}{3} = \mathbf{1{,}0000}\;(100{,}00\%) \ge 60\%$ (**LOLOS**)
3. **Lift:** $\dfrac{1{,}0000}{7/12} = \dfrac{12}{7} \approx \mathbf{1{,}7143} > 1$ (**Asosiasi Positif Sangat Kuat**)

---

### Contoh 3 (Bukti Penting Mengapa Confidence Tinggi Wajib Diuji dengan Lift): $\{\text{Donat}\} \rightarrow \{\text{Kopi Susu}\}$

- $\text{Count}(\{\text{Donat}, \text{Kopi Susu}\}) = 5$ (`T001, T003, T007, T010, T012`)
- $\text{Count}(\{\text{Donat}\}) = 7 \implies \text{Support}(\{\text{Donat}\}) = \dfrac{7}{12}$
- $\text{Count}(\{\text{Kopi Susu}\}) = 9 \implies \text{Support}(\{\text{Kopi Susu}\}) = \dfrac{9}{12} = 0{,}7500$

1. **Support:** $\dfrac{5}{12} \approx \mathbf{0{,}4167}\;(41{,}67\%)$
2. **Confidence:** $\dfrac{5/12}{7/12} = \dfrac{5}{7} \approx \mathbf{0{,}7143}\;(71{,}43\%) \ge 60\%$ (**LOLOS Minimum Confidence!**)
3. **Lift:**
   $$\text{Lift}(\{\text{Donat}\} \rightarrow \{\text{Kopi Susu}\}) = \frac{5/7}{9/12} = \frac{5}{7} \times \frac{4}{3} = \frac{20}{21} \approx \mathbf{0{,}9524} < 1$$
   **Interpretasi Kritis:** Meskipun *Confidence*-nya tinggi ($71{,}43\%$), nilai $\text{Lift} = 0{,}9524 < 1$ menunjukkan **Asosiasi Negatif**! Mengapa? Karena secara umum `Kopi Susu` memang sudah sangat populer dan dibeli pada $75{,}00\%$ transaksi ($9/12$). Ketika pelanggan membeli `Donat`, peluang mereka membeli `Kopi Susu` justru turun sedikit menjadi $71{,}43\%$ (sebab sebagian pembeli `Donat`, seperti pada `T006` dan `T009`, memilih meminum `Teh`). Contoh ini membuktikan bahwa **mengandalkan Confidence saja tanpa Lift dapat menyesatkan keputusan bisnis**.

---

### Tabel Perhitungan Manual Lengkap Seluruh 18 Kandidat Association Rules

| No | Antecedent ($A$) | Consequent ($B$) | Support $\frac{c(A\cup B)}{12}$ | Confidence $\frac{c(A\cup B)}{c(A)}$ | Lift $\frac{\text{Conf}}{\text{Sup}(B)}$ | Status ($\ge 0{,}60$) | Interpretasi Lift |
|:---:|---|---|:---:|:---:|:---:|:---:|---|
| 1 | `Teh` | `Donat` | $3/12 = \mathbf{0.2500}$ | $3/3 = \mathbf{1.0000}$ | $\frac{1}{7/12} = \mathbf{1.7143}$ | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| 2 | `Croissant, Donat` | `Kopi Susu` | $4/12 = \mathbf{0.3333}$ | $4/4 = \mathbf{1.0000}$ | $\frac{1}{9/12} = \mathbf{1.3333}$ | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| 3 | `Kopi Susu, Donat` | `Croissant` | $4/12 = \mathbf{0.3333}$ | $4/5 = \mathbf{0.8000}$ | $\frac{4/5}{8/12} = \mathbf{1.2000}$ | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| 4 | `Croissant` | `Kopi Susu` | $7/12 = \mathbf{0.5833}$ | $7/8 = \mathbf{0.8750}$ | $\frac{7/8}{9/12} = \mathbf{1.1667}$ | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| 5 | `Kopi Susu` | `Croissant` | $7/12 = \mathbf{0.5833}$ | $7/9 = \mathbf{0.7778}$ | $\frac{7/9}{8/12} = \mathbf{1.1667}$ | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| 6 | `Americano` | `Croissant` | $3/12 = \mathbf{0.2500}$ | $3/4 = \mathbf{0.7500}$ | $\frac{3/4}{8/12} = \mathbf{1.1250}$ | **Lolos** | Asosiasi Positif ($\text{Lift} > 1$) |
| 7 | `Americano` | `Kopi Susu` | $3/12 = \mathbf{0.2500}$ | $3/4 = \mathbf{0.7500}$ | $\frac{3/4}{9/12} = \mathbf{1.0000}$ | **Lolos** | Tidak Ada Asosiasi Khusus ($\text{Lift} = 1$) |
| 8 | `Donat` | `Kopi Susu` | $5/12 = \mathbf{0.4167}$ | $5/7 = \mathbf{0.7143}$ | $\frac{5/7}{9/12} = \mathbf{0.9524}$ | **Lolos** | Asosiasi Negatif ($\text{Lift} < 1$) |
| 9 | `Donat` | `Croissant` | $4/12 = \mathbf{0.3333}$ | $4/7 = \mathbf{0.5714}$ | $\frac{4/7}{8/12} = \mathbf{0.8571}$ | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| 10 | `Donat` | `Kopi Susu, Croissant` | $4/12 = \mathbf{0.3333}$ | $4/7 = \mathbf{0.5714}$ | $\frac{4/7}{7/12} = \mathbf{0.9796}$ | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| 11 | `Kopi Susu, Croissant` | `Donat` | $4/12 = \mathbf{0.3333}$ | $4/7 = \mathbf{0.5714}$ | $\frac{4/7}{7/12} = \mathbf{0.9796}$ | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| 12 | `Kopi Susu` | `Donat` | $5/12 = \mathbf{0.4167}$ | $5/9 = \mathbf{0.5556}$ | $\frac{5/9}{7/12} = \mathbf{0.9524}$ | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| 13 | `Croissant` | `Donat` | $4/12 = \mathbf{0.3333}$ | $4/8 = \mathbf{0.5000}$ | $\frac{1/2}{7/12} = \mathbf{0.8571}$ | Tidak Lolos | Asosiasi Negatif ($\text{Lift} < 1$) |
| 14 | `Croissant` | `Kopi Susu, Donat` | $4/12 = \mathbf{0.3333}$ | $4/8 = \mathbf{0.5000}$ | $\frac{1/2}{5/12} = \mathbf{1.2000}$ | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| 15 | `Kopi Susu` | `Croissant, Donat` | $4/12 = \mathbf{0.3333}$ | $4/9 = \mathbf{0.4444}$ | $\frac{4/9}{4/12} = \mathbf{1.3333}$ | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| 16 | `Donat` | `Teh` | $3/12 = \mathbf{0.2500}$ | $3/7 = \mathbf{0.4286}$ | $\frac{3/7}{3/12} = \mathbf{1.7143}$ | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| 17 | `Croissant` | `Americano` | $3/12 = \mathbf{0.2500}$ | $3/8 = \mathbf{0.3750}$ | $\frac{3/8}{4/12} = \mathbf{1.1250}$ | Tidak Lolos | Asosiasi Positif ($\text{Lift} > 1$) |
| 18 | `Kopi Susu` | `Americano` | $3/12 = \mathbf{0.2500}$ | $3/9 = \mathbf{0.3333}$ | $\frac{1/3}{4/12} = \mathbf{1.0000}$ | Tidak Lolos | Tidak Ada Asosiasi Khusus ($\text{Lift} = 1$) |

Seluruh nilai di atas sama persis hingga 4 angka desimal dengan `results/association_rules.csv` dan hasil `mlxtend.frequent_patterns.association_rules`.
