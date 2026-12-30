# RuangTugas • Tugas 9 CAK3EAB3

Satu web untuk dua tim, dikembangkan dari kode Tugas 13. Gunakan folder hasil ekstraksi terpisah agar versi SQLite lama tetap utuh. Versi ini memakai dictionary Python, tanpa database. Tugas kosong saat awal, proyek dan anggota contoh tersedia. Data bertahan selama proses API hidup, termasuk saat keluar dari papan. Restart API mengembalikan kondisi awal. Jangan jalankan beberapa worker.

## Menjalankan di komputer lokal

Buka dua terminal dari direktori yang memuat README.md. Gunakan Python 3.12 dan Node.js 22+ dengan npm. Instalasi awal memerlukan internet.

Terminal 1, dengan Conda (gunakan nama lingkungan terpisah dari Tugas 13)

```
cd backend
conda env create -n ruangtugas9 -f environment.yml
conda activate ruangtugas9
python setup_demo.py
python -m unittest -v
python app.py
```

Jika lingkungan sudah ada, cukup aktifkan. Alternatif tanpa Conda, dari backend jalankan `python -m venv .venv`, aktifkan dengan `.venv\Scripts\activate.bat` di CMD Windows atau `source .venv/bin/activate` di Linux/macOS. Lalu jalankan `python -m pip install fastapi==0.141.1 uvicorn==0.52.1 python-dotenv==1.2.2 httpx==0.28.1` dan lanjutkan dari python setup_demo.py. Peringatan deprekasi HTTPX pada TestClient dapat muncul selama uji.

Terminal 2

```
cd frontend
npm ci
npm test
npm run dev
```

Buka http://127.0.0.1:5173 dan gunakan nilai setelah TOKEN_A= di backend/.env. Untuk Tim B gunakan TOKEN_B. Jangan bagikan .env atau menaruhnya dalam arsip. Skrip setup tidak menimpa .env yang ada. Dokumentasi FastAPI di http://127.0.0.1:8000/docs memakai kind tasks, projects atau members dan header authorization berupa Bearer diikuti spasi dan token. Bila port berubah sesuaikan API_PORT dengan API_BASE dan WEB_PORT dengan WEB_ORIGIN lalu mulai ulang kedua proses.

## Demonstrasi tiga entitas

1. Masuk Tim A. Di Proyek buat Laporan Awan, ubah namanya menjadi Laporan Akhir.
2. Di Anggota buat Sari, ubah menjadi Sari Putri.
3. Di Tugas buat Periksa diagram dengan kedua pilihan tadi. Periksa nama proyek dan anggota, ubah judul dan centang status.
4. Coba hapus Sari Putri. Respons 409 melindungi penugasan. Keluar, masuk Tim B dan pastikan catatan Tim A tidak muncul.
5. Kembali ke Tim A. Ubah tugas dengan melepas kedua kaitan atau hapus tugas. Hapus anggota dan proyek. Untuk memuat perubahan dari peramban lain, muat ulang lalu masuk kembali.
6. Uji integrasi opsional dari terminal ketiga di frontend dengan kedua layanan lokal berjalan:
`node --env-file=.env --env-file=../backend/.env smoke.js`. Hentikan kedua server dengan Ctrl+C setelah praktik.

## Bukti AWS di halaman 4

Gunakan editor PDF untuk menempatkan tangkapan layar yang sudah disamarkan di kotak halaman 4. Alternatif otomatis: salin PDF jawaban dan gambar bukti.png ke folder yang memuat README.md. Jalankan:

```
python -m pip install pymupdf
python sisipkan_aws.py Tugas_9_RuangTugas.pdf bukti.png
```

File baru berakhiran _AWS.pdf. Skrip hanya menyisipkan gambar dan tidak menyamarkan informasi. Isi identitas, pernyataan, tanda tangan, tanggal dan region sesuai fakta sebelum mengunggah. PyMuPDF hanya diperlukan untuk langkah opsional ini.

## Rencana awan

Server saat ini mendengarkan loopback untuk demo lokal. Untuk satu alamat publik pada mesin virtual, tempatkan reverse proxy HTTPS di depan kedua proses. Teruskan /, /app.js, /style.css dan /config.json ke Node, serta /tasks, /projects, /members beserta subjalurnya ke FastAPI. Set API_BASE dan WEB_ORIGIN ke origin HTTPS yang sama. Batasi port internal, gunakan token baru dan periksa ulang isolasi. Jangan gunakan token demo bersama untuk data nyata. Tidak ada hosting aktif yang disertakan.
