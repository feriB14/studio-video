# Panduan Prompt Netral (Plan vs Build)

## Saat Masuk Mode PLAN
Copy-paste, isi bagian dalam kurung siku:

Mode PLAN. Jangan tulis kode animasi dulu.
Rancang video motion graphic berikut:
- Judul: [JUDUL]
- Topik: [TOPIK]
- Audiens: [AUDIENS]
- Platform: [PLATFORM]
- Durasi: [DURASI]
- Gaya visual: [GAYA]

Buat:
1. Isi docs/brief.md
2. Storyboard (tabel scene, durasi, visual, teks, transisi, audio)
3. Naskah VO dan teks layar
4. Daftar aset
Tunggu persetujuan saya sebelum lanjut.

## Saat Masuk Mode BUILD
Setelah rencana disetujui, pindah ke mode BUILD lalu kirim:

Lanjut eksekusi rencana tadi di mode BUILD.
- Simpan kode/slide di src/
- Simpan aset di public/
- Patuhi AGENTS.md dan _master/aturan-render.md
- Render pakai ffmpeg Termux, file sementara ke TMPDIR (/tmp), jangan ke folder proyek
- Hasil akhir .mp4 simpan di folder proyek
