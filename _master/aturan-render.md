# Aturan Build & Render (untuk ZYVO / OpenCode)

1. Gunakan ffmpeg yang sudah terpasang di Termux.
2. Jangan mengunduh file dependensi (.deb, .tar.xz, Packages.gz) ke dalam folder proyek.
3. Simpan file sementara di /tmp atau $TMPDIR, bukan di folder proyek.
4. Hasil akhir video (.mp4) simpan di folder proyek dengan nama yang jelas.
5. Jangan mencampur file instalasi sistem dengan file kerja proyek (docs, public, src).
6. Sebelum render, pastikan aset yang dipakai memang ada di folder public atau src.
