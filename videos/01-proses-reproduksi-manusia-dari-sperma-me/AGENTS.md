# Panduan Kerja Agen (ZYVO / OpenCode)

Saat bekerja di folder proyek video ini:

1. Struktur folder:
   - docs/   : brief.md, storyboard.md, script.md, asset-list.md
   - public/ : aset gambar, audio, ikon, klip pendukung
   - src/    : kode render video + tts_fallback.py

2. Alur kerja:
   - Baca dan lengkapi dokumen di docs/ sebelum membuat kode video.
   - Isi lengkap: brief, storyboard (5-6 scene), script VO/teks layar, daftar aset.
   - Simpan kode render di src/build_video.py.
   - Pastikan sintaks Python valid (boleh cek dengan: python -m py_compile src/build_video.py).

3. LARANGAN KERAS (ANTI-LOOPING & HEMAT KUOTA):
   - JANGAN menjalankan src/build_video.py atau fungsi render_scene di Termux.
   - JANGAN membuat uji frame (test_frame.png, dll) atau menjalankan ffmpeg di Termux.
   - JANGAN melakukan debug render lokal berulang-ulang.
   - Setelah file selesai ditulis dan sintaks valid, LANGSUNG BERHENTI dan laporkan hasil.
   - Render akhir dilakukan di GitHub Actions (Ubuntu), bukan di Termux.

4. Audio Voice Over (WAJIB 4 TINGKAT):
   - src/build_video.py wajib mengimpor dan memanggil generate_vo dari src/tts_fallback.py per scene.
   - Urutan fallback: edge-tts -> gTTS -> Piper TTS -> senyap + subtitle.
   - Jangan gagalkan render hanya karena TTS gagal.

5. Kebersihan & Aturan Teknis:
   - File sementara wajib di /tmp atau $TMPDIR.
   - JANGAN unduh .deb, .tar.xz, Packages.gz, atau dependensi sistem ke folder proyek.
   - Hasil akhir satu file .mp4 di folder proyek (dihasilkan oleh GitHub Actions).
   - Gunakan ffmpeg dan font yang sudah tersedia di GitHub Actions.

6. Konten & Bahasa:
   - Gunakan Bahasa Indonesia untuk dokumen dan teks video.
   - Format 9:16, durasi 45-60 detik (sesuai brief).
   - Jangan tampilkan sosok makhluk hidup secara figuratif (jika menyangkut tokoh/agama).
