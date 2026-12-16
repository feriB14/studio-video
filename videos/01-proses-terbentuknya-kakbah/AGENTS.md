# Panduan Kerja Agen (ZYVO / OpenCode)

Saat bekerja di folder proyek video ini:

1. Struktur folder:
   - docs/   : brief.md, storyboard.md, script.md, asset-list.md
   - public/ : aset gambar, audio, ikon, klip pendukung
   - src/    : kode/slide animasi video

2. Alur kerja:
   - Baca dan lengkapi dokumen di docs/ sebelum membuat kode video.
   - Jangan langsung menulis kode animasi jika brief/storyboard belum jelas.
   - Simpan kode/slide video di src/.
   - Simpan aset pendukung di public/.

3. Render:
   - Gunakan ffmpeg yang sudah terpasang di Termux.
   - Simpan file sementara di /tmp atau $TMPDIR, JANGAN di folder proyek.
   - Jangan mengunduh/menaruh file .deb, .tar.xz, Packages.gz, atau dependensi sistem ke folder proyek.
   - Hasil akhir berupa file .mp4 disimpan di folder proyek.

4. Bahasa:
   - Gunakan Bahasa Indonesia untuk dokumen dan penjelasan.

## Preferensi Pengguna
- Bahasa: Bahasa Indonesia
