# Aturan Build & Render (untuk ZYVO / OpenCode / OpenCode)

1. Gunakan ffmpeg yang sudah terpasang.
2. JANGAN mengunduh file dependensi (.deb, .tar.xz, Packages.gz) ke dalam folder proyek.
3. Simpan file sementara di /tmp atau $TMPDIR, bukan di folder proyek.
4. Hasil akhir video (.mp4) disimpan di folder proyek dengan nama yang jelas.
5. Jangan mencampur file instalasi sistem dengan file kerja proyek (docs, public, src).
6. Sebelum render, pastikan aset yang dipakai memang ada di folder public atau src.

## Aturan TTS (Voice Over) - Wajib 4 Tingkat Fallback
Saat membuat audio Voice Over, lakukan fallback PER SCENE dengan urutan:
1. edge-tts (id-ID-GadisNeural / id-ID-ArdiNeural)
2. gTTS (lang='id')
3. Piper TTS (model id_ID-news_tts-medium diunduh on-demand ke /tmp/piper)
4. Mode senyap (ffmpeg anullsrc) + teks layar/subtitle jelas

Catat/log engine TTS mana yang berhasil dipakai per scene.
Jangan biarkan render gagal total hanya karena TTS gagal.
