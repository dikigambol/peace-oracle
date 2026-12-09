<div align="center">
  <img src="core/static/images/logo.svg" alt="Peace Oracle" width="80" height="80">
  <h1>Peace Oracle</h1>
  <p>Zodiak, Shio, Weton, dan Tarot dalam satu aplikasi.</p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&labelColor=30363D&logo=python&logoColor=FFD43B" alt="Python 3.12+">
    <img src="https://img.shields.io/badge/Flask-009688?style=flat-square&labelColor=30363D&logo=flask&logoColor=white" alt="Flask">
    <img src="https://img.shields.io/badge/Firebase-FFCA28?style=flat-square&labelColor=30363D&logo=firebase&logoColor=black" alt="Firebase">
    <img src="https://img.shields.io/badge/Vercel-7B5CFF?style=flat-square&labelColor=30363D&logo=vercel&logoColor=white" alt="Vercel">
    <img src="https://img.shields.io/badge/Status-Beta-FF8C42?style=flat-square&labelColor=30363D" alt="Beta">
  </p>
</div>

Peace Oracle menghimpun ramalan Zodiak, Shio, Weton, dan Tarot dalam satu aplikasi sehingga pengguna tidak perlu membuka banyak situs untuk melihat ramalan dari berbagai tradisi, sedangkan antarmuka untuk komputer dan ponsel dibangun terpisah agar penggunaan di ponsel terasa seperti aplikasi bawaan.

## Fitur

**Zodiak**
- Ramalan harian disusun oleh AI melalui OpenRouter dan beralih ke bank ramalan cadangan apabila kuota harian habis.
- Profil karakter tersedia untuk setiap zodiak.
- Ramalan personal membaca chart kelahiran (Matahari, Bulan, Ascendant, dan rumah Placidus) dari tanggal, jam, dan kota lahir, lalu mencocokkannya dengan transit planet hari ini. Kecocokan juga bisa dihitung dari sinastri dua chart.
- Pemeriksaan kecocokan untuk asmara, persahabatan, atau rekan kerja dilengkapi Quiz Room untuk dua orang yang hasilnya diulas oleh AI.
- Fitur *roasting* dapat dimainkan sendiri atau bersama pasangan, dan hasilnya dapat diacak ulang apabila kurang pedas.

**Shio**
- Ming Li membaca Empat Pilar Ba Zi (八字) dari tanggal, jam, dan kota lahir, lengkap dengan ringkasan dari AI.
- Tong Shu menyajikan almanak harian, dua belas dewa harian, dan peringkat shio hari ini.
- Liu Nian menyajikan prakiraan energi tahunan untuk setiap shio.
- Pei Dui memeriksa kecocokan dua orang dalam hal asmara, pertemanan, atau pekerjaan.
- Tu Cao menyajikan *roasting* untuk setiap shio, baik sendiri maupun berdua.
- Ben Ming Fo menampilkan figur pelindung, mantra, dan kiat fengsui.
- Xing Yun Bing memberikan kue keberuntungan setiap hari.
- Ju Hui adalah kuis bersama teman (ramalan pasangan, ramalan kelompok, dan tebak shio teman) yang hasilnya diulas oleh AI.

**Weton**
- Kartu "Hari ini" menampilkan weton, tanggal Jawa, wuku, mangsa, dan hari istimewa terdekat.
- Pemeriksaan weton lahir mencakup neptu, wuku, pranata mangsa, dan watak, termasuk pergantian hari saat magrib sesuai kota lahir.
- Kecocokan weton dihitung dengan empat metode petung sekaligus (sisa bagi 8, 5, 4, dan 7).
- Kalender Jawa memuat weton harian, hari istimewa, hari pantangan, dan pengingat wetonan.
- Fitur *roasting* disusun berdasarkan hari, pasaran, dan neptu.
- Pencarian hari baik untuk menikah, pindah rumah, membangun rumah, membuka usaha, atau melakukan transaksi besar dilengkapi alasan dan sumbernya.

**Tarot**
- Kartu harian memberikan satu kartu per perangkat yang tetap sama hingga keesokan harinya.
- Bacaan tarot memungkinkan pengguna memilih topik dan susunan kartu (hingga Celtic Cross), lalu mengambil sendiri kartunya dari dek yang dikocok ulang di *server*.
- Sintesis bacaan dihitung dari pola kartu, seperti dominasi Arcana Mayor, *suit*, angka yang berulang, dan proporsi kartu terbalik.
- Pertanyaan dijawab oleh AI berdasarkan kartu yang keluar, dengan bank jawaban cadangan apabila AI tidak tersedia atau kuota habis.
- Ya atau Tidak memberikan satu kartu dengan vonis tetap untuk setiap kartu dan orientasinya, lalu menjelaskannya sesuai pertanyaan pengguna.
- Tanya Peramal memungkinkan pengguna bercakap dengan peramal yang menarik satu kartu untuk setiap pesan, dan hasil Bacaan atau Ya/Tidak juga dapat ditanyakan lebih lanjut.
- Bacaan hubungan menggunakan tujuh posisi untuk pengguna, pasangan, kebutuhan masing-masing, tantangan, dan arah hubungan.
- Kartu lahir menghitung kartu kepribadian, kartu jiwa, dan kartu tahunan dengan metode Mary K. Greer.
- Ensiklopedia 78 kartu memuat simbol Rider-Waite, korespondensi Golden Dawn, serta makna tegak dan terbalik untuk setiap topik.
- Dek bawaan menggunakan pindaian asli Rider-Waite 1909, kartu terbalik dapat dinonaktifkan, dan setiap 1 April dek berganti menjadi Oracolo.

Di halaman utama terdapat tombol mengambang untuk berpindah mode serta beberapa *easter egg* kecil. Selamat mencari.

## Arsitektur

Setiap sistem ramalan merupakan Flask Blueprint tersendiri di `modules/` yang hanya bergantung pada `core/` sehingga satu modul dapat dilepas tanpa merusak modul lainnya. Seluruh perhitungan dilakukan di *server* dengan data dan rumus sendiri, sedangkan AI melalui OpenRouter hanya merangkai narasi pada Zodiak, Tarot, dan Shio. Firestore menyimpan kuota AI, ruang kuis, percakapan Tarot, dan ulasan pengunjung. Apabila basis data tidak tersedia, kuota dialihkan ke memori, sedangkan ruang kuis, percakapan, dan ulasan dinonaktifkan sementara.

## Setup Lokal

Proyek ini memerlukan Python 3.12 atau versi yang lebih baru.

```bash
git clone https://github.com/dikigambol/peace-oracle.git
cd peace-oracle
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Di Windows, aktifkan *virtual environment* dengan `venv\Scripts\activate`. Sebelum menjalankan aplikasi, isi `SECRET_KEY` dan `OPENROUTER_KEY` di `.env`, simpan *service account* Firebase sebagai `serviceAccountKey.json` di direktori akar repositori, dan pastikan Firestore sudah aktif. Variabel lainnya sudah memiliki nilai bawaan di `.env.example`. Perlu diperhatikan bahwa aplikasi lokal membaca dan menulis ke proyek Firestore yang sama dengan lingkungan produksi.

## Vercel Deploy

Hubungkan repositori ke [Vercel](https://vercel.com), salin semua variabel lingkungan dari `.env`, isi `FIREBASE_SERVICE_ACCOUNT_KEY` dengan isi `serviceAccountKey.json` (JSON mentah atau base64), lalu atur `FLASK_ENV=production`. Konfigurasi sudah tersedia di `vercel.json`. Sebagai pengaman, atur pula batas kredit pada kunci API OpenRouter.

## Hak Cipta

© 2026 Peace Oracle. Seluruh hak cipta dilindungi.

Repositori ini dipublikasikan agar kodenya dapat dibaca dan dipelajari, tetapi **bukan merupakan perangkat lunak sumber terbuka**. Penyalinan, modifikasi, distribusi, maupun penayangan ulang, baik sebagian maupun seluruhnya, wajib memperoleh izin tertulis dari pemilik.

Aset ikon pada mode Shio dibuat dengan bantuan kecerdasan artifisial generatif.

Gambar dek Rider-Waite pada mode Tarot merupakan ilustrasi karya Pamela Colman Smith untuk dek yang pertama kali terbit pada tahun 1909. Hasil pindaian gambar tersebut berasal dari cetakan awal bertanggal 1910 yang berstatus domain publik dan diperoleh dari [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(TaionWC)). Gambar tersebut tidak termasuk dalam pembatasan hak cipta di atas. Makna kartu disusun ulang berdasarkan karya A. E. Waite, *The Pictorial Key to the Tarot* (1910), korespondensi Golden Dawn, serta metode kartu lahir Mary K. Greer.

Data kota kelahiran untuk Shio dan Weton (nama, bujur, lintang, dan zona waktu) bersumber dari [GeoNames](https://www.geonames.org/) di bawah lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) dan diambil pada 18 September 2026, sedangkan data lintang untuk Weton diambil pada 25 September 2026. Data tersebut tetap merupakan milik GeoNames dan tidak termasuk dalam pembatasan hak cipta di atas.

---

<div align="center">
  <sub>Built with overthinking tengah malam dan sedikit dorongan dari Merkurius Retrograde.</sub>
</div>
