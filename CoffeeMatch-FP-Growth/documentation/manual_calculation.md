# Perhitungan Manual Algoritma FP-Growth – Studi Kasus CoffeeMatch

Dokumen ini menyajikan perhitungan manual langkah demi langkah (*step-by-step*) algoritma **FP-Growth** pada dataset simulasi **CoffeeMatch** (12 transaksi, 6 produk). Seluruh langkah, nama kolom, struktur simpul (`N0` s.d. `N11`), pohon bersyarat, dan nilai numerik pada dokumen ini **disesuaikan 100% persis** dengan seluruh file keluaran di dalam folder `results/`.

---

## 0. Parameter Analisis, Dataset Awal, dan Hasil Preprocessing

### Parameter Konfigurasi (`config/config.json`)
- **Total Transaksi ($N$):** $12$ transaksi
- **Minimum Support (`min_support`):** $0{,}25$ ($25\%$)
- **Minimum Support Count (`min_support_count`):**
  $$\text{Minimum Support Count} = \lceil 0{,}25 \times 12 \rceil = 3 \text{ transaksi}$$
- **Minimum Confidence (`min_confidence`):** $0{,}60$ ($60\%$)
- **Presisi Pembulatan (`decimal_precision`):** Maksimal $4$ angka di belakang koma (pada penyimpanan CSV/JSON melalui Pandas/Python, angka nol di ujung desimal seperti `0.7500` ditulis ringkas sebagai `0.75`, `1.0000` sebagai `1.0`, `0.8000` sebagai `0.8`, dst.).

### Dataset Mentah (`data/transactions.csv`) dan Representasi Biner (`results/preprocessed_transactions.csv`)

Setelah pemisahan delimiter `;` dan normalisasi nama produk, ke-12 transaksi direpresentasikan ke dalam tabel `results/preprocessed_transactions.csv`:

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

---

## 1. Perhitungan Frekuensi Item (Pemindaian Database ke-1)

Dengan menjumlahkan setiap kolom produk pada tabel biner di atas, kita memperoleh frekuensi kemunculan tiap produk:

1. **Kopi Susu (`P1`):** muncul pada `T001, T002, T003, T005, T007, T008, T010, T011, T012` $\implies \text{Frekuensi} = \mathbf{9}$
2. **Croissant (`P4`):** muncul pada `T001, T002, T003, T004, T005, T007, T008, T010` $\implies \text{Frekuensi} = \mathbf{8}$
3. **Donat (`P5`):** muncul pada `T001, T003, T006, T007, T009, T010, T012` $\implies \text{Frekuensi} = \mathbf{7}$
4. **Americano (`P2`):** muncul pada `T002, T004, T008, T011` $\implies \text{Frekuensi} = \mathbf{4}$
5. **Teh (`P3`):** muncul pada `T006, T009, T010` $\implies \text{Frekuensi} = \mathbf{3}$
6. **Roti Cokelat (`P6`):** muncul pada `T003, T009` $\implies \text{Frekuensi} = \mathbf{2}$

---

## 2. Perhitungan Nilai Support Setiap Produk

Menggunakan rumus $\text{Support}(X) = \dfrac{\text{Frekuensi}(X)}{N}$ dengan $N = 12$:

- $\text{Support}(\text{Kopi Susu}) = \dfrac{9}{12} = \mathbf{0.75}$ ($75\%$)
- $\text{Support}(\text{Croissant}) = \dfrac{8}{12} = 0.6666\dots \approx \mathbf{0.6667}$ ($66{,}67\%$)
- $\text{Support}(\text{Donat}) = \dfrac{7}{12} = 0.5833\dots \approx \mathbf{0.5833}$ ($58{,}33\%$)
- $\text{Support}(\text{Americano}) = \dfrac{4}{12} = 0.3333\dots \approx \mathbf{0.3333}$ ($33{,}33\%$)
- $\text{Support}(\text{Teh}) = \dfrac{3}{12} = \mathbf{0.25}$ ($25\%$)
- $\text{Support}(\text{Roti Cokelat}) = \dfrac{2}{12} = 0.1666\dots \approx \mathbf{0.1667}$ ($16{,}67\%$)

---

## 3. Penentuan Frequent Item (`results/item_frequencies.csv`)

Produk dinyatakan **`Lolos`** apabila $\text{Frekuensi} \ge 3$ ($\text{Support} \ge 0.25$), dan **`Tidak Lolos`** apabila $\text{Frekuensi} < 3$. Hasilnya sama persis dengan **`results/item_frequencies.csv`**:

| Item | Frekuensi | Support | Status |
|---|---:|---:|---|
| Kopi Susu | 9 | 0.75 | Lolos |
| Croissant | 8 | 0.6667 | Lolos |
| Donat | 7 | 0.5833 | Lolos |
| Americano | 4 | 0.3333 | Lolos |
| Teh | 3 | 0.25 | Lolos |
| Roti Cokelat | 2 | 0.1667 | Tidak Lolos |

- **`Roti Cokelat` (`Frekuensi = 2 < 3`)** tidak lolos *Minimum Support* sehingga dieliminasi.
- Urutan prioritas global (*L-Order*) dari frekuensi tertinggi ke terendah:
  $$\mathbf{\text{Kopi Susu (9)} > \text{Croissant (8)} > \text{Donat (7)} > \text{Americano (4)} > \text{Teh (3)}}$$

---

## 4. Pengurutan Transaksi (`results/sorted_transactions.csv`)

Setiap transaksi dibersihkan dari `Roti Cokelat` dan diurutkan mengikuti urutan frekuensi global di atas. Hasilnya sama persis dengan **`results/sorted_transactions.csv`**:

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

---

## 5. Proses Konstruksi FP-Tree Secara Bertahap (`results/fp_tree_structure.json`)

Berikut seluruh **13 tahapan (`step 0` s.d. `step 12`)** yang sesuai 100% dengan rekaman `construction_steps` di dalam **`results/fp_tree_structure.json`**, **`results/fp_tree.mmd`**, dan **`results/fp_tree.png`**:

### Step 0 (`INIT`): Inisialisasi Root
- Aksi: Inisialisasi simpul akar `Root (NULL)` [`N0`] dengan `counter = 0`.
```text
NULL (Root)
```

### Step 1 (`T001`): `['Kopi Susu', 'Croissant', 'Donat']`
- Buat node baru `'Kopi Susu'` (`N1`) di bawah `NULL` dengan `counter = 1` dan hubungkan ke Header Table.
- Buat node baru `'Croissant'` (`N2`) di bawah `Kopi Susu (N1)` dengan `counter = 1` dan hubungkan ke Header Table.
- Buat node baru `'Donat'` (`N3`) di bawah `Croissant (N2)` dengan `counter = 1` dan hubungkan ke Header Table.
```text
NULL (Root)
└── Kopi Susu : 1 [N1]
    └── Croissant : 1 [N2]
        └── Donat : 1 [N3]
```

### Step 2 (`T002`): `['Kopi Susu', 'Croissant', 'Americano']`
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `1 -> 2`.
- Gabung prefix pada node `'Croissant'` (`N2`) di bawah `Kopi Susu (N1)`: counter naik `1 -> 2`.
- Buat node baru `'Americano'` (`N4`) di bawah `Croissant (N2)` dengan `counter = 1` dan hubungkan ke Header Table.
```text
NULL (Root)
└── Kopi Susu : 2 [N1]
    └── Croissant : 2 [N2]
        ├── Donat : 1 [N3]
        └── Americano : 1 [N4]
```

### Step 3 (`T003`): `['Kopi Susu', 'Croissant', 'Donat']`
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `2 -> 3`.
- Gabung prefix pada node `'Croissant'` (`N2`) di bawah `Kopi Susu (N1)`: counter naik `2 -> 3`.
- Gabung prefix pada node `'Donat'` (`N3`) di bawah `Croissant (N2)`: counter naik `1 -> 2`.
```text
NULL (Root)
└── Kopi Susu : 3 [N1]
    └── Croissant : 3 [N2]
        ├── Donat : 2 [N3]
        └── Americano : 1 [N4]
```

### Step 4 (`T004`): `['Croissant', 'Americano']`
- Buat node baru `'Croissant'` (`N5`) di bawah `NULL` dengan `counter = 1` dan hubungkan ke Header Table (`N2 -> N5`).
- Buat node baru `'Americano'` (`N6`) di bawah `Croissant (N5)` dengan `counter = 1` dan hubungkan ke Header Table (`N4 -> N6`).
```text
NULL (Root)
├── Kopi Susu : 3 [N1]
│   └── Croissant : 3 [N2]
│       ├── Donat : 2 [N3]
│       └── Americano : 1 [N4]
└── Croissant : 1 [N5]
    └── Americano : 1 [N6]
```

### Step 5 (`T005`): `['Kopi Susu', 'Croissant']`
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `3 -> 4`.
- Gabung prefix pada node `'Croissant'` (`N2`) di bawah `Kopi Susu (N1)`: counter naik `3 -> 4`.
```text
NULL (Root)
├── Kopi Susu : 4 [N1]
│   └── Croissant : 4 [N2]
│       ├── Donat : 2 [N3]
│       └── Americano : 1 [N4]
└── Croissant : 1 [N5]
    └── Americano : 1 [N6]
```

### Step 6 (`T006`): `['Donat', 'Teh']`
- Buat node baru `'Donat'` (`N7`) di bawah `NULL` dengan `counter = 1` dan hubungkan ke Header Table (`N3 -> N7`).
- Buat node baru `'Teh'` (`N8`) di bawah `Donat (N7)` dengan `counter = 1` dan hubungkan ke Header Table (`N8`).
```text
NULL (Root)
├── Kopi Susu : 4 [N1]
│   └── Croissant : 4 [N2]
│       ├── Donat : 2 [N3]
│       └── Americano : 1 [N4]
├── Croissant : 1 [N5]
│   └── Americano : 1 [N6]
└── Donat : 1 [N7]
    └── Teh : 1 [N8]
```

### Step 7 (`T007`): `['Kopi Susu', 'Croissant', 'Donat']`
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `4 -> 5`.
- Gabung prefix pada node `'Croissant'` (`N2`) di bawah `Kopi Susu (N1)`: counter naik `4 -> 5`.
- Gabung prefix pada node `'Donat'` (`N3`) di bawah `Croissant (N2)`: counter naik `2 -> 3`.
```text
NULL (Root)
├── Kopi Susu : 5 [N1]
│   └── Croissant : 5 [N2]
│       ├── Donat : 3 [N3]
│       └── Americano : 1 [N4]
├── Croissant : 1 [N5]
│   └── Americano : 1 [N6]
└── Donat : 1 [N7]
    └── Teh : 1 [N8]
```

### Step 8 (`T008`): `['Kopi Susu', 'Croissant', 'Americano']`
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `5 -> 6`.
- Gabung prefix pada node `'Croissant'` (`N2`) di bawah `Kopi Susu (N1)`: counter naik `5 -> 6`.
- Gabung prefix pada node `'Americano'` (`N4`) di bawah `Croissant (N2)`: counter naik `1 -> 2`.
```text
NULL (Root)
├── Kopi Susu : 6 [N1]
│   └── Croissant : 6 [N2]
│       ├── Donat : 3 [N3]
│       └── Americano : 2 [N4]
├── Croissant : 1 [N5]
│   └── Americano : 1 [N6]
└── Donat : 1 [N7]
    └── Teh : 1 [N8]
```

### Step 9 (`T009`): `['Donat', 'Teh']`
- Gabung prefix pada node `'Donat'` (`N7`) di bawah `NULL`: counter naik `1 -> 2`.
- Gabung prefix pada node `'Teh'` (`N8`) di bawah `Donat (N7)`: counter naik `1 -> 2`.
```text
NULL (Root)
├── Kopi Susu : 6 [N1]
│   └── Croissant : 6 [N2]
│       ├── Donat : 3 [N3]
│       └── Americano : 2 [N4]
├── Croissant : 1 [N5]
│   └── Americano : 1 [N6]
└── Donat : 2 [N7]
    └── Teh : 2 [N8]
```

### Step 10 (`T010`): `['Kopi Susu', 'Croissant', 'Donat', 'Teh']`
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `6 -> 7`.
- Gabung prefix pada node `'Croissant'` (`N2`) di bawah `Kopi Susu (N1)`: counter naik `6 -> 7`.
- Gabung prefix pada node `'Donat'` (`N3`) di bawah `Croissant (N2)`: counter naik `3 -> 4`.
- Buat node baru `'Teh'` (`N9`) di bawah `Donat (N3)` dengan `counter = 1` dan hubungkan ke Header Table (`N8 -> N9`).
```text
NULL (Root)
├── Kopi Susu : 7 [N1]
│   └── Croissant : 7 [N2]
│       ├── Donat : 4 [N3]
│       │   └── Teh : 1 [N9]
│       └── Americano : 2 [N4]
├── Croissant : 1 [N5]
│   └── Americano : 1 [N6]
└── Donat : 2 [N7]
    └── Teh : 2 [N8]
```

### Step 11 (`T011`): `['Kopi Susu', 'Americano']`
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `7 -> 8`.
- Buat node baru `'Americano'` (`N10`) di bawah `Kopi Susu (N1)` dengan `counter = 1` dan hubungkan ke Header Table (`N4 -> N6 -> N10`).
```text
NULL (Root)
├── Kopi Susu : 8 [N1]
│   ├── Croissant : 7 [N2]
│   │   ├── Donat : 4 [N3]
│   │   │   └── Teh : 1 [N9]
│   │   └── Americano : 2 [N4]
│   └── Americano : 1 [N10]
├── Croissant : 1 [N5]
│   └── Americano : 1 [N6]
└── Donat : 2 [N7]
    └── Teh : 2 [N8]
```

### Step 12 (`T012`): `['Kopi Susu', 'Donat']` (Hasil Akhir FP-Tree)
- Gabung prefix pada node `'Kopi Susu'` (`N1`) di bawah `NULL`: counter naik `8 -> 9`.
- Buat node baru `'Donat'` (`N11`) di bawah `Kopi Susu (N1)` dengan `counter = 1` dan hubungkan ke Header Table (`N3 -> N7 -> N11`).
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

### Verifikasi Header Table Akhir (`results/fp_tree_structure.json`)
| item | total_count | node_chain | Penjumlahan Counter |
|---|---:|---|---|
| Kopi Susu | 9 | `N1(9)` | $9 = 9$ |
| Croissant | 8 | `N2(7) -> N5(1)` | $7 + 1 = 8$ |
| Donat | 7 | `N3(4) -> N7(2) -> N11(1)` | $4 + 2 + 1 = 7$ |
| Americano | 4 | `N4(2) -> N6(1) -> N10(1)` | $2 + 1 + 1 = 4$ |
| Teh | 3 | `N8(2) -> N9(1)` | $2 + 1 = 3$ |

---

## 6. Pembentukan Conditional Pattern Base (`results/conditional_pattern_base.csv`)

Penelusuran dilakukan dari bawah *Header Table* ke atas (`Teh` $\rightarrow$ `Americano` $\rightarrow$ `Donat` $\rightarrow$ `Croissant` $\rightarrow$ `Kopi Susu`):

1. **Suffix `Teh` (`N8(2) -> N9(1)`):**
   - Dari `N8 (Teh: 2)` ke atas menuju `NULL`: melewati `Donat [N7]` $\implies$ `Donat` dengan `Frequency = 2`.
   - Dari `N9 (Teh: 1)` ke atas menuju `NULL`: melewati `Kopi Susu [N1] -> Croissant [N2] -> Donat [N3]` $\implies$ `Kopi Susu -> Croissant -> Donat` dengan `Frequency = 1`.
2. **Suffix `Americano` (`N4(2) -> N6(1) -> N10(1)`):**
   - Dari `N4 (Americano: 2)`: `Kopi Susu -> Croissant` dengan `Frequency = 2`.
   - Dari `N6 (Americano: 1)`: `Croissant` dengan `Frequency = 1`.
   - Dari `N10 (Americano: 1)`: `Kopi Susu` dengan `Frequency = 1`.
3. **Suffix `Donat` (`N3(4) -> N7(2) -> N11(1)`):**
   - Dari `N3 (Donat: 4)`: `Kopi Susu -> Croissant` dengan `Frequency = 4`.
   - Dari `N7 (Donat: 2)`: induk langsung `NULL` (tidak memiliki item pendahulu).
   - Dari `N11 (Donat: 1)`: `Kopi Susu` dengan `Frequency = 1`.
4. **Suffix `Croissant` (`N2(7) -> N5(1)`):**
   - Dari `N2 (Croissant: 7)`: `Kopi Susu` dengan `Frequency = 7`.
   - Dari `N5 (Croissant: 1)`: induk langsung `NULL` (tidak memiliki item pendahulu).
5. **Suffix `Kopi Susu` (`N1(9)`):**
   - Induk langsung `NULL` $\implies$ `(Kosong / Langsung dari NULL)` dengan `Frequency = 0`.

### Tabel Hasil (`results/conditional_pattern_base.csv`)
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

---

## 7. Pembentukan Conditional FP-Tree (`results/conditional_trees/`)

Untuk setiap *Suffix Item*, kita hitung frekuensi item pada *Conditional Pattern Base* (CPB), saring dengan `Minimum Support Count = 3`, lalu bangun pohon bersyaratnya sesuai file di **`results/conditional_trees/`**:

### A. Suffix `Teh` (`results/conditional_trees/conditional_tree_teh.json` / `.mmd` / `.png`)
- **Frekuensi item di CPB:** `Donat = 2 + 1 = 3` (Lolos), `Kopi Susu = 1` (Tidak Lolos), `Croissant = 1` (Tidak Lolos).
- **Konstruksi pohon bersyarat:** `CPB_1: ['Donat'] (weight=2)` $\rightarrow$ `CPB_2: ['Donat'] (weight=1)`.
- **Struktur akhir Conditional FP-Tree `Teh`:**
  ```text
  NULL (Root)
  └── Donat : 3 [N1]
  ```
- **Frequent Pattern yang dihasilkan:** `{Teh}: 3; {Donat, Teh}: 3`.

### B. Suffix `Americano` (`results/conditional_trees/conditional_tree_americano.json` / `.mmd` / `.png`)
- **Frekuensi item di CPB:** `Kopi Susu = 2 + 1 = 3` (Lolos), `Croissant = 2 + 1 = 3` (Lolos); item tidak lolos: `-`.
- **Konstruksi pohon bersyarat:**
  - `CPB_1: ['Kopi Susu', 'Croissant'] (weight=2)` $\rightarrow$ buat `N1 (Kopi Susu: 2)` dan `N2 (Croissant: 2)`.
  - `CPB_2: ['Croissant'] (weight=1)` $\rightarrow$ buat cabang baru `N3 (Croissant: 1)` di bawah `NULL` (`node-link`: `N2 -> N3`).
  - `CPB_3: ['Kopi Susu'] (weight=1)` $\rightarrow$ gabung pada `N1 (Kopi Susu: 2 -> 3)`.
- **Struktur akhir Conditional FP-Tree `Americano`:**
  ```text
  NULL (Root)
  ├── Kopi Susu : 3 [N1]
  │   └── Croissant : 2 [N2]
  └── Croissant : 1 [N3]
  ```
- **Mining rekursif:**
  - Untuk `Croissant` (`N2(2) + N3(1) = 3`) $\implies$ menghasilkan `{Croissant, Americano}: 3`. Sub-CPB di atas `Croissant [N2]` hanya `Kopi Susu: 2` ($< 3$, tidak lolos), sehingga *3-itemset* `{Kopi Susu, Croissant, Americano}` **tidak frequent**.
  - Untuk `Kopi Susu` (`N1(3) = 3`) $\implies$ menghasilkan `{Kopi Susu, Americano}: 3`.
- **Frequent Pattern yang dihasilkan:** `{Americano}: 4; {Kopi Susu, Americano}: 3; {Croissant, Americano}: 3`.

### C. Suffix `Donat` (`results/conditional_trees/conditional_tree_donat.json` / `.mmd` / `.png`)
- **Frekuensi item di CPB:** `Kopi Susu = 4 + 1 = 5` (Lolos), `Croissant = 4` (Lolos); item tidak lolos: `-`.
- **Konstruksi pohon bersyarat:** `CPB_1: ['Kopi Susu', 'Croissant'] (weight=4)` $\rightarrow$ `CPB_2: ['Kopi Susu'] (weight=1)`.
- **Struktur akhir Conditional FP-Tree `Donat`:**
  ```text
  NULL (Root)
  └── Kopi Susu : 5 [N1]
      └── Croissant : 4 [N2]
  ```
- **Frequent Pattern yang dihasilkan:** `{Donat}: 7; {Kopi Susu, Donat}: 5; {Croissant, Donat}: 4; {Kopi Susu, Croissant, Donat}: 4`.

### D. Suffix `Croissant` (`results/conditional_trees/conditional_tree_croissant.json` / `.mmd` / `.png`)
- **Frekuensi item di CPB:** `Kopi Susu = 7` (Lolos); item tidak lolos: `-`.
- **Struktur akhir Conditional FP-Tree `Croissant`:**
  ```text
  NULL (Root)
  └── Kopi Susu : 7 [N1]
  ```
- **Frequent Pattern yang dihasilkan:** `{Croissant}: 8; {Kopi Susu, Croissant}: 7`.

### E. Suffix `Kopi Susu` (`results/conditional_trees/conditional_tree_kopi_susu.json` / `.mmd`)
- Tidak memiliki *prefix path* (`NULL (Root)` kosong).
- **Frequent Pattern yang dihasilkan:** `{Kopi Susu}: 9`.

### Tabel Rekapitulasi (`results/conditional_trees/conditional_fp_trees_summary.csv`)
| Suffix_Item | Frekuensi_Suffix | Frekuensi_Item_CPB | Item_Lolos_MinSupport | Item_Tidak_Lolos | Frequent_Pattern_Dihasilkan |
|---|---:|---|---|---|---|
| Teh | 3 | Donat: 3, Kopi Susu: 1, Croissant: 1 | Donat: 3 | Kopi Susu: 1, Croissant: 1 | {Teh}: 3; {Donat, Teh}: 3 |
| Americano | 4 | Kopi Susu: 3, Croissant: 3 | Kopi Susu: 3, Croissant: 3 | - | {Americano}: 4; {Kopi Susu, Americano}: 3; {Croissant, Americano}: 3 |
| Donat | 7 | Kopi Susu: 5, Croissant: 4 | Kopi Susu: 5, Croissant: 4 | - | {Donat}: 7; {Kopi Susu, Donat}: 5; {Croissant, Donat}: 4; {Kopi Susu, Croissant, Donat}: 4 |
| Croissant | 8 | Kopi Susu: 7 | Kopi Susu: 7 | - | {Croissant}: 8; {Kopi Susu, Croissant}: 7 |
| Kopi Susu | 9 | - | - (Pohon Bersyarat Kosong) | - | {Kopi Susu}: 9 |

---

## 8. Daftar Lengkap Frequent Itemset (`results/frequent_itemsets.csv`)

Seluruh **12 Frequent Itemset** hasil penggabungan tahap di atas sama persis dengan **`results/frequent_itemsets.csv`**:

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

---

## 9. Rumus Pembentukan Association Rules

Dari setiap *Frequent Itemset* berukuran $k \ge 2$, dibentuk aturan $A \rightarrow B$:
- 6 buah `2-itemset` $\times 2$ arah $= 12$ aturan.
- 1 buah `3-itemset` (`Kopi Susu, Croissant, Donat`) $\times (2^3 - 2) = 6$ aturan.
- **Total = 18 kandidat Association Rules.**

Rumus metrik evaluasi:

$$\text{Support}(A \rightarrow B) = \frac{\text{Count}(A \cup B)}{12}$$

$$\text{Confidence}(A \rightarrow B) = \frac{\text{Support}(A \cup B)}{\text{Support}(A)} = \frac{\text{Count}(A \cup B)}{\text{Count}(A)}$$

$$\text{Lift}(A \rightarrow B) = \frac{\text{Confidence}(A \rightarrow B)}{\text{Support}(B)}$$

---

## 10. Perhitungan Manual Mendalam: Support, Confidence, dan Lift (`results/association_rules.csv`)

### Contoh Hitung Manual 1 (Aturan 3-Itemset Positif): `Croissant, Donat -> Kopi Susu`
- $\text{Count}(\{\text{Croissant, Donat, Kopi Susu}\}) = 4$ (`T001, T003, T007, T010`)
- $\text{Count}(\{\text{Croissant, Donat}\}) = 4$ (`T001, T003, T007, T010`)
- $\text{Count}(\{\text{Kopi Susu}\}) = 9 \implies \text{Support}(\text{Kopi Susu}) = \dfrac{9}{12} = 0.75$

1. **Support:** $\dfrac{4}{12} = \dfrac{1}{3} \approx \mathbf{0.3333}$
2. **Confidence:** $\dfrac{4/12}{4/12} = \dfrac{4}{4} = \mathbf{1.0}$ ($100\% \ge 60\% \implies \text{Status: }\mathbf{Lolos}$)
3. **Lift:** $\dfrac{1.0}{9/12} = \dfrac{1.0}{0.75} = \dfrac{4}{3} \approx \mathbf{1.3333}$ (`Asosiasi Positif (Lift > 1)`)

---

### Contoh Hitung Manual 2 (Nilai Lift Tertinggi): `Teh -> Donat`
- $\text{Count}(\{\text{Teh, Donat}\}) = 3$ (`T006, T009, T010`), $\text{Count}(\{\text{Teh}\}) = 3$, $\text{Count}(\{\text{Donat}\}) = 7$

1. **Support:** $\dfrac{3}{12} = \mathbf{0.25}$
2. **Confidence:** $\dfrac{3}{3} = \mathbf{1.0}$ ($100\% \ge 60\% \implies \text{Status: }\mathbf{Lolos}$)
3. **Lift:** $\dfrac{1.0}{7/12} = \dfrac{12}{7} \approx \mathbf{1.7143}$ (`Asosiasi Positif (Lift > 1)`)

---

### Contoh Hitung Manual 3 (Kontras Confidence Tinggi tetapi Lift < 1): `Donat -> Kopi Susu`
- $\text{Count}(\{\text{Donat, Kopi Susu}\}) = 5$ (`T001, T003, T007, T010, T012`), $\text{Count}(\{\text{Donat}\}) = 7$, $\text{Count}(\{\text{Kopi Susu}\}) = 9$

1. **Support:** $\dfrac{5}{12} \approx \mathbf{0.4167}$
2. **Confidence:** $\dfrac{5}{7} \approx \mathbf{0.7143}$ ($71{,}43\% \ge 60\% \implies \text{Status: }\mathbf{Lolos}$)
3. **Lift:** $\dfrac{5/7}{9/12} = \dfrac{5}{7} \times \dfrac{4}{3} = \dfrac{20}{21} \approx \mathbf{0.9524}$ (`Asosiasi Negatif (Lift < 1)`)

---

### Tabel Hasil Lengkap 18 Aturan (Sesuai 100% dengan `results/association_rules.csv`)

| Antecedent | Consequent | Pecahan Manual ($\text{Sup}$, $\text{Conf}$, $\text{Lift}$) | Support | Confidence | Lift | Status | Interpretasi_Lift |
|---|---|:---:|---:|---:|---:|---|---|
| Teh | Donat | $3/12,\; 3/3,\; 12/7$ | 0.25 | 1.0 | 1.7143 | Lolos | Asosiasi Positif (Lift > 1) |
| Croissant, Donat | Kopi Susu | $4/12,\; 4/4,\; 4/3$ | 0.3333 | 1.0 | 1.3333 | Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu, Donat | Croissant | $4/12,\; 4/5,\; 6/5$ | 0.3333 | 0.8 | 1.2 | Lolos | Asosiasi Positif (Lift > 1) |
| Croissant | Kopi Susu | $7/12,\; 7/8,\; 7/6$ | 0.5833 | 0.875 | 1.1667 | Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu | Croissant | $7/12,\; 7/9,\; 7/6$ | 0.5833 | 0.7778 | 1.1667 | Lolos | Asosiasi Positif (Lift > 1) |
| Americano | Croissant | $3/12,\; 3/4,\; 9/8$ | 0.25 | 0.75 | 1.125 | Lolos | Asosiasi Positif (Lift > 1) |
| Americano | Kopi Susu | $3/12,\; 3/4,\; 1/1$ | 0.25 | 0.75 | 1.0 | Lolos | Tidak Terdapat Asosiasi Khusus (Lift = 1) |
| Donat | Kopi Susu | $5/12,\; 5/7,\; 20/21$ | 0.4167 | 0.7143 | 0.9524 | Lolos | Asosiasi Negatif (Lift < 1) |
| Donat | Croissant | $4/12,\; 4/7,\; 6/7$ | 0.3333 | 0.5714 | 0.8571 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Donat | Kopi Susu, Croissant | $4/12,\; 4/7,\; 48/49$ | 0.3333 | 0.5714 | 0.9796 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Kopi Susu, Croissant | Donat | $4/12,\; 4/7,\; 48/49$ | 0.3333 | 0.5714 | 0.9796 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Kopi Susu | Donat | $5/12,\; 5/9,\; 20/21$ | 0.4167 | 0.5556 | 0.9524 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Croissant | Donat | $4/12,\; 4/8,\; 6/7$ | 0.3333 | 0.5 | 0.8571 | Tidak Lolos | Asosiasi Negatif (Lift < 1) |
| Croissant | Kopi Susu, Donat | $4/12,\; 4/8,\; 6/5$ | 0.3333 | 0.5 | 1.2 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu | Croissant, Donat | $4/12,\; 4/9,\; 4/3$ | 0.3333 | 0.4444 | 1.3333 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Donat | Teh | $3/12,\; 3/7,\; 12/7$ | 0.25 | 0.4286 | 1.7143 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Croissant | Americano | $3/12,\; 3/8,\; 9/8$ | 0.25 | 0.375 | 1.125 | Tidak Lolos | Asosiasi Positif (Lift > 1) |
| Kopi Susu | Americano | $3/12,\; 3/9,\; 1/1$ | 0.25 | 0.3333 | 1.0 | Tidak Lolos | Tidak Terdapat Asosiasi Khusus (Lift = 1) |
