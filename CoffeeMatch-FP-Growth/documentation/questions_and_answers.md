# Latihan dan Tanya Jawab Dosen (*Questions & Answers*) – FP-Growth CoffeeMatch

Dokumen ini berisi **18 pertanyaan yang sering diajukan dosen** beserta jawabannya untuk membantu penguasaan konsep **Association Analysis** dan algoritma **FP-Growth**. Seluruh angka, nama kolom, dan contoh kasus pada jawaban ini selaras penuh dengan isi file hasil di folder `results/`.

---

### 1. Apa pengertian dari *Association Analysis* (*Association Rule Mining*)?
**Jawaban:**  
*Association Analysis* adalah metode *data mining* tak terawasi (*unsupervised learning*) untuk menemukan pola kemunculan bersama (*co-occurrence patterns*) dan aturan hubungan implikasi "jika–maka" ($A \rightarrow B$) antaritem di dalam database transaksi. Pada studi kasus **CoffeeMatch**, metode ini digunakan untuk menganalisis keranjang belanja (*Market Basket Analysis*) dari 12 transaksi pada `data/transactions.csv` guna menemukan produk minuman dan makanan ringan yang sering dibeli bersamaan.

---

### 2. Apa perbedaan utama antara *Association Analysis* dan *Classification*?
**Jawaban:**  
1. **Jenis Pembelajaran & Label Target:** *Classification* merupakan *supervised learning* yang wajib memiliki satu kolom label/target tertentu untuk diprediksi, sedangkan *Association Analysis* merupakan *unsupervised learning* yang tidak memiliki satu label target tunggal.
2. **Bentuk Keluaran:** *Classification* menghasilkan model pengelompokan kelas untuk data baru, sedangkan *Association Analysis* menghasilkan daftar **Frequent Itemset** (`results/frequent_itemsets.csv`) dan banyak **Association Rules** (`results/association_rules.csv`) di mana produk mana pun dapat berada di sisi kiri (*Antecedent*) maupun sisi kanan (*Consequent*).

---

### 3. Apa pengertian dari *Frequent Itemset*?
**Jawaban:**  
*Frequent Itemset* adalah kumpulan satu atau lebih produk yang muncul bersama dalam transaksi dengan frekuensi sekurang-kurangnya sama dengan batas **Minimum Support**. Pada `results/frequent_itemsets.csv` (dengan `Minimum Support = 0.25` atau minimal `3` dari 12 transaksi), ditemukan **12 Frequent Itemset** yang terbagi atas:
- **5 buah `1-itemset`:** `Kopi Susu` (`9`, Support `0.75`), `Croissant` (`8`, Support `0.6667`), `Donat` (`7`, Support `0.5833`), `Americano` (`4`, Support `0.3333`), dan `Teh` (`3`, Support `0.25`).
- **6 buah `2-itemset`:** misalnya `Kopi Susu, Croissant` (`7`, Support `0.5833`) dan `Donat, Teh` (`3`, Support `0.25`).
- **1 buah `3-itemset`:** `Kopi Susu, Croissant, Donat` (`4`, Support `0.3333`).

---

### 4. Apa perbedaan algoritma *Apriori* dan *FP-Growth*?
**Jawaban:**  
1. **Pembangkitan Kandidat:** Apriori membangkitkan kandidat kombinasi itemset ($C_1, C_2, C_3, \dots$) secara berulang (*generate-and-test*), sedangkan **FP-Growth tidak melakukan pembangkitan kandidat** melainkan mengekstrak pola secara *divide-and-conquer* dari pohon bersyarat.
2. **Pemindaian Database:** Apriori memindai database berulang kali pada setiap ukuran $k$-itemset. **FP-Growth hanya membaca dataset 2 kali**: pemindaian pertama menghasilkan frekuensi item (`results/item_frequencies.csv`), dan pemindaian kedua memasukkan transaksi terurut (`results/sorted_transactions.csv`) ke dalam struktur **FP-Tree** (`results/fp_tree_structure.json`).

---

### 5. Mengapa FP-Growth menggunakan struktur *FP-Tree*?
**Jawaban:**  
*FP-Tree* digunakan untuk memampatkan (*compress*) transaksi ke dalam memori dengan cara menggabungkan jalur awalan (*shared prefix*) yang sama sehingga penambangan pola tidak perlu lagi membaca file transaksi mentah berulang kali. Pada `results/fp_tree.png` dan `results/fp_tree_structure.json`, ke-12 transaksi CoffeeMatch berhasil dimampatkan menjadi hanya **12 simpul** (`N0` sebagai `NULL` dan `N1` s.d. `N11`), di mana 9 transaksi yang memuat `Kopi Susu` menyatu pada simpul `N1 (Kopi Susu : 9)`.

---

### 6. Mengapa transaksi perlu diurutkan sebelum pembentukan *FP-Tree*?
**Jawaban:**  
Pengurutan transaksi berdasarkan frekuensi global dari tertinggi ke terendah (`Kopi Susu (9) > Croissant (8) > Donat (7) > Americano (4) > Teh (3)`) bertujuan memaksimalkan penggabungan jalur *prefix* di dekat simpul akar `NULL`. Sebagaimana terlihat pada `results/sorted_transactions.csv`, sebelum diurutkan `T002` tertulis `Croissant; Kopi Susu; Americano` dan `T008` tertulis `Americano; Kopi Susu; Croissant`. Setelah diurutkan, keduanya sama-sama menjadi `Kopi Susu; Croissant; Americano` sehingga menyatu sempurna pada jalur `N1 -> N2 -> N4` tanpa membuat cabang ganda.

---

### 7. Apa fungsi *Minimum Support* dan apa dampaknya jika nilainya diubah pada `config/config.json`?
**Jawaban:**  
*Minimum Support* menyaring agar hanya item dan kombinasi produk yang cukup sering muncul secara bisnis yang diproses. Berdasarkan prinsip *anti-monotone*, item yang tidak lolos *Minimum Support* tidak mungkin membentuk kombinasi *frequent* yang lebih besar. Pada `results/item_frequencies.csv`, `Roti Cokelat` hanya memiliki `Frekuensi = 2` (`Support = 0.1667 < 0.25`) sehingga berstatus `Tidak Lolos` dan langsung dieliminasi pada kolom `Item_Dieliminasi` di `results/sorted_transactions.csv`. Jika `min_support` dinaikkan (misalnya ke `0.50`), jumlah *frequent itemset* menyusut tajam; jika diturunkan (misalnya ke `0.15`), `Roti Cokelat` ikut masuk ke *FP-Tree* dan pohon menjadi lebih besar.

---

### 8. Apa fungsi *Minimum Confidence*?
**Jawaban:**  
*Minimum Confidence* mengukur batas minimum peluang bersyarat $P(B \mid A)$ agar suatu aturan asosiasi $A \rightarrow B$ dinyatakan cukup kuat atau andal (`Status = Lolos`). Pada `results/association_rules.csv` dengan `Minimum Confidence = 0.60` (60%), dari 18 kandidat aturan terdapat **8 aturan berstatus `Lolos`** (seperti `Americano -> Croissant` dengan `Confidence = 0.75`) dan **10 aturan berstatus `Tidak Lolos`** (seperti kebalikannya `Croissant -> Americano` yang hanya memiliki `Confidence = 0.375`).

---

### 9. Apa peran *Header Table* dan *Node-Link* pada *FP-Tree*?
**Jawaban:**  
Item yang sama dapat berada di lebih dari satu cabang *FP-Tree* jika didahului item yang berbeda. *Header Table* menyimpan total frekuensi item dan pointer awal ke simpul pertamanya, sedangkan *Node-Link* menghubungkan simpul tersebut ke simpul item yang sama di cabang lain. Pada `results/fp_tree_structure.json`, contohnya `Donat` (`total_count = 7`) terhubung melalui rantai `N3(4) -> N7(2) -> N11(1)`, dan `Americano` (`total_count = 4`) terhubung melalui `N4(2) -> N6(1) -> N10(1)`. Rantai ini membuat pencarian jalur prefix setiap item berlangsung cepat tanpa menelusuri seluruh pohon.

---

### 10. Apa itu *Conditional Pattern Base*?
**Jawaban:**  
*Conditional Pattern Base* (CPB) suatu *suffix item* adalah himpunan seluruh jalur pendahulu (*prefix path*) dari akar `NULL` menuju setiap simpul *suffix item* tersebut di dalam *FP-Tree*, beserta frekuensi yang mengikuti nilai *counter* simpul *suffix*-nya. Sesuai `results/conditional_pattern_base.csv`, untuk `Suffix Item = Teh`, terdapat dua jalur prefix: `Donat` (`Frequency = 2`, dari `N8`) dan `Kopi Susu -> Croissant -> Donat` (`Frequency = 1`, dari `N9`). Adapun `Kopi Susu` berada tepat di bawah `NULL` sehingga tercatat `(Kosong / Langsung dari NULL)` dengan `Frequency = 0`.

---

### 11. Apa itu *Conditional FP-Tree* dan mengapa pohon bersyarat perlu ditambang secara rekursif?
**Jawaban:**  
*Conditional FP-Tree* adalah pohon *FP-Tree* bersyarat yang dibentuk dari *Conditional Pattern Base* setelah menjumlahkan frekuensi item di prefix dan menyaring item yang frekuensinya `< Minimum Support Count` (`3`).  
Rekursi pada *Conditional FP-Tree* sangat penting sebagaimana dibuktikan pada file `results/conditional_trees/conditional_tree_americano.png` (dan `.json`): di CPB `Americano`, `Kopi Susu` berjumlah `3` dan `Croissant` berjumlah `3` (keduanya lolos `>= 3`). Namun pohon bersyaratnya bercabang menjadi `N0 -> N1[Kopi Susu: 3] -> N2[Croissant: 2]` dan `N0 -> N3[Croissant: 1]`. Hasilnya, pasangan 2-item `{Kopi Susu, Americano}: 3` dan `{Croissant, Americano}: 3` lolos, tetapi sub-prefix di atas `Croissant` hanya memiliki `Kopi Susu: 2` (`< 3`), sehingga 3-itemset `{Kopi Susu, Croissant, Americano}` terbukti tidak *frequent*.

---

### 12. Bagaimana rumus dan contoh perhitungan *Support* pada dataset CoffeeMatch?
**Jawaban:**  
$$\text{Support}(A \rightarrow B) = \frac{\text{Count}(A \cup B)}{N}$$
Contoh pada aturan `Croissant, Donat -> Kopi Susu` di `results/association_rules.csv`: ketiga produk muncul bersama pada 4 transaksi (`T001, T003, T007, T010`) dari $N = 12$ transaksi, sehingga $\text{Support} = \frac{4}{12} \approx \mathbf{0.3333}$ ($33{,}33\%$).

---

### 13. Bagaimana rumus dan contoh perhitungan *Confidence* pada dataset CoffeeMatch?
**Jawaban:**  
$$\text{Confidence}(A \rightarrow B) = \frac{\text{Support}(A \cup B)}{\text{Support}(A)} = \frac{\text{Count}(A \cup B)}{\text{Count}(A)}$$
Contoh pada `Kopi Susu, Donat -> Croissant` di `results/association_rules.csv`: `Kopi Susu, Donat, Croissant` muncul bersama `4` kali, sedangkan `Kopi Susu, Donat` muncul `5` kali (lihat `results/frequent_itemsets.csv`). Maka $\text{Confidence} = \frac{4}{5} = \mathbf{0.8}$ ($80\% \ge 60\%$, sehingga berstatus `Lolos`).

---

### 14. Bagaimana cara menginterpretasikan nilai *Lift* pada `results/association_rules.csv`?
**Jawaban:**  
Rumusnya adalah $\text{Lift}(A \rightarrow B) = \dfrac{\text{Confidence}(A \rightarrow B)}{\text{Support}(B)}$. Pada kolom `Interpretasi_Lift` di `results/association_rules.csv`, terdapat tiga kategori yang semuanya terwakili oleh data CoffeeMatch:
1. **`Asosiasi Positif (Lift > 1)`:** Pembelian $A$ meningkatkan peluang pembelian $B$. Contoh: `Teh -> Donat` memiliki `Confidence = 1.0` dan `Support(Donat) = 7/12`, sehingga $\text{Lift} = \frac{12}{7} \approx \mathbf{1.7143}$.
2. **`Tidak Terdapat Asosiasi Khusus (Lift = 1)`:** Pembelian $A$ dan $B$ saling independen. Contoh: `Americano -> Kopi Susu` memiliki `Confidence = 0.75` dan `Support(Kopi Susu) = 0.75`, sehingga $\text{Lift} = \frac{0.75}{0.75} = \mathbf{1.0}$.
3. **`Asosiasi Negatif (Lift < 1)`:** Pembelian $A$ menurunkan peluang pembelian $B$ dibanding rata-rata populasi. Contoh: `Donat -> Kopi Susu` memiliki $\text{Lift} = \frac{5/7}{9/12} = \frac{20}{21} \approx \mathbf{0.9524}$.

---

### 15. Mengapa kita tidak boleh menganggap *Confidence* tinggi selalu berarti asosiasi positif?
**Jawaban:**  
Karena *Confidence* tidak memperhitungkan popularitas dasar (*baseline support*) dari produk *Consequent* ($B$). Pada `results/association_rules.csv`, aturan **`Donat -> Kopi Susu`** memiliki `Confidence = 0.7143` ($71{,}43\%$) sehingga berstatus **`Lolos`** Minimum Confidence 60%. Namun karena `Kopi Susu` secara umum sudah dibeli di `0.75` ($75\%$) seluruh transaksi, pembeli `Donat` sebenarnya memiliki kecenderungan lebih rendah membeli `Kopi Susu` dibanding rata-rata pelanggan (`Lift = 0.9524 < 1`). Jika bisnis hanya melihat *Confidence* tanpa *Lift*, bisnis bisa salah sasaran dalam memberikan diskon promosi.

---

### 16. Apa perbedaan antara *Frequent Itemset* (`results/frequent_itemsets.csv`) dan *Association Rules* (`results/association_rules.csv`)?
**Jawaban:**  
*Frequent Itemset* pada `results/frequent_itemsets.csv` hanya mengukur seberapa sering sekumpulan item dibeli bersama (`Frequency` dan `Support`) tanpa arah kausal/implikasi, misalnya `Donat, Teh` memiliki `Support = 0.25`. Sebaliknya, *Association Rules* pada `results/association_rules.csv` memecah itemset tersebut menjadi aturan berarah `Antecedent -> Consequent` yang dievaluasi dengan `Confidence` dan `Lift`, sehingga terlihat bahwa `Teh -> Donat` sangat kuat (`Confidence = 1.0`, `Lolos`), sementara arah sebaliknya `Donat -> Teh` lemah (`Confidence = 0.4286`, `Tidak Lolos`).

---

### 17. Apa kelebihan dan keterbatasan algoritma *FP-Growth*?
**Jawaban:**  
- **Kelebihan:** Hanya membutuhkan 2 kali pembacaan dataset, tidak membangkitkan kandidat itemset secara kombinatorial, dan memampatkan transaksi berawalan sama ke dalam *FP-Tree* sehingga jauh lebih efisien daripada Apriori.
- **Keterbatasan:** Implementasi struktur pointer *FP-Tree* dan rekursi *Conditional FP-Tree* lebih kompleks dibandingkan Apriori; pada dataset raksasa yang sangat menyebar (*sparse*) pohon dapat memakan memori besar; serta algoritma standar hanya membaca kehadiran biner `1`/`0` (`results/preprocessed_transactions.csv`) tanpa memperhitungkan kuantitas unit maupun margin keuntungan per item.

---

### 18. Bagaimana hasil analisis pada folder `results/` dimanfaatkan untuk keputusan bisnis CoffeeMatch?
**Jawaban:**  
Manajemen CoffeeMatch mengambil keputusan dari 6 aturan di `results/association_rules.csv` yang berstatus **`Lolos`** sekaligus **`Asosiasi Positif (Lift > 1)`**:
1. **Paket Menu Utama (`Kopi Susu + Croissant`):** Didukung `Support = 0.5833` dan `Lift = 1.1667` dua arah.
2. **Rekomendasi *Cross-Selling* Kasir Non-Kopi (`Teh -> Donat`):** Didukung `Confidence = 1.0` dan `Lift = 1.7143` (kasir langsung menawarkan `Donat` saat pelanggan membeli `Teh`).
3. **Paket Bundling Trio (`Kopi Susu + Croissant + Donat`):** Didukung `3-itemset` (`Support = 0.3333`) serta aturan `Croissant, Donat -> Kopi Susu` (`Lift = 1.3333`) dan `Kopi Susu, Donat -> Croissant` (`Lift = 1.2`).
4. **Promo Sarapan Kopi Hitam (`Americano -> Croissant`):** Didukung `Confidence = 0.75` dan `Lift = 1.125`.
5. **Penghematan Biaya Diskon:** Tidak memberi diskon *bundling* pada pasangan ber-`Lift <= 1` (`Americano -> Kopi Susu` dengan `Lift = 1.0` dan `Donat -> Kopi Susu` dengan `Lift = 0.9524`).
