# Latihan dan Tanya Jawab Dosen (*Questions & Answers*) – FP-Growth CoffeeMatch

Dokumen ini memuat **18 pertanyaan konseptual, matematis, dan aplikatif** yang paling sering ditanyakan dosen pada ujian/presentasi **Association Analysis & Algoritma FP-Growth**, lengkap dengan jawaban akademik yang mengacu langsung pada angka dataset **CoffeeMatch** (`12 transaksi, 6 produk`).

---

### 1. Apa pengertian dari *Association Analysis* (*Association Rule Mining*)?
**Jawaban:**  
*Association Analysis* adalah teknik *data mining* tak terawasi (*unsupervised learning*) yang bertujuan menemukan pola kemunculan bersama (*co-occurrence*), keterkaitan, atau hubungan implikasi "jika–maka" (*if–then rules*) di antara sekumpulan item dalam database transaksi berukuran besar. Dalam konteks ritel dan F&B seperti **CoffeeMatch**, teknik ini dikenal juga sebagai **Market Basket Analysis**, misalnya menemukan bahwa pelanggan yang membeli `Croissant` dan `Donat` cenderung kuat membeli `Kopi Susu` dalam struk yang sama.

---

### 2. Apa perbedaan utama antara *Association Analysis* dan *Classification*?
**Jawaban:**  
Perbedaannya terletak pada jenis pembelajaran, variabel target, dan tujuan keluarannya:
1. **Paradigma Pembelajaran:** *Classification* termasuk *supervised learning* yang membutuhkan kolom label/target yang sudah ditentukan sebelumnya (misalnya memprediksi pelanggan `Churn` atau `Tidak Churn`), sedangkan *Association Analysis* termasuk *unsupervised learning* tanpa satu kolom target tetap.
2. **Arah Prediksi vs Penemuan Pola:** Pada *Classification*, semua fitur memprediksi satu variabel kelas tertentu. Pada *Association Analysis*, produk mana pun (`Kopi Susu`, `Croissant`, `Donat`, `Teh`) dapat berperan sebagai pendahulu (*antecedent*) maupun konsekuen (*consequent*) untuk mengungkap seluruh pola interaksi antarproduk yang memenuhi ambang *Support* dan *Confidence*.

---

### 3. Apa yang dimaksud dengan *Frequent Itemset*?
**Jawaban:**  
*Frequent Itemset* adalah himpunan satu atau lebih produk (*itemset*) yang muncul bersamaan di dalam database transaksi dengan frekuensi kemunculan sama dengan atau melebihi batas **Minimum Support** yang ditetapkan. Pada studi kasus CoffeeMatch (`Minimum Support = 25%` atau minimal `3` dari 12 transaksi), ditemukan **12 Frequent Itemset**: 5 buah *1-itemset* (seperti `{Kopi Susu}` dengan 9 transaksi), 6 buah *2-itemset* (seperti `{Kopi Susu, Croissant}` dengan 7 transaksi), dan 1 buah *3-itemset* (`{Kopi Susu, Croissant, Donat}` dengan 4 transaksi). Sebaliknya, `{Roti Cokelat}` bukan *frequent itemset* karena hanya muncul 2 kali ($< 3$).

---

### 4. Apa perbedaan mendasar antara algoritma *Apriori* dan *FP-Growth*?
**Jawaban:**  
Meskipun keduanya menghasilkan himpunan *Frequent Itemset* yang sama persis untuk nilai *Minimum Support* yang sama, mekanisme kerjanya sangat berbeda:
1. **Pembangkitan Kandidat (*Candidate Generation*):** Apriori menggunakan pendekatan *generate-and-test*—membangkitkan kandidat $C_1, C_2, C_3, \dots$ secara kombinatorial lalu mengujinya satu per satu. **FP-Growth tidak membangkitkan kandidat itemset sama sekali**, melainkan menerapkan pendekatan *divide-and-conquer* (pecah-dan-taklukkan) melalui struktur pohon bersyarat.
2. **Jumlah Pemindaian (*Scan*) Database:** Apriori memindai database berulang kali sebanyak $k$ iterasi (satu *scan* penuh setiap naik ukuran $k$-itemset). **FP-Growth hanya memindai database tepat 2 kali**: *scan* ke-1 untuk menghitung frekuensi 1-item, dan *scan* ke-2 untuk memasukkan transaksi terurut ke dalam **FP-Tree**. Setelah itu seluruh proses *mining* cukup dilakukan di memori pada struktur pohon.

---

### 5. Mengapa algoritma FP-Growth menggunakan struktur data *FP-Tree*?
**Jawaban:**  
*FP-Tree* (*Frequent Pattern Tree*) digunakan untuk **memampatkan (*compress*) seluruh informasi transaksi yang relevan ke dalam memori** tanpa kehilangan informasi frekuensi kemunculan bersama. Pada dataset CoffeeMatch, 9 transaksi berbeda yang semuanya mengandung `Kopi Susu` tidak perlu disimpan sebagai 9 baris terpisah saat penambangan, melainkan digabungkan pada satu simpul `N1 (Kopi Susu : 9)`, dan 7 transaksi yang mengandung `Kopi Susu` + `Croissant` digabung pada jalur `N1 -> N2 (Croissant : 7)`. Kompresi *shared prefix* ini membuat ekstraksi pola jauh lebih cepat dibandingkan memindai tabel transaksi berulang-ulang.

---

### 6. Mengapa transaksi harus diurutkan dari frekuensi global tertinggi ke terendah sebelum dimasukkan ke *FP-Tree*?
**Jawaban:**  
Karena efisiensi kompresi *FP-Tree* bergantung pada penggabungan jalur awalan (*prefix sharing*) yang dimulai dari simpul akar `NULL`. Dua transaksi hanya bisa berbagi simpul apabila memiliki urutan item awal yang sama. Dengan meletakkan item paling populer di urutan terdepan (`Kopi Susu (9) > Croissant (8) > Donat (7) > Americano (4) > Teh (3)`), peluang transaksi berbagi jalur di dekat akar menjadi maksimal. Sebagai contoh, `T002` (`Croissant; Kopi Susu; Americano`) dan `T008` (`Americano; Kopi Susu; Croissant`) pada data mentah diawali item berbeda; setelah diurutkan, keduanya sama-sama menjadi `Kopi Susu; Croissant; Americano` sehingga menyatu sempurna di jalur `N1 -> N2 -> N4`.

---

### 7. Apa fungsi parameter *Minimum Support* dan bagaimana pengaruhnya jika diubah?
**Jawaban:**  
*Minimum Support* berfungsi sebagai penyaring popularitas minimum agar analisis hanya berfokus pada kombinasi produk yang cukup sering terjadi secara statistik dan bernilai bisnis, sekaligus memangkas ruang pencarian berdasarkan sifat *anti-monotone* (jika suatu item tidak *frequent*, seluruh superset-nya pasti tidak *frequent*).
- **Jika Minimum Support dinaikkan** (misalnya dari `25%` menjadi `50%` / 6 transaksi pada CoffeeMatch): item seperti `Americano (4)` dan `Teh (3)` ikut tereliminasi, sehingga hanya pola sangat dominan seperti `{Kopi Susu, Croissant}` (7 transaksi) yang tersisa.
- **Jika Minimum Support diturunkan** (misalnya ke `15%` / 2 transaksi): `Roti Cokelat (2)` ikut masuk ke *FP-Tree*, jumlah cabang pohon bertambah, dan lebih banyak aturan berfrekuensi kecil yang muncul (namun berisiko menangkap kebetulan/noise jika terlalu rendah).

---

### 8. Apa fungsi parameter *Minimum Confidence*?
**Jawaban:**  
*Minimum Confidence* berfungsi menyaring kekuatan implikasi atau tingkat keandalan prediksi dari sebuah aturan asosiasi $A \rightarrow B$. Nilai ini membatasi agar hanya aturan yang memiliki peluang bersyarat $P(B \mid A) \ge \text{min\_conf}$ yang dinyatakan layak (*Lolos*). Pada CoffeeMatch dengan `Minimum Confidence = 60%`, dari 18 kandidat aturan tersaring 8 aturan yang lolos (misalnya `{Americano} -> {Croissant}` dengan Confidence `75%` lolos, sedangkan arah sebaliknya `{Croissant} -> {Americano}` dengan Confidence `37,5%` tidak lolos).

---

### 9. Apa fungsi *Header Table* dan *Node-Link* pada *FP-Tree*?
**Jawaban:**  
Sebuah item yang sama dapat muncul di beberapa cabang berbeda pada *FP-Tree* apabila transaksi pendahulunya berbeda. *Header Table* menyimpan daftar seluruh *frequent item* beserta pointer awal menuju kemunculan pertama item tersebut di pohon, sedangkan **Node-Link** adalah pointer berantai (*linked list*) yang menghubungkan seluruh simpul bernama item sama lintas cabang. Contohnya pada CoffeeMatch, `Donat` tersebar di 3 cabang berbeda: `N3(4)` di bawah `Croissant`, `N7(2)` langsung di bawah `NULL`, dan `N11(1)` langsung di bawah `Kopi Susu`. Berkat *Node-Link* (`N3 -> N7 -> N11`), algoritma dapat menemukan seluruh jalur pendahulu `Donat` secara instan tanpa harus menelusuri ulang seluruh pohon.

---

### 10. Apa yang dimaksud dengan *Conditional Pattern Base*?
**Jawaban:**  
*Conditional Pattern Base* (CPB) dari suatu item *suffix* $X$ adalah kumpulan seluruh jalur awalan (*prefix paths*) yang mengarah ke simpul-simpul $X$ di dalam *FP-Tree*, di mana frekuensi setiap jalur ditetapkan sebesar nilai *counter* pada simpul $X$ ujung jalur tersebut. CPB merepresentasikan "sub-database transaksi bersyarat dengan syarat transaksi tersebut memuat item $X$". Misalnya pada CoffeeMatch, CPB untuk suffix `Teh` terdiri atas dua jalur: `[Donat] : 2` (dari node `N8`) dan `[Kopi Susu -> Croissant -> Donat] : 1` (dari node `N9`).

---

### 11. Apa itu *Conditional FP-Tree* dan mengapa diperlukan penambangan rekursif di dalamnya?
**Jawaban:**  
*Conditional FP-Tree* adalah pohon *FP-Tree* mini yang dibangun khusus dari *Conditional Pattern Base* suatu *suffix item* setelah menjumlahkan frekuensi item di CPB dan membuang item yang frekuensinya di bawah *Minimum Support Count*.  
Penambangan rekursif wajib dilakukan karena **dua item yang sama-sama lolos frekuensi total di CPB belum tentu muncul bersama dalam jumlah yang cukup**. Bukti nyatanya ada pada suffix **`Americano`** di CoffeeMatch: di CPB `Americano`, `Kopi Susu` memiliki total frekuensi `3` (lolos) dan `Croissant` juga memiliki total frekuensi `3` (lolos). Namun *Conditional FP-Tree*-nya bercabang (`NULL -> Kopi Susu:3 -> Croissant:2` dan `NULL -> Croissant:1`). Saat ditambang rekursif, pasangan `{Kopi Susu, Americano}: 3` dan `{Croissant, Americano}: 3` terbukti *frequent*, sedangkan kombinasi ketiganya `{Kopi Susu, Croissant, Americano}` hanya bernilai `2 < 3` sehingga gugur. Tanpa *Conditional FP-Tree*, kita bisa keliru menganggap 3-itemset tersebut *frequent*.

---

### 12. Bagaimana cara menghitung nilai *Support* suatu itemset maupun aturan asosiasi?
**Jawaban:**  
Nilai *Support* dihitung dengan membagi jumlah transaksi yang memuat seluruh item dalam gabungan himpunan tersebut terhadap total seluruh transaksi ($N$):
$$\text{Support}(A \rightarrow B) = \text{Support}(A \cup B) = \frac{\text{Count}(A \cup B)}{N}$$
Contoh pada CoffeeMatch untuk `{Croissant, Donat} -> {Kopi Susu}`: ketiga produk muncul bersama pada 4 transaksi (`T001, T003, T007, T010`) dari total $N = 12$ transaksi, sehingga $\text{Support} = \frac{4}{12} = 0{,}3333$ ($33{,}33\%$). Perhatikan bahwa $\text{Support}(A \rightarrow B)$ selalu simetris ($\text{Support}(A \rightarrow B) = \text{Support}(B \rightarrow A)$).

---

### 13. Bagaimana cara menghitung nilai *Confidence* dan mengapa nilainya tidak simetris?
**Jawaban:**  
*Confidence* aturan $A \rightarrow B$ adalah perbandingan antara *Support* gabungan $A \cup B$ dengan *Support* pendahulunya ($A$):
$$\text{Confidence}(A \rightarrow B) = \frac{\text{Support}(A \cup B)}{\text{Support}(A)} = \frac{\text{Count}(A \cup B)}{\text{Count}(A)}$$
Nilainya **tidak simetris** karena penyebutnya bergantung pada frekuensi *Antecedent* ($A$). Contoh nyata di CoffeeMatch pada pasangan `{Donat, Teh}` ($\text{Count} = 3$):
- $\text{Confidence}(\text{Teh} \rightarrow \text{Donat}) = \frac{3}{3} = 100\%$ (**Lolos**, setiap pembeli Teh pasti membeli Donat).
- $\text{Confidence}(\text{Donat} \rightarrow \text{Teh}) = \frac{3}{7} = 42{,}86\%$ (**Tidak Lolos**, karena dari 7 pembeli Donat, 4 orang lainnya membeli Kopi Susu).

---

### 14. Bagaimana cara menghitung dan menginterpretasikan nilai *Lift*?
**Jawaban:**  
*Lift* dihitung dengan membagi *Confidence* aturan $A \rightarrow B$ terhadap peluang dasar (*Support*) konsekuen $B$:
$$\text{Lift}(A \rightarrow B) = \frac{\text{Confidence}(A \rightarrow B)}{\text{Support}(B)}$$
Interpretasinya terbagi menjadi tiga kategori yang **ketiganya muncul nyata pada dataset CoffeeMatch**:
1. **$\text{Lift} > 1$ (Asosiasi Positif):** Pembelian $A$ meningkatkan peluang pembelian $B$. Contoh: `{Teh} -> {Donat}` memiliki $\text{Lift} = \frac{1{,}0000}{7/12} = 1{,}7143$ (peluang membeli Donat naik 1,71 kali lipat saat membeli Teh).
2. **$\text{Lift} = 1$ (Independen / Tidak Ada Asosiasi Khusus):** Pembelian $A$ tidak memengaruhi peluang pembelian $B$. Contoh: `{Americano} -> {Kopi Susu}` memiliki $\text{Confidence} = 75\%$ dan $\text{Support}(\text{Kopi Susu}) = 75\%$, sehingga $\text{Lift} = \frac{0{,}75}{0{,}75} = 1{,}0000$.
3. **$\text{Lift} < 1$ (Asosiasi Negatif):** Pembelian $A$ justru menurunkan peluang pembelian $B$ dibanding rata-rata populasi. Contoh: `{Donat} -> {Kopi Susu}` memiliki $\text{Lift} = \frac{5/7}{9/12} = 0{,}9524 < 1$.

---

### 15. Mengapa *Confidence* yang tinggi tidak selalu berarti asosiasi positif? Tunjukkan buktinya pada dataset CoffeeMatch!
**Jawaban:**  
Karena rumus $\text{Confidence}(A \rightarrow B) = P(B \mid A)$ sama sekali tidak memperhitungkan seberapa populer produk $B$ secara umum ($P(B)$). Apabila produk $B$ memang sudah dibeli oleh hampir semua pelanggan, maka aturan apa pun yang menuju $B$ akan otomatis terlihat memiliki *Confidence* tinggi meskipun $A$ dan $B$ sebenarnya saling bersaing atau tidak berhubungan.  
Bukti nyatanya di CoffeeMatch adalah aturan **`{Donat} -> {Kopi Susu}`**:
- *Confidence*-nya mencapai **`71,43%`** ($5/7$), melampaui syarat Minimum Confidence `60%`.
- Namun `Kopi Susu` secara umum memang sudah dibeli pada **`75,00%`** ($9/12$) seluruh transaksi! Artinya, ketika pelanggan membeli `Donat`, kemungkinan mereka membeli `Kopi Susu` justru **turun** dari $75{,}00\%$ menjadi $71{,}43\%$ ($\text{Lift} = 0{,}9524 < 1$). Oleh karena itu, evaluasi bisnis wajib mensyaratkan $\text{Confidence} \ge \text{min\_conf}$ **dan** $\text{Lift} > 1$.

---

### 16. Apa perbedaan antara *Frequent Itemset* dan *Association Rules*?
**Jawaban:**  
- **Frequent Itemset** adalah himpunan produk tanpa arah yang hanya mengukur frekuensi kemunculan bersama di atas *Minimum Support*, contohnya `{Kopi Susu, Croissant}` muncul di $58{,}33\%$ transaksi.
- **Association Rules** adalah pernyataan implikasi berarah $A \rightarrow B$ yang diturunkan dari *Frequent Itemset* (berukuran $k \ge 2$) untuk mengukur probabilitas bersyarat (*Confidence*) dan daya ungkit (*Lift*), contohnya `{Croissant} -> {Kopi Susu}` ($\text{Confidence} = 87{,}50\%$) berbeda maknanya bagi kasir dengan `{Kopi Susu} -> {Croissant}` ($\text{Confidence} = 77{,}78\%$).

---

### 17. Apa kelebihan dan keterbatasan utama algoritma *FP-Growth*?
**Jawaban:**  
- **Kelebihan:**
  1. Hanya membutuhkan **2 kali pembacaan database** (*I/O efficient*).
  2. **Tidak membangkitkan kandidat itemset** (*no candidate generation*), sehingga jauh lebih cepat daripada Apriori terutama ketika banyak pola panjang atau *Minimum Support* rendah.
  3. Memampatkan transaksi yang memiliki kemiripan *prefix* ke dalam struktur pohon yang ringkas.
- **Keterbatasan:**
  1. Pada dataset yang sangat besar namun sangat jarang/beragam (*extremely sparse dataset* di mana transaksi jarang berbagi *prefix*), ukuran *FP-Tree* beserta pointer-nya dapat memakan RAM cukup besar.
  2. Struktur algoritmanya (pointer *parent-child*, *Header Table*, *Node-Link*, dan rekursi pohon bersyarat) lebih kompleks diimplementasikan dari nol dibandingkan Apriori.
  3. Versi standarnya hanya memproses data biner (ada/tidak ada item), belum memperhitungkan jumlah unit barang maupun nilai profit per item.

---

### 18. Bagaimana hasil analisis FP-Growth ini dimanfaatkan secara nyata oleh pemilik bisnis CoffeeMatch?
**Jawaban:**  
Hasil analisis diterjemahkan menjadi 4 aksi operasional berbasis data:
1. **Perancangan Paket Menu (*Product Bundling*):** Membuat paket unggulan *Morning Signature* (`Kopi Susu + Croissant`, Support `58,33%`, Lift `1,17`) dan paket *Trio Hemat* (`Kopi Susu + Croissant + Donat`, Support `33,33%`, Lift `1,33` & `1,20`) untuk menaikkan nilai rata-rata transaksi (*Average Order Value*).
2. **Rekomendasi Kasir / Sistem POS (*Cross-Selling*):** Memberi instruksi otomatis pada kasir untuk menawarkan `Donat` setiap kali pelanggan memesan `Teh` (`{Teh} -> {Donat}`, Confidence `100%`, Lift `1,71`) dan menawarkan `Croissant` saat pelanggan memesan `Americano` (`Confidence 75%`, Lift `1,125`).
3. **Efisiensi Anggaran Promosi:** Menghindari pemberian diskon *bundling* yang sia-sia pada pasangan ber-Lift $\le 1$ seperti `Americano + Kopi Susu` (`Lift = 1,00`) atau pendorong `Donat -> Kopi Susu` (`Lift = 0,95`).
4. **Evaluasi Katalog & Penataan Etalase:** Meletakkan `Croissant` dan `Donat` tepat di dekat mesin kasir/kopi, serta mengevaluasi ulang strategi pemasaran `Roti Cokelat` yang baru mencapai Support `16,67%`.
