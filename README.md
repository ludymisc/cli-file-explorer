# CLI Virtual File Explorer

Proyek akhir mata kuliah Algoritma dan Struktur Data.

File explorer in-memory berbasis command line, ditulis dengan Python. Program tidak pernah membaca atau mengubah file asli di komputer; semua folder, file, dan link hanya ada di memori selama program berjalan.

## Anggota Kelompok

- Darren Chandra Wijaya (1519625019)
- Zaky Aditya Susanto (1519625023)

## Struktur Data yang Digunakan

Implementasi menggunakan empat struktur data yang dibuat sendiri, tanpa memakai built-in map, tree, atau graph library.

| Struktur data | Penggunaan dalam proyek |
|---|---|
| Hash Table | Menyimpan pemetaan `full path` ke node. Menggunakan *separate chaining* untuk menangani collision dan menggandakan kapasitas ketika *load factor* lebih dari `0.75`. |
| Binary Search Tree (BST) | Setiap folder memiliki BST untuk menyimpan isi folder berdasarkan nama. Traversal *in-order* digunakan agar hasil `ls` terurut berdasarkan nama. |
| B-Tree | Menjadi indeks global ukuran file dengan key `(size, node ID)`. Order dapat diatur saat program dijalankan dan pencarian rentang dilakukan secara inklusif. Penghapusan menggunakan *lazy deletion* (penanda terhapus). |
| Directed Graph | Menyimpan hubungan containment antara folder dan isinya, serta hubungan symbolic link ke target. Traversal dapat mengikuti link dan mendeteksi cycle maupun broken link. |

## Struktur Repository

```text
cli-file-explorer/
├── README.md
└── explorer/
    ├── __init__.py
    ├── __main__.py
    ├── cli.py
    ├── experiments.py
    ├── core/
    │   ├── __init__.py
    │   ├── errors.py
    │   ├── node.py
    │   └── vfs.py
    ├── ds/
    │   ├── __init__.py
    │   ├── bst.py
    │   ├── btree.py
    │   ├── graph.py
    │   └── hashTable.py
    └── tests/
        ├── __init__.py
        ├── test_bst.py
        ├── test_btree.py
        ├── test_graph.py
        ├── test_hashTable.py
        └── test_vfs.py
```

Keterangan singkat: `cli.py` menangani input perintah; `core/vfs.py` mengintegrasikan virtual file system dan index; `ds/` berisi implementasi struktur data; `experiments.py` menjalankan pengukuran; dan `tests/` berisi unit test. 

## Fitur dan Perintah CLI

| Perintah | Fungsi |
|---|---|
| `mkdir <name>` | Membuat folder baru. Nama yang sudah digunakan pada folder yang sama ditolak. |
| `touch <name> --size <n>` | Membuat file dengan ukuran `n`. Jika `--size` tidak diberikan, ukuran file adalah `0`. |
| `cd <path>` | Berpindah ke folder berdasarkan path absolut atau relatif. Mendukung `/`, `.` dan `..`. |
| `ls [path]` | Menampilkan isi folder berdasarkan urutan nama. Tanpa argumen, menampilkan folder saat ini. |
| `stat <path>` | Menampilkan informasi node, seperti path, nama, tipe, ID, dan ukuran file. Lookup dilakukan melalui hash table. |
| `ln <target> <name>` | Membuat symbolic link bernama `name` yang menunjuk ke `target`. |
| `tree [path] [--follow-links]` | Menampilkan struktur folder. Opsi `--follow-links` mengikuti symbolic link; cycle tidak ditelusuri tanpa batas. |
| `find --size <min>..<max>` | Mencari file dengan ukuran dalam rentang inklusif menggunakan B-Tree. |
| `rm <name>` | Menghapus file atau symbolic link dan memperbarui index terkait. Folder tidak dapat dihapus dengan perintah ini. |
| `pwd` | Menampilkan path folder saat ini. |
| `info` | Menampilkan jumlah dan kapasitas hash table, order B-Tree, serta jumlah item dan tinggi BST pada folder saat ini. |
| `help` | Menampilkan daftar perintah. |
| `exit` / `quit` | Mengakhiri program. |

Nama yang mengandung spasi dapat ditulis menggunakan tanda kutip, misalnya `touch "catatan kuliah.txt" --size 120`.

## Cara Menjalankan

### 1. Persiapan

Pastikan Python 3 sudah terpasang. Proyek ini menggunakan modul bawaan Python sehingga tidak memerlukan instalasi library tambahan.

Buka terminal pada folder utama repository, yaitu folder yang berisi `README.md` dan direktori `explorer/`.

### 2. Menjalankan CLI

Jalankan perintah berikut:

```bash
python -m explorer.cli
```

Untuk mengatur order B-Tree, gunakan opsi `--order`. Nilai minimal order adalah `3`.

```bash
python -m explorer.cli --order 16
```

### 3. Menjalankan perintah dari file teks

Buat file teks, misalnya `commands.txt`, pada folder utama repository. Isi file tersebut dengan satu perintah pada setiap baris, contohnya:

```text
mkdir dokumen
cd dokumen
touch tugas.txt --size 250
ls
stat tugas.txt
find --size 100..300
cd /
tree
```

Jalankan file perintah tersebut dengan:

```bash
python -m explorer.cli --script commands.txt
```

Order B-Tree juga dapat ditentukan saat menjalankan script:

```bash
python -m explorer.cli --order 16 --script commands.txt
```

## Contoh Penggunaan Langsung

Setelah CLI berjalan, masukkan perintah berikut satu per satu:

```text
mkdir dokumen
cd dokumen
touch catatan.txt --size 100
touch tugas.pdf --size 450
ls
stat tugas.pdf
find --size 100..500
pwd
cd /
tree
```

Contoh tersebut membuat satu folder dan dua file virtual, menampilkan daftar file, melihat informasi file, mencari file berdasarkan rentang ukuran, serta menampilkan struktur folder.

## Menjalankan Unit Test

Dari folder utama repository, jalankan:

```bash
python -m unittest discover -s explorer/tests -v
```

Unit test mencakup operasi hash table, BST, B-Tree, directed graph, integrasi virtual file system, dan beberapa perintah CLI.

## Menjalankan Eksperimen

File `explorer/experiments.py` berisi eksperimen yang sesuai dengan bagian eksperimen pada ketentuan tugas. Jalankan dari folder utama repository:

```bash
python -m explorer.experiments
```

Eksperimen yang dilakukan:

1. BST: memasukkan 1.000 nama secara terurut dan secara acak. Hasil yang dibandingkan meliputi tinggi BST serta jumlah node yang dikunjungi saat pencarian. Pengujian urutan acak menggunakan 10 percobaan.
2. B-Tree: menjalankan pencarian ukuran file dengan order `3`, `16`, dan `128`. Eksperimen menggunakan 1.000 dan 10.000 file, lalu membandingkan jumlah node yang dikunjungi pada beberapa lebar rentang pencarian.

Hasil pengukuran ditampilkan di terminal.

## Desain

Setiap node (folder, file, link) disimpan sebagai objek `FSNode` dengan ID unik yang bertambah satu per node. Empat struktur data menyimpan sudut pandang yang berbeda atas node yang sama:

| Struktur data | Kegunaan di program | Key |
|---|---|---|
| Hash table (chaining) | Memetakan full path ke node. Dipakai `stat`, `cd`, `ls`, `rm`, dan pencarian target link. | full path (string) |
| BST (satu per folder) | Menyimpan isi folder terurut berdasarkan nama. Dipakai `ls`, pemeriksaan nama duplikat, dan `rm`. | nama (string) |
| B-tree (order konfigurasi) | Index global ukuran file untuk `find --size`. | `(size, node ID)` |
| Directed graph | Edge *containment* (folder -> isi) dan edge *symlink* (link -> target). Dipakai `tree` dan penentuan status link. | node ID |

### Hash table (`explorer/ds/hashTable.py`)

- Bucket berupa list; setiap bucket menyimpan pasangan `[key, value]` (separate chaining).
- Fungsi hash bergaya DJB2 (`h = h * 33 + ord(c)`, nilai awal 5381, lalu `% capacity`).
- Kapasitas awal 16. Setelah insert, jika `size / capacity > 0.75`, kapasitas digandakan dan semua entri dihitung ulang (rehash).
- Insert pada key yang sudah ada menimpa value-nya.

### BST (`explorer/ds/bst.py`)

- BST biasa tanpa penyeimbangan. Insert, search, dan delete ditulis iteratif.
- `inorder()` menghasilkan pasangan `(nama, node)` terurut, dipakai `ls`.
- Tinggi pohon dihitung dalam jumlah level (pohon satu node = tinggi 1).

### B-tree (`explorer/ds/btree.py`)

- `order` = jumlah maksimum anak per node (minimal 3). Sebuah node pecah (split) saat jumlah key-nya mencapai `order`; key tengah naik ke parent.
- Key berupa tuple `(size, node_id)`. Perbandingan tuple Python (leksikografis) mengurutkan berdasarkan size dulu, lalu node ID, sehingga file berukuran sama tetap punya key unik.
- Pencarian posisi di dalam satu node memakai linear scan, bukan binary search.
- Lazy deletion: `rm` hanya menandai key sebagai `deleted`; key tidak dilepas dari node. Insert key yang sama setelah dihapus menghidupkan kembali tandanya.
- `range_search(min, max)` inklusif. Subtree yang pasti berada di luar rentang tidak dikunjungi. `last_visited` bertambah satu setiap node dikunjungi (bukan jumlah key di dalam node) dan ditampilkan oleh `find`.

### Directed graph (`explorer/ds/graph.py`)

- Vertex disimpan di list yang diindeks dengan node ID. Setiap vertex menyimpan daftar anak (edge *containment*) dan, untuk link, path target (edge *symlink*).
- Tujuan link dihitung lewat hash table setiap kali dibutuhkan (`resolve`), jadi tidak ada data target yang basi saat file dihapus atau dibuat ulang.
- `resolve` mengikuti rantai link. Hasilnya `ok`, `broken` (target tidak ada), atau `cycle` (rantai kembali ke link yang sudah dilewati).
- `traverse` (untuk `tree`) memakai DFS iteratif dengan daftar `path` berisi folder yang sedang dibuka. Jika sebuah folder muncul lagi saat masih ada di `path`, node itu ditandai `[CYCLE]` dan tidak dibuka lagi, sehingga tidak terjadi infinite loop.
- Urutan anak folder pada `tree` diurutkan dengan `sorted()` bawaan Python berdasarkan nama.

### Konsistensi antar index

Satu operasi pada VFS memperbarui semua index yang terkait:

| Operasi | Hash table | BST folder | B-tree | Graph |
|---|---|---|---|---|
| `mkdir` | insert path | insert nama | - | tambah node + edge containment |
| `touch` | insert path | insert nama | insert `(size, id)` | tambah node + edge containment |
| `ln` | insert path | insert nama | - | tambah node + edge containment + path target |
| `rm` (file) | hapus path | hapus nama | tandai `(size, id)` terhapus | hapus node dan edge dari parent |
| `rm` (link) | hapus path | hapus nama | - | hapus node dan edge dari parent |


## Catatan Implementasi

- Semua node virtual disimpan di memori; program tidak membaca isi file asli.
- Nama yang sama dalam satu folder ditolak.
- Perintah `rm` hanya berlaku untuk file dan symbolic link, bukan folder.
- Penghapusan entry B-Tree menggunakan *lazy deletion*, sedangkan index folder, hash table, dan graph diperbarui saat file atau link dihapus.
- Symbolic link yang targetnya sudah tidak tersedia ditandai sebagai `[BROKEN]`.
- Traversal yang menemukan cycle ditandai sebagai `[CYCLE]` agar tidak masuk ke perulangan tanpa akhir.
- Data virtual tidak disimpan secara permanen setelah program ditutup.

## Hasil Eksperimen

Semua angka berasal dari `python -m explorer.experiments` pada kode di repository ini. Data dimasukkan lewat `VFS.touch`, jadi struktur yang diukur sama dengan yang dipakai CLI.

### Eksperimen 1: BST, 1.000 nama (`file0001` ... `file1000`)

Jumlah node dikunjungi dihitung dari search satu per satu untuk setiap nama (1.000 search). Jumlah node saat insert tidak dihitung terpisah. Urutan acak diulang 10 kali dengan seed berbeda.

| Urutan insert | Tinggi BST | Rata-rata node dikunjungi per search | Terburuk | Total node dikunjungi (1.000 search) |
|---|---|---|---|---|
| Terurut | 1000 | 500,5 | 1000 | 500.500 |
| Acak (rata-rata 10 percobaan) | 21,8 | 11,6 | 21,8 | 11.613 |
| Acak (rentang min-maks) | 19-26 | 11,1-12,3 | 19-26 | 11.072-12.339 |

Nama yang dimasukkan terurut membuat BST menjadi rantai (tinggi = jumlah node), sehingga search O(c). Nama acak menghasilkan tinggi sekitar 2 x log2(1000) (log2(1000) ~ 10), sesuai perkiraan O(log c) rata-rata. Rasio terurut terhadap acak: tinggi 45,9x, rata-rata node dikunjungi 43,1x.

### Eksperimen 2: `find --size` pada B-tree order 3, 16, dan 128

1.000 file dengan ukuran acak 0..100.000. Untuk tiap lebar rentang dijalankan 200 query acak; hasil adalah rata-rata. Setiap hasil `find` dicocokkan dengan perhitungan brute force (`bisect` pada daftar ukuran terurut) di dalam skrip eksperimen.

Bentuk B-tree:

| Order | Tinggi (level) | Jumlah node |
|---|---|---|
| 3 | 8 | 745 |
| 16 | 3 | 96 |
| 128 | 2 | 12 |

Rata-rata node B-tree dikunjungi per `find`:

| Lebar rentang | Rata-rata file ditemukan | Order 3 | Order 16 | Order 128 |
|---|---|---|---|---|
| min = max | 0,0 | 8,0 | 3,0 | 2,0 |
| 100 | 0,9 | 8,5 | 3,1 | 2,0 |
| 1.000 | 10,3 | 15,4 | 4,0 | 2,1 |
| 10.000 | 100,5 | 82,6 | 12,5 | 3,1 |
| 100.000 (seluruh rentang) | 1000,0 | 745,0 | 96,0 | 12,0 |

Untuk 10.000 file (skrip yang sama): tinggi 11 / 4 / 2 dan jumlah node 7.487 / 972 / 114 untuk order 3 / 16 / 128. Rata-rata node dikunjungi untuk rentang lebar 100 adalah 18,5 / 5,0 / 2,2; untuk seluruh rentang 7.487,0 / 972,0 / 114,0.

Order yang lebih besar membuat pohon lebih pendek dan lebih sedikit node yang dikunjungi. Biaya per node (linear scan) naik seiring order, dan jumlah node dikunjungi belum mencerminkan biaya itu. Order 128 yang paling sedikit mengunjungi node tidak berarti paling cepat dalam waktu.

## Pengujian

```bash
python -m unittest discover
```

62 test, semuanya lulus (`test_hashTable` 7, `test_bst` 12, `test_btree` 14, `test_graph` 14, `test_vfs` 15).

## AI Use Disclosure

Pemakaian AI dicatat di [`AI_DISCLOSURE.md`](AI_DISCLOSURE.md).