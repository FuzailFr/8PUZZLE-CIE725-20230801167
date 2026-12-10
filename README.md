# 8PUZZLE-CIE725-20230801167

**Tugas Besar — CIE725 Game Development**  
- **Nama**: Fuzail Fazle Rabbi  
- **NIM**: 20230801167  

Aplikasi **8-Puzzle** berbasis web menggunakan **Python** dan **NiceGUI** dengan implementasi algoritma Kecerdasan Buatan (**A\* Search**) serta **Breadth-First Search (BFS)**.

## Fitur
- **Kontrol Interaktif**: Geser ubin dengan klik langsung maupun keyboard (**Arrow Keys** / **WASD**).
- **Algoritma Pencarian**:
  - **A\* (Manhattan Distance)** — pencarian heuristik optimal.
  - **A\* (Misplaced Tiles)** — heuristik jumlah ubin salah posisi.
  - **BFS (Breadth-First Search)** — *uninformed search* sebagai pembanding.
- **Statistik Problem Solving**: Menghitung total puzzle yang diselesaikan, jumlah langkah, status *solvability*, jumlah *node* yang dieksplorasi, waktu eksekusi (ms), dan kecepatan animasi AI yang dapat diatur.

## Menjalankan Aplikasi
```bash
pip install -r requirements.txt
python main.py
```
Buka `http://localhost:8080` di browser.
