# 8PUZZLE-CIE725-20230801167

**Tugas Besar — CIE725 Game Development**  
- **Nama**: Fuzail Fazle Rabbi  
- **NIM**: 20230801167  

## Deskripsi Tugas
Repositori ini dibuat untuk memenuhi **Tugas Besar Mata Kuliah CIE725 - Game Development**, yaitu membangun permainan **8-Puzzle** berbasis web menggunakan **Python** dan **NiceGUI** yang dilengkapi dengan algoritma pencarian solusi (**BFS** dan **A\* Search** sebagai algoritma Kecerdasan Buatan) serta pelacakan jumlah *problem solving* yang berhasil diselesaikan.

Aplikasi **8-Puzzle AI Solver** berbasis web menggunakan **Python** dan **NiceGUI** dengan implementasi algoritma Kecerdasan Buatan (**A* Search**) serta **Breadth-First Search (BFS)**.

## Fitur Utama
1. **Permainan Interaktif 3×3**: Klik ubin yang bersebelahan dengan ruang kosong untuk menggesernya.
2. **Algoritma Kecerdasan Buatan (AI)**:
   - **A\* (Manhattan Distance)**: Menggunakan heuristik jarak Manhattan untuk menemukan jalur solusi terpendek secara optimal.
   - **A\* (Misplaced Tiles)**: Menggunakan jumlah ubin yang tidak berada di posisi tujuan sebagai heuristik.
   - **BFS (Breadth-First Search)**: Pencarian melebar (*uninformed search*) sebagai pembanding.
3. **Statistik Problem Solving**:
   - Menghitung total puzzle yang berhasil diselesaikan (*Problem Solved*).
   - Menampilkan jumlah langkah, status *solvability* (berdasarkan *inversion count*), jumlah *node* yang dieksplorasi, dan waktu komputasi (ms).
   - Informasi ruang state solvable: `181.440` kombinasi (`9! / 2`).
4. **Kontrol Lengkap**: Shuffle (Easy, Medium, Hard), Reset, Solve dengan AI (animasi langkah demi langkah), Step, dan Stop.

## Cara Menjalankan
1. Install dependency:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan aplikasi:
   ```bash
   python main.py
   ```
3. Buka browser dan akses `http://localhost:8080`.
