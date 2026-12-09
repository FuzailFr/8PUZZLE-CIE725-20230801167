# Penjelasan Code Snippet — 8-Puzzle AI Solver (NiceGUI Python)

- **Nama**: Fuzail Fazle Rabbi
- **NIM**: 20230801167
- **Mata Kuliah**: CIE725 - Game Development
- **Nama Project GitHub**: `8PUZZLE-CIE725-20230801167`

---

## 1. Arsitektur Program
Program dibagi menjadi dua modul utama:
1. `solver.py`: Berisi logika permainan 8-Puzzle, pengecekan *solvability*, generator state acak, serta algoritma pencarian solusi (**A\*** dan **BFS**).
2. `main.py`: Berisi antarmuka pengguna berbasis web menggunakan **NiceGUI** (papan 3×3 interaktif, menu pengaturan, tombol aksi, animasi solusi, dan statistik *problem solving*).

---

## 2. Penjelasan `solver.py`

### a. Representasi State (`GOAL_STATE`)
State papan 3×3 direpresentasikan sebagai `tuple` berisi 9 angka (`0` melambangkan ruang kosong):
```python
GOAL_STATE: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 0)
```
Penggunaan `tuple` dipilih karena bersifat *immutable* sehingga dapat langsung disimpan di dalam `set` dan `dict` pada algoritma pencarian.

### b. Pengecekan Solvability (`is_solvable`)
Tidak semua kombinasi acak 8-Puzzle dapat diselesaikan. Fungsi `is_solvable(state)` menghitung jumlah *inversion* (pasangan ubin dengan angka lebih besar berada di depan angka lebih kecil, mengabaikan `0`). State hanya dapat diselesaikan jika jumlah *inversion* bernilai **genap**. Dari total $9! = 362.880$ permutasi, terdapat **$181.440$** state yang *solvable*.

### c. Generator State (`generate_solvable_state`)
Alih-alih mengacak angka secara sembarang, fungsi ini melakukan langkah acak (*random walk*) mundur dari `GOAL_STATE` sebanyak `steps` (15 untuk Easy, 30 untuk Medium, 50 untuk Hard). Cara ini menjamin papan selalu *solvable*.

### d. Fungsi Heuristik AI
1. **Manhattan Distance (`manhattan_distance`)**: Menghitung total jarak horizontal dan vertikal setiap ubin dari posisinya saat ini ke posisi tujuan.
2. **Misplaced Tiles (`misplaced_tiles`)**: Menghitung jumlah ubin yang belum berada di posisi tujuan.

### e. Algoritma Pencarian (`solve_astar` & `solve_bfs`)
- **`solve_astar`**: Menggunakan *priority queue* (`heapq`) dengan nilai prioritas $f(n) = g(n) + h(n)$, di mana $g(n)$ adalah jumlah langkah dari state awal dan $h(n)$ adalah nilai heuristik. Algoritma ini menemukan jalur terpendek dengan jumlah *node* yang dieksplorasi jauh lebih sedikit dibanding BFS.
- **`solve_bfs`**: Menggunakan antrean (`deque`) untuk menelusuri state lapis demi lapis (*uninformed search*).

---

## 3. Penjelasan `main.py`

### a. Kelas `PuzzleApp`
Mengelola state aplikasi: papan saat ini (`self.state`), jumlah langkah (`self.moves`), penghitung **Problem Solved** (`self.puzzles_solved`), algoritma yang dipilih, serta status animasi AI.

### b. Interaksi Ubin (`on_tile_click`)
Saat pengguna mengklik ubin, fungsi `_can_move` memeriksa apakah ubin tersebut bertetangga langsung (jarak Manhattan = 1) dengan ruang kosong (`0`). Jika ya, posisi ubin dan `0` ditukar, lalu `_check_win()` memeriksa apakah `GOAL_STATE` telah tercapai.

### c. Animasi Solusi AI (`solve_with_ai` & `_tick_animation`)
Ketika tombol **Solve dengan AI** ditekan, `solve_astar` atau `solve_bfs` dijalankan untuk mendapatkan `solution_path`. `ui.timer(0.25, ...)` kemudian menggerakkan ubin satu per satu setiap 0,25 detik hingga mencapai kondisi selesai.
